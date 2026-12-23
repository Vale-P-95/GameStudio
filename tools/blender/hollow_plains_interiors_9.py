"""Case su palafitte di Stillmere, prima parte (D-055, zero crediti), dai concept stillmere-interni-19 e 20: bottega del retaio e casa sopra,
bottega del cestaio e casa sopra. Stesso guscio di marsh_house_two: colmo lungo X, porta e finestre dove sono all'esterno."""
def _borrow(path, names):
    """Prende dal kit del villaggio solo le funzioni che servono (corda, rete, nasse, pesci): il resto del file rifarebbe pezzi di stanza."""
    import re
    src = open(f"{HERE}/village_kit/{path}").read(); parts = re.split(r"(?m)^(?=def |@contextmanager|# -|[A-Z_]+,? )", src)
    for p in parts:
        m = re.match(r"def (\w+)", p)
        if m and m.group(1) in names: exec(compile(p, path, "exec"), globals())
ROPE = '#C9AD78'
_borrow("levels.py", {'cord', 'sag', 'wrap'}); _borrow("marsh.py", {'web', 'fishes', 'trap'})
DRIFT, TEALP, REED = '#7E6A54', '#4F9486', '#C9A961'
DECK = ('#8E6A48', '#9A7450', '#80603F', '#A07C58', '#886444')
# ---------- guscio di palude
def both(mb, V, F_, U, C_):
    """Lamina sottile a due facce: vertici separati, altrimenti le normali opposte si annullano e la faccia resta nera."""
    mb.add(V, F_, U, C_, smooth=False); mb.add(V, [f[::-1] for f in F_], U, C_, smooth=False)
def pole(mb, R, p, q, r=.065, col=DRIFT, wob=.14, r1=None):
    with tint(mb, col): log(mb, R, p, q, r, r1, wob=wob)
def lash(mb, p, r, d=(0, 0, 1), k=4, t=.013, col=ROPE):
    """Legatura di corda: k giri attorno all'asse d."""
    d = Vector(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); p = Vector(p); n = 9*k
    tube(mb, [p+d*(t*1.9*(i/9-k/2))+(a*math.cos(6.2832*i/9)+b*math.sin(6.2832*i/9))*r for i in range(n+1)], t, col=col, n=5, reg=PLASTER, k=1)
def reeds_bare(mb, R, x, z, w, h, col='#A9854F'):
    """Intonaco caduto: dietro si vede il graticcio di canne con i ritti e i vimini intrecciati, il bordo rotto resta in rilievo."""
    n = 26; J = [R.uniform(.78, 1.08) for _ in range(n)]; J = [(J[i-1]+J[i])/2 for i in range(n)]; E_ = [(x+w/2*J[i]*math.copysign(abs(math.cos(6.2832*i/n))**.7, math.cos(6.2832*i/n)), z+h/2*J[i]*math.copysign(abs(math.sin(6.2832*i/n))**.7, math.sin(6.2832*i/n))) for i in range(n)]
    with tint(mb, '#5A452E'): mb.add([(x, -.050, z)]+[(a, -.050, b) for a, b in E_], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5, .5)]+[uv(PLASTER, .5+.4*math.cos(6.2832*i/n), .5+.4*math.sin(6.2832*i/n)) for i in range(n)], [.62]*(n+1), smooth=False)
    def span(v, ax):
        P = [];
        for (a, b), (c, d) in zip(E_, E_[1:]+E_[:1]):
            s0, s1, o0, o1 = (a, c, b, d) if ax == 0 else (b, d, a, c)
            if (s0-v)*(s1-v) < 0: P.append(lerp(o0, o1, (v-s0)/(s1-s0)))
        return (min(P), max(P)) if len(P) > 1 else None
    q = x-w/2+.012
    while q < x+w/2:
        s_ = span(q, 0)
        if s_ and s_[1]-s_[0] > .04: rod(mb, (q, -.058, s_[0]), (q+R.uniform(-.006, .006), -.058, s_[1]), R.uniform(.009, .014), R.choice((col, '#B8945A', '#97743F', '#C4A268')), n=6, reg=W_PAINT[1])
        q += R.uniform(.024, .034)
    q = z-h/2+.07
    while q < z+h/2:
        s_ = span(q, 1)
        if s_ and s_[1]-s_[0] > .08: tube(mb, [(lerp(*s_, i/8), -.070+.010*(-1)**i, q+R.uniform(-.006, .006)) for i in range(9)], .009, col='#8A6438', n=6, reg=W_PAINT[1], k=2)
        q += R.uniform(.13, .19)
    for i in range(n):                                                                              # labbro di fango sbrecciato
        a, b = E_[i]; c, d = E_[(i+1) % n]; soft(mb, ((a+c)/2, -.045, (b+d)/2-.028), (math.dist((a, b), (c, d))+.05, .045, .055), getattr(mb, 'mud', '#D6C59C'), 2.4, .25, 8, 6)
def mud(mb, R, w, h, col, bare=(), foot=.80, low=None, zl=.95):
    """Muro di fango a calce; low = tinta piu' scura fino a zl, con bordo dipinto a mano."""
    wall_plaster_in(mb, R, w, h, col, foot); mb.mud = col
    if low:
        n = round(w/.10); L = [zl+.018*math.sin(i*1.3)+R.uniform(-.012, .012) for i in range(n+1)]; f = lambda u, v: Vector((w*u, -.046+.006*n3((w*u*3, 0, v*4), 1.2), .02+(lerp(L[min(n-1, int(u*n))], L[min(n, int(u*n)+1)], u*n-int(u*n) if u < 1 else 1)-.02)*v))
        with tint(mb, low): sheet(mb, f, n, 10, PLASTER, lambda u, v: lerp(.74, 1., min(1, v*2.2))*(.94+.10*n3((w*u*2.2, 1, v*3), 1.)), lambda u, v: (tri_wave(w*u/2.4), v*.8))
    for q in bare: reeds_bare(mb, R, *q)
def posts(mb, R, w, h, n=3, col=DRIFT, r=.085, brace=True, keep=()):
    """Ossatura di pali storti: ritti, corrente alto, saette curve, legature."""
    for i in range(n+1):
        x = min(max(w*i/n, .06), w-.06)
        for t, q in keep:
            if abs(x-t) < q: x = t+math.copysign(q, x-t if abs(x-t) > .02 else .5-(t > w/2))
        x = min(max(x, .06), w-.06); pole(mb, R, (x+R.uniform(-.02, .02), -.05, -.02), (x, -.05, h+.03), r, col); lash(mb, (x, -.05, h-.20), r*1.12); lash(mb, (x, -.05, .16), r*1.12, k=3) if i % 2 == 0 else None
        if brace:
            for sg in (-1, 1):
                if .1 < x+sg*.45 < w-.1: curve_seg(mb, R, (x+sg*.05, -.07, h-.66), (x+sg*.10, -.07, h-.26), (x+sg*.46, -.07, h-.10), (.075, .075), col)
    pole(mb, R, (-.02, -.05, h-.05), (w+.02, -.05, h-.05), .085, col, .10)
def reed_ceiling(rm, R, X, Y, h, n=6, col=DRIFT, cols=DECK):
    """Soffitto basso: travi tonde e il tavolato del piano di sopra."""
    mb = rm.g['Ceiling']; k = round(2*Y/.22)
    for i in range(k): box(mb, R, (0, lerp(-Y-.1, Y+.1, (i+.5)/k), h+.075), (2*X+.2, (2*Y+.2)/k-.008, .05), R.choice(cols), 0, bev=.008)
    for i in range(n): x = lerp(-X, X, (i+.5)/n); pole(mb, R, (x, -Y-.05, h-.03), (x, Y+.05, h-.03), .085, col); [lash(mb, (x, s_*(Y-.10), h-.03), .10, (0, 1, 0), 3) for s_ in (-1, 1)]
def thatch_in(rm, R, X, Y, h, zr, axis='x', wood=DRIFT, gable='#D6C59C', over=.24, n=6, straw='#C4B48C', smoke=0., boards=None, gcol=None, planks=None):
    """Tetto di canne visto da sotto: puntoni tondi legati, arcarecci, listelli, mazzi di canna sfrangiati. Colmo lungo axis; smoke annerisce verso il colmo."""
    L, S = (X, Y) if axis == 'x' else (Y, X); rz = 0 if axis == 'x' else 90; k_ = (zr-h)/S; zz = lambda y: zr-k_*abs(y); an = math.atan2(zr-h, S)
    side_ = (('WallBack', 1), ('Ceiling', -1)) if axis == 'x' else (('WallLeft', 1), ('Ceiling', -1))
    for gn, sg in side_:
        m = rm.g[gn]
        with put(m, 0, 0, 0, rz):
            f = lambda u, v: (lambda y: Vector((lerp(-L-.12, L+.12, u), sg*y, zz(y)+.10)))((S+over)*(1-v)); rows = max(5, round((S+over)/math.cos(an)/.34))
            if planks:
                N = max(6, round((S+over)/math.cos(an)/.24)); [box(m, R, (R.uniform(-.03, .03), (f(0, (j+.5)/N)).y, (f(0, (j+.5)/N)).z-.03), (2*L+.24, (S+over)/math.cos(an)/N+.03, .030), tuple_hex(R.choice(planks), lerp(1., 1-smoke, j/N)), 0, Matrix.Rotation(-sg*an-sg*.05, 4, 'X'), .008) for j in range(N)]
            for j in range(0 if planks else rows):
                q = lerp(1., 1-smoke, (j+.5)/rows); c = tuple_hex(straw, q)
                with tint(m, c, False): sheet(m, lambda u, v: f(u, min(1, (j+v*1.05)/rows))+Vector((0, 0, -.055*(1-v)-.016*math.sin(u*70*L/2.8+j)-.010*math.sin(u*31+j*2))), round(L*16), 2, THATCH, lambda u, v: lerp(.66, .98, v), lambda u, v: (tri_wave(u*L*1.1+j*.3), lerp(.62, 1, v)), flip=sg < 0)
                for _ in range(round(L*26)):                                                       # canne che scappano dal bordo di ogni corso
                    u = R.random(); p = f(u, j/rows)+Vector((0, 0, -.060)); w_ = R.uniform(.006, .013); d = Vector((R.uniform(-.05, .05), sg*R.uniform(.05, .16), -R.uniform(.03, .13))); t = Vector((w_, 0, 0)); r = (THATCH[0]+R.uniform(0, .95)*THATCH[2], THATCH[1]+.05*THATCH[3], THATCH[2]*.03, THATCH[3]*.4)
                    with tint(m, c, False): both(m, [p-t, p+t, p+d], [(0, 1, 2)], [uv(r, 0, 1), uv(r, 1, 1), uv(r, .5, 0)], [.85, .85, 1.05])
            for j in range(rows*2): p = f(0, (j+.5)/rows/2); pole(m, R, (-L-.1, p.y, p.z-.075), (L+.1, p.y, p.z-.075), .016, R.choice(('#A07A44', '#8A6A3E', '#B08A50')), .10) if j % 2 else None
            for i in range(n): x = lerp(-L+.12, L-.12, i/(n-1)); pole(m, R, (x+R.uniform(-.03, .03), sg*(S+.10), zz(S+.10)-.02), (x, sg*.02, zr-.06), .062, wood); [lash(m, (x, sg*S*q, zz(S*q)-.05), .085, (0, sg, -k_), 3, .012) for q in (.36, .70)]
            for q in (.36, .70): pole(m, R, (-L-.05, sg*S*q, zz(S*q)-.135), (L+.05, sg*S*q, zz(S*q)-.135), .052, wood)
            box(m, R, (0, sg*(S+.10), h+.02), (2*L+.3, .10, .42), tuple_hex(wood, .8), bev=.02)
            g_ = gable_f(-L-.38, L+.38, sg*(S+over+.22), zz(S+over+.22)+.16, zr+.40)
            with tint(m, straw): [sheet(m, g_, 24, 6, THATCH, lambda u, v: .8+.2*math.sin(v*37), lambda u, v: (tri_wave(u*L*1.1), v), flip=q) for q in (False, True)]
    m = rm.g[side_[0][0]]
    with put(m, 0, 0, 0, rz): pole(m, R, (-L-.45, 0, zr-.02), (L+.45, 0, zr-.02), .085, wood); [lash(m, (lerp(-L, L, q), 0, zr-.02), .10, (1, 0, 0), 4) for q in (.12, .5, .88)]
    for gn, sx in ((('WallRight', 1), ('WallLeft', -1)) if axis == 'x' else (('WallBack', 1), ('WallFront', -1))):
        m = rm.g[gn]
        with put(m, 0, 0, 0, rz):
            if boards: gable_boards(m, R, sx*L, -sx, -S, S, lambda y: zz(y)+.04, boards, h-.02, round(S*8))
            else:
                with tint(m, gcol or gable):
                    N = 14
                    for a in range(N):
                        y0, y1 = lerp(-S-.05, S+.05, a/N), lerp(-S-.05, S+.05, (a+1)/N); V = [(sx*L, y0, h-.03), (sx*L, y1, h-.03), (sx*L, y1, max(h-.02, zz(y1)+.06)), (sx*L, y0, max(h-.02, zz(y0)+.06))]; V = [tuple(q) for q in V]; quad(m, V[::-1] if sx > 0 else V, PLASTER, .95, [(a/N, 0), ((a+1)/N, 0), ((a+1)/N, .8*(zz(y1)-h)/(zr-h)), (a/N, .8*(zz(y0)-h)/(zr-h))])
            x = sx*(L-.05); [pole(m, R, (x, s_*(S+.05), h-.02), (x, 0, zr-.05), .075, wood) for s_ in (-1, 1)]; pole(m, R, (x, 0, h), (x, 0, zr), .075, wood); pole(m, R, (x, -S, h-.02), (x, S, h-.02), .085, wood); [pole(m, R, (x, s_*S*.48, h), (x, s_*S*.10, h+(zr-h)*.55), .055, wood) for s_ in (-1, 1)]; lash(m, (x, 0, zr-.22), .10); lash(m, (x, 0, h+.10), .10)
def reed_foot(mb, R, x0, x1, h=.62, gaps=()):
    """Fascia bassa di canne ritte legate a una pertica, dove il muro prende acqua."""
    x = x0
    while x < x1:
        if not any(a < x < b for a, b in gaps): rod(mb, (x, -.075, .0), (x+R.uniform(-.012, .012), -.080, h*R.uniform(.80, 1.12)), .013, R.choice(('#B08A50', '#9A7640', '#C4A05E', '#8A6A3A')), .010, 6, W_PAINT[1])
        x += R.uniform(.026, .036)
    [pole(mb, R, (x0, -.10, z), (x1, -.10, z), .015, '#7E5E38') for z in (h*.30, h*.72)] if not gaps else [pole(mb, R, (max(a, x0), -.10, h*.55), (b, -.10, h*.55), .015, '#7E5E38') for a, b in zip([x0]+[g[1] for g in gaps], [g[0] for g in gaps]+[x1]) if b-a > .1]
def marsh_deck(rm, R, X, Y, cols, odd=(), w=.215, side='#6E5844'):
    b = rm.g['Base']; fl_planks_rect(b, R, -X, X, -Y, Y, w, tuple(cols)*4+tuple(odd)); rim(rm, R, rect_poly(-X, X, -Y, Y), side)
    for x in (-X, 0, X):
        for y in (-Y-.10, Y+.10): pole(b, R, (x, y, -.62), (x, y, -.02), .11, '#75644F'); lash(b, (x, y, -.26), .125, k=3)
def shell_in(rm, R, X, Y, h, wall, wins=(), front_door=None, dcol=TEALP, fr=TEALP, shut=None, n=(3, 3), curtains=None, w=.74, hh=.80, pcol=DRIFT):
    """Quattro muri: wall(mb, w, gruppo) dipinge; wins = (gruppo, t, z) come all'esterno; porta sul fronte."""
    F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h)
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            wall(m, W, g); posts(m, R, W, h, n[0] if W > 5 else n[1], pcol, keep=[(q[1], w/2+.56) for q in wins if q[0] == g]+([(X-front_door, .72)] if g == 'WallFront' and front_door is not None else []))
            for q in wins:
                if q[0] == g:
                    with put(m, 0, -.03, 0):
                        window_in(m, R, q[1], q[2], w, hh, fr, muntins=(1, 1), curtains=curtains)
                        for s_ in (-1, 1): box(m, R, (q[1]+s_*(w/2+.26), -.075, q[2]+hh/2), (.34, .035, hh+.06), shut or fr, 2, bev=.010); [box(m, R, (q[1]+s_*(w/2+.26), -.10, q[2]+hh*z), (.32, .025, .07), tuple_hex(shut or fr, .82), 0, bev=.006) for z in (.2, .8)]
            if g == 'WallFront' and front_door is not None: door_in(m, R, X-front_door, 1.0, 1.98, dcol, False, pcol)
    return F
# ---------- pezzi di bottega
def hank(mb, R, x, z, L=.42, col=ROPE, k=4, w=.10):
    """Matassa di corda appesa a un piolo, legata al centro."""
    for i in range(k): a = R.uniform(-.02, .02); q = w*R.uniform(.55, 1.); tube(mb, [(x+q*math.sin(t)+a, -.10-.012*i, z-L/2+L/2*math.cos(t)) for t in (6.2832*j/12 for j in range(13))], .0115, col=R.choice((col, tuple_hex(col, .86))), n=6, reg=PLASTER, k=2)
    lash(mb, (x, -.12, z-L*.45), .032, (0, 0, 1), 4, .010, tuple_hex(col, .75))
def spool(mb, R, x, y, z, col, s=1.):
    turn(mb, [(.062*s, 0, .7), (.066*s, .010, 1), (.062*s, .020, .9)], '#A8804E', (x, y, z), W_PAINT[1], 20); turn(mb, [(.042*s, .020, .6)]+[((.050 if j % 2 else .055)*s, .024+.0125*j, .82 if j % 2 else 1.) for j in range(11)]+[(.042*s, .165, .6)], col, (x, y, z), PLASTER, 20); turn(mb, [(.062*s, .165, .8), (.066*s, .175, 1), (.062*s, .185, 1), (.012, .186, .9), (.012, .205, 1), (0, .206, 1)], '#A8804E', (x, y, z), W_PAINT[1], 20)
def yarnball(mb, R, x, y, z, r, col):
    soft(mb, (x, y, z), (2*r, 2*r, 2*r), tuple_hex(col, .8), 2, .02, 18, 12)
    for i in range(16): a, b = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(), None; b = a.orthogonal().normalized(); c = a.cross(b); tube(mb, [Vector((x, y, z+r))+(b*math.cos(t)+c*math.sin(t))*r*1.005 for t in (6.2832*j/14 for j in range(15))], .006, col=col, n=4, reg=PLASTER, k=1)
def needle(mb, R, x, y, z, a=0, L=.24, col='#B98A52'):
    """Ago da rete di legno, con il filo avvolto."""
    with put(mb, x, y, z, a): box(mb, R, (0, 0, .006), (L, .030, .011), col, 0, bev=.004); tube(mb, [(-L*.30+L*.6*i/9, .012*(-1)**i, .014) for i in range(10)], .0045, col='#D9C08A', n=4, reg=PLASTER, k=1)
def p_hung_net(R, w=2.3, z=2.02, drop=1.62, posts_=True):
    """Rete enorme in lavorazione appesa a una pertica, con galleggianti di sughero e un ago ancora infilato."""
    mb = MB(); pole(mb, R, (-w/2-.35, 0, z), (w/2+.35, 0, z), .055, '#8A7258'); [tube(mb, sag((s_*(w/2+.05), 0, z), (s_*(w/2+.05), 0, z+.42), 0), .016, col=ROPE, n=6, reg=PLASTER, k=1) for s_ in (-1, 1)]; [lash(mb, (s_*(w/2+.05), 0, z), .070, (1, 0, 0), 5) for s_ in (-1, 1)]
    top = lambda u: z-.06-.26*(abs(math.sin(u*math.pi*3))**.8); f = lambda u, v: Vector((lerp(-w/2, w/2, u)*(1-.42*v*v), .22*math.sin(u*9.42)*v*(1-v*.5)+.34*v*v+.05*math.sin(v*7+u*5), lerp(top(u), z-drop*(.62+.38*math.sin(math.pi*u)), v**.92)))
    nu, nv = 30, 22; P = [[f(i/nu, j/nv) for j in range(nv+1)] for i in range(nu+1)]                 # maglie a rombo annodate
    for i in range(nu):
        for sg in (0, 1): tube(mb, [P[min(nu, i+((j+sg+i) % 2))][j] for j in range(nv+1)], .0058, col=('#B99C6C', '#C9AE7E')[sg], n=4, reg=PLASTER, k=1, caps=False)
    tube(mb, [P[i][0] for i in range(nu+1)], .012, col=ROPE, n=6, reg=PLASTER, k=1); tube(mb, [P[i][nv] for i in range(nu+1)], .014, col=ROPE, n=6, reg=PLASTER, k=1)
    for q in range(7): u = .13+.123*q; p = f(u, .46+.10*math.sin(u*3.1416)); soft(mb, (p.x, p.y-.05, p.z-.055), (.125, .125, .115), ('#B8452E', '#8FB0B8')[q % 2], 2, .03, 18, 12); ring_rod(mb, (p.x, p.y-.05, p.z), .064, .004, '#7E5A38', 20)
    tube(mb, [f(.10+.133*q, .44+.10*math.sin((.10+.133*q)*3.1416))+Vector((0, -.05, 0)) for q in range(7)], .008, col=ROPE, n=5, reg=PLASTER, k=3)
    for s_, q in ((-1, 0), (1, 1)): e = f(q, 0); tube(mb, [e, e+Vector((s_*.04, -.03, -.3)), e+Vector((s_*.05, -.04, -.55))], .013, .016, ROPE, 6, PLASTER); [tube(mb, [e+Vector((s_*.05, -.04, -.53)), e+Vector((s_*.05+.03*math.cos(a), -.04+.03*math.sin(a), -.74))], .006, .004, ROPE, 4, PLASTER, 2) for a in (.9*i for i in range(7))]
    return mb
def p_rope_wheel(R):
    """Torcitoio da cordaio: ruota a manovella, tre ganci, funi tese verso il paletto."""
    mb = MB(); c = '#8A6440'
    for s_ in (-1, 1): pole(mb, R, (s_*.24, 0, 0), (s_*.06, 0, 1.18), .042, c); box(mb, R, (s_*.24, 0, .035), (.12, .55, .07), c, 1, bev=.016)
    r = .37; z = 1.18
    with put(mb, 0, 0, z, 90):
        n = 18; [box(mb, R, (r*math.cos(6.2832*i/n), 0, r*math.sin(6.2832*i/n)), (.055, .055, 6.2832*r/n+.02), R.choice(('#9A7048', '#8A6240')), 2, Matrix.Rotation(-6.2832*i/n, 4, 'Y'), .010) for i in range(n)]; [seg(mb, R, (0, 0, 0), (r*math.cos(a), 0, r*math.sin(a)), (.030, .034), '#A87C50', .006) for a in (math.pi*i/4 for i in range(8))]
        turn_y_at(mb, (0, -.05, 0), .065, .10, '#7A5434'); rod(mb, (0, -.05, 0), (0, -.17, 0), .012); rod(mb, (0, -.17, 0), (.13, -.17, .02), .012); rod(mb, (.13, -.17, .02), (.13, -.27, .02), .018, '#A8804E', reg=W_PAINT[1]); ring_rod(mb, (0, .04, 0), r+.03, .008, ROPE, 26, 'y')
    box(mb, R, (0, -.02, .72), (.10, .42, .10), c, 1, bev=.016)
    for i, y in enumerate((-.14, 0, .14)): tube(mb, [(-.05, y, .72), (-.13, y, .72), (-.17, y, .69), (-.14, y, .65), (-.11, y, .67)], .008, col='#6A6866', n=6, reg=PLASTER)
    return mb
def p_rope_post(R):
    mb = MB(); pole(mb, R, (0, 0, 0), (.02, 0, .52), .060, '#8A7258'); lash(mb, (.01, 0, .36), .068, k=8); box(mb, R, (0, 0, .03), (.34, .34, .06), '#7E5E40', bev=.014); return mb
def fold_net(mb, R, x, y, z, w=.38, d=.24, h=.15, col='#B99C6C'):
    """Pila di rete piegata: strati morbidi con la maglia in rilievo."""
    k = max(2, round(h/.045))
    for i in range(k):
        c = tuple_hex(col, R.uniform(.84, 1.05)); q = R.uniform(.92, 1.04); soft(mb, (x+R.uniform(-.012, .012), y, z+h*i/k), (w*q, d*q, h/k*1.25), c, 4, .06, 18, 6)
        for j in range(7): u = -.46+.92*j/6; tube(mb, [(x+w*q*u, y-d*q*.51, z+h*(i+.10)/k), (x+w*q*(u+.055), y-d*q*.525, z+h*(i+.5)/k), (x+w*q*u, y-d*q*.51, z+h*(i+.95)/k)], .0045, col='#E0CBA0' if 'B9' in col else tuple_hex(col, 1.25), n=4, reg=PLASTER, k=1)
    tube(mb, [(x, y-d*.56, z), (x, y-d*.57, z+h), (x, y, z+h+.022), (x, y+d*.5, z+h)], .008, col='#8A6438', n=5, reg=PLASTER)
def fill_nets(mb, R, w, k):
    c = ('#B99C6C', '#8E9698', '#A8804E', '#6E7E86'); x = -w/2+.24
    while x < w/2-.18: fold_net(mb, R, x, -.14, 0, R.uniform(.32, .42), .22, R.uniform(.12, .20), R.choice(c)); x += R.uniform(.46, .56)
    jar(mb, w/2-.10, -.13, 0, '#B8693E', .18, .065, .6)
def p_spool_bench(R, w=2.5):
    """Banco lungo del retaio: rocchetti, forbici, aghi, gomitoli nelle ceste sotto."""
    mb = MB(); h = .80
    for i in range(3): box(mb, R, (0, -.09-.19*i, h-.03), (w, .185, .065), R.choice(('#A07850', '#94704A', '#AC845A')), 0, bev=.014)
    for sx in (-1, 0, 1): [pole(mb, R, (sx*(w/2-.16), y, 0), (sx*(w/2-.18), y, h-.06), .050, '#7E5E40') for y in (-.12, -.46)]; box(mb, R, (sx*(w/2-.17), -.29, .20), (.07, .42, .07), '#7E5E40', 1, bev=.014)
    box(mb, R, (0, -.29, .19), (w-.3, .36, .035), '#8A6844', 0, bev=.010); [spool(mb, R, -w*.18+.17*i, -.17, h, c) for i, c in enumerate(('#E6DAC0', '#D9A62E', '#5E8A3E', '#B8392A', '#5E8CB8'))]; [needle(mb, R, x, y, h, a) for x, y, a in ((.30, -.36, 20), (.42, -.44, -35), (.80, -.30, 70))]
    for s_ in (-1, 1): tube(mb, [(-.42, -.40, h+.012), (-.42+.10, -.40+s_*.035, h+.012), (-.42+.17, -.40+s_*.02, h+.012), (-.42+.10, -.40+s_*.006, h+.012), (-.42, -.40, h+.012)], .006, col='#6A6866', n=5, reg=PLASTER); seg(mb, R, (-.42, -.40, h+.010), (-.60, -.40+s_*.014, h+.010), (.018, .004), '#8E959A', .001)
    for x, c in ((-.78, '#6E5238'), (.02, '#8A6A44'), (.78, '#A8804E')): reed_basket(mb, R, 'bowl', x, -.28, .21, 1.25); [yarnball(mb, R, x+dx, -.28+dy, .30, .075, c) for dx, dy in ((-.07, 0), (.08, .03), (0, -.08))]
    lamp(mb, R, -w/2+.22, -.20, h+.40, .95); return mb
def fleece(mb, R, c, s, col='#E2D3AE'):
    """Vello di pecora: ciocche arricciate su una forma morbida."""
    soft(mb, c, s, col, 3, .06, 20, 9); n = round(95*s[0]*s[1]/.16)
    for i in range(n): u, v = R.uniform(-.5, .5), R.uniform(-.5, .5); e = max(abs(u), abs(v)); x, y = c[0]+u*s[0]*1.04, c[1]+v*s[1]*1.04; q = R.uniform(.022, .036); soft(mb, (x, y, c[2]+s[2]*(.86-1.1*max(0, e-.38)/.12*.6)-.01), (q*1.7, q*1.4, q), tuple_hex(col, R.uniform(.86, 1.06)), 2, .25, 7, 5)
def p_fleece_stool(R):
    mb = MB(); w = .52; [pole(mb, R, (sx*.19, sy*.15, 0), (sx*.16, sy*.12, .36), .034, '#7E5E40') for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, .37), (w, .40, .05), '#8A6844', bev=.014); fleece(mb, R, (0, 0, .385), (w+.08, .46, .10)); needle(mb, R, .02, .02, .485, 30); return mb
def p_brazier(R, pot=True):
    """Braciere di ghisa su tre piedi con brace viva, e il pentolino di pece."""
    mb = MB(); [curve_seg(mb, R, (.10*math.cos(a), .10*math.sin(a), .22), (.22*math.cos(a), .22*math.sin(a), .20), (.20*math.cos(a), .20*math.sin(a), 0), (.030, .030), '#4E4A48') for a in (.5, 2.6, 4.7)]; turn(mb, [(0, .16, .6), (.12, .17, .7), (.20, .24, 1), (.215, .32, 1), (.225, .335, 1), (.20, .33, .8), (.17, .25, .5), (0, .24, .5)], '#4E4A48', n=26)
    with put(mb, 0, 0, .245): embers(mb, R, .27, .27, 26, .055, .8)
    if pot: [rod(mb, (.21*math.cos(a), .21*math.sin(a), .33), (.10*math.cos(a), .10*math.sin(a), .43), .010) for a in (.5, 2.6, 4.7)]; turn(mb, [(0, .42, .6), (.10, .425, .7), (.135, .49, .9), (.12, .58, 1), (.135, .60, 1), (.115, .595, .8), (.10, .55, .4), (0, .55, .5)], '#3E3A38', n=24); turn(mb, [(.105, .565, 1), (0, .568, 1)], '#241C1A', n=20); rod(mb, (.02, 0, .56), (.16, -.05, .86), .012, '#A8804E', reg=W_PAINT[1])
    return mb
def p_dye_barrel(R):
    """Botte di corteccia da concia con una rete a bagno che trabocca."""
    mb = MB(); barrel(mb, R, .33, .66, '#8A4218', '#94683E'); f = lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), .60+.10*math.sin(math.pi*min(1, v*1.4))-max(0, v-.42)*.62)))(-2.3+1.5*u, lerp(.14, .355, min(1, v*2.2))+.02*math.sin(u*14))
    n, k = 12, 11; [tube(mb, [f(min(1, (i+((j+s_+i) % 2))/n), j/k) for j in range(k+1)], .0065, col='#7E3E1C', n=4, reg=PLASTER, k=1) for i in range(n) for s_ in (0, 1)]; rod(mb, (.08, .10, .50), (.34, .26, 1.02), .017, '#B08A58', reg=W_PAINT[1]); return mb
def p_traps(R):
    mb = MB(); trap(mb, R, 0, 0, 0, .27, .52); trap(mb, R, .02, .02, .34, .24, .50, 4); trap(mb, R, -.44, -.10, 0, .24, .48, 0, 30); return mb
def p_net_heap(R, r=.44):
    """Mucchio di rete da rammendare per terra, con navetta e gomitolo."""
    mb = MB()
    for i in range(42): a = R.uniform(0, 6.28); q = R.uniform(0, r*.7); c = Vector((q*math.cos(a), q*math.sin(a), .03+.14*(1-q/r)*R.uniform(.3, 1.))); s_ = R.uniform(.10, .24); b = R.uniform(0, 6.28); tube(mb, [c+Vector((s_*math.cos(b+t)*R.uniform(.7, 1.2), s_*.7*math.sin(b+t), .045*math.sin(3*t+i))) for t in (.9*j for j in range(6))], .0065, col=R.choice(('#B99C6C', '#C9AE7E', '#A48456')), n=4, reg=PLASTER, k=2)
    needle(mb, R, .30, -.34, .004, 25); return mb
def reed_stalk(mb, R, p, h, lean, col, head=False, leaf_=True):
    p = Vector(p); d = Vector((lean[0], lean[1], 1)).normalized(); q = p+d*h; m = p+d*h*.5+Vector((lean[0], lean[1], 0))*-.05; tube(mb, [p, m, q], .007, .0045, col, 5, W_PAINT[1], 3)
    if head: tube(mb, [q-d*.05, q+d*.13], .017, .016, '#5E3A20', 8, PLASTER, 2); tube(mb, [q+d*.13, q+d*.22], .004, .002, '#B08A50', 4, PLASTER, 1)
    if leaf_:
        for k in range(2): a = R.uniform(0, 6.28); o = p+d*h*R.uniform(.25, .6); L = R.uniform(.25, .5); s_ = Vector((math.cos(a), math.sin(a), 0)); w = s_.cross(Vector((0, 0, 1)))*.009; V = [o-w, o+w, o+d*L*.6+s_*.07+w*.8, o+d*L*.6+s_*.07-w*.8, o+d*L*.92+s_*.20]; tn = tint(mb, tuple_hex(col, 1.1)); tn.__enter__(); both(mb, V, [(0, 1, 2, 3), (3, 2, 4)], [uv(PLASTER, .5, .1+.15*i) for i in range(5)], [.75, .75, 1, 1, 1.05]); tn.__exit__(None, None, None)
def p_reed_sheaf(R, h=1.5, r=.15, k=34, cols=('#7E8A46', '#93984E', '#6E7A3C'), heads=.3, potted=False):
    """Covone di canne legato in vita, ritto contro il muro; qualche tifa."""
    mb = MB(); z0 = .16 if potted else 0
    for i in range(k): a = 2.4*i; q = r*math.sqrt((i+.5)/k); reed_stalk(mb, R, (q*math.cos(a)*1.15, q*math.sin(a)*1.15, z0), h*R.uniform(.78, 1.08), (math.cos(a)*q*.75, math.sin(a)*q*.75), R.choice(cols), R.random() < heads)
    lash(mb, (0, 0, h*.30+z0), r*1.12, (0, 0, 1), 5, .013); lash(mb, (0, 0, h*.12+z0), r*1.12, (0, 0, 1), 3, .012) if not potted else None
    if potted: turn(mb, [(0, 0, .6), (r*1.05, 0, .7), (r*1.25, .26, 1), (r*1.30, .29, 1), (r*1.12, .28, .8), (r*1.0, .2, .4), (0, .2, .3)], '#A9A08E', n=26, wob=.02)
    return mb
def wick(mb, prof, col=None, c=(0, 0, 0), n=30, rep=3):
    """Vimini tornito con giri d'intreccio in rilievo."""
    P = [];
    for (r0, z0, s0), (r1, z1, s1) in zip(prof, prof[1:]):
        k = max(1, round(math.hypot(r1-r0, z1-z0)/.016)); P += [(lerp(r0, r1, i/k)+.0045*(len(P)+i) % 2*.0045*0+(.0045 if (len(P)+i) % 2 else -.0015), lerp(z0, z1, i/k), lerp(s0, s1, i/k)*(1.06 if (len(P)+i) % 2 else .66)) for i in range(k)]
    P.append(prof[-1]); m = n+1; vs, us, cs = [], [], []
    for j, (r_, z, q) in enumerate(P):
        for i in range(m): a = 6.2832*(i % n)/n; w = 1. if (i+j//2) % 2 else -1.; k = r_+(.0035*w if r_ > .02 else 0); vs.append((c[0]+k*math.cos(a), c[1]+k*math.sin(a), c[2]+z)); us.append(uv(PLASTER, tri_wave(i/n*2), tri_wave(j*.03))); cs.append(q*(1. if w > 0 else .70))
    with tint(mb, col or '#C99A58'): mb.add(vs, [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(len(P)-1) for i in range(n)], us, cs)
def reed_basket(mb, R, kind, x, y, z, s=1.):
    c = R.choice(('#E0B878', '#C99A58', '#D2A866', '#B8864A')); w = '#8A5E30'
    with put(mb, x, y, z, R.uniform(0, 360), s=s):
        if kind == 'tray':
            with put(mb, 0, 0, .165, 0, 78): wick(mb, [(0, 0, .8), (.13, .004, .9), (.165, .035, 1), (.170, .037, 1), (.155, .010, .7)], c); ring_rod(mb, (0, 0, .037), .167, .007, w, 26)
        elif kind == 'bowl': wick(mb, [(0, .004, .6), (.10, 0, .7), (.15, .07, 1), (.17, .10, 1.05), (.16, .095, .8), (.12, .03, .45), (0, .02, .4)], c); ring_rod(mb, (0, 0, .10), .168, .008, w, 26)
        elif kind == 'hive': wick(mb, [(.10, 0, .7), (.135, .05, .9), (.13, .14, 1), (.085, .215, 1), (.03, .25, 1), (0, .255, 1)], c); ring_rod(mb, (0, 0, .265), .020, .006, w, 12, 'y'); ring_rod(mb, (0, 0, .145), .134, .006, w, 26)
        elif kind == 'lid': wick(mb, [(0, 0, .6), (.11, 0, .7), (.14, .08, 1), (.12, .17, 1), (.125, .175, 1), (.09, .215, 1), (.02, .235, 1), (0, .236, 1)], c); soft(mb, (0, 0, .235), (.04, .04, .03), w, 2, .1, 10, 7)
        elif kind == 'hat': wick(mb, [(0, .115, 1), (.055, .112, 1), (.085, .06, .9), (.095, .02, .7), (.20, .006, 1), (.215, .002, 1)], c); ring_rod(mb, (0, 0, .030), .096, .009, R.choice(('#4F9486', '#B8452E')), 24)
        else:
            q = 1.25 if kind == 'tall' else 1.; wick(mb, [(0, 0, .6), (.10, 0, .7), (.135, .06, .95), (.14, .13*q, 1), (.13, .16*q, 1.05), (.12, .155*q, .8), (.10, .05, .4), (0, .03, .35)], c); ring_rod(mb, (0, 0, .16*q), .131, .008, w, 26); tube(mb, [(.130*math.cos(t), 0, .15*q+.17*math.sin(t)) for t in (math.pi*i/8 for i in range(9))], .009, col=w, n=6, reg=W_PAINT[1], k=2)
def p_basket_rack(R, w=1.9):
    """Scaffale a gradoni con i cesti finiti: vassoi, cappelli, ceste col manico."""
    mb = MB(); lv = ((.50, .52, ('hive', 'hat', 'tall', 'lid', 'hive')), (.92, .38, ('lid', 'hive', 'tall', 'hand', 'lid')), (1.34, .28, ('tray', 'tray', 'bowl', 'hand', 'tray')))
    for sx in (-1, 1): [box(mb, R, (sx*w/2, -d/2, z/2+.02), (.06, d*.96, z+.04+(.26 if z > 1.2 else 0)), '#7E6248', 2, bev=.014) for z, d, _ in lv]
    for z, d, K in lv: [box(mb, R, (0, -d*(i+.5)/2, z), (w+.10, d/2-.006, .04), R.choice(('#8E7050', '#9A7C58', '#84684A')), 0, bev=.010) for i in range(2)]; [reed_basket(mb, R, k, -w/2+.20+(w-.40)*i/(len(K)-1), -d*.52, z+.02, R.uniform(.95, 1.15)) for i, k in enumerate(K)]
    [reed_basket(mb, R, k, x, -.28, 0, 1.3) for x, k in ((-.5, 'bowl'), (.1, 'lid'), (.6, 'bowl'))]; return mb
def p_giant_basket(R):
    """Tavolo tondo basso con un cesto gigante a meta': coste aperte come un fiore, vimini e attrezzi attorno."""
    mb = MB(); h = .50; B = ngon(.82, 40); n = 7
    for i in range(n): y = -.82+1.64*i/n; tile(mb, R, clip(rect_poly(-.85, .85, y, y+1.64/n), B), R.choice(('#8E6E4C', '#9A7A56', '#84664A')), W_PAINT, h, bev=.012, h=.07, gap=.003, wood=True)
    [pole(mb, R, (.58*math.cos(a), .58*math.sin(a), 0), (.54*math.cos(a), .54*math.sin(a), h-.06), .075, '#7A5E44') for a in (.4, 1.66, 2.9, 4.2, 5.45)]; ring_rod(mb, (0, 0, h-.045), .80, .014, '#6E5236', 40)
    pr = lambda z: .30+.24*(z/.34)**.8; wick(mb, [(0, h, .6), (.28, h, .7), (pr(.05), h+.05, .9), (pr(.15), h+.15, 1), (pr(.25), h+.25, 1), (pr(.34), h+.34, 1.05), (pr(.34)-.02, h+.335, .8), (pr(.15)-.03, h+.14, .5), (0, h+.02, .4)], '#D29A50', n=48, rep=5)
    for i in range(38):                                                                             # coste
        a = 6.2832*i/38+R.uniform(-.03, .03); L = R.uniform(.30, .46); s_ = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-s_.y, s_.x, 0))*.017; P = [s_*(pr(.02)+.006)+Vector((0, 0, h+.02)), s_*(pr(.34)+.008)+Vector((0, 0, h+.34)), s_*(pr(.34)+L*.45)+Vector((0, 0, h+.34+L*.72)), s_*(pr(.34)+L*.80)+Vector((0, 0, h+.34+L))]; V = [q+w*k*(1-.35*(j == 3)) for j, q in enumerate(P) for k in (-1, 1)]; F_ = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(3)]
        with tint(mb, R.choice(('#D9A860', '#C98E48', '#E2B874'))): both(mb, V, F_, [uv(W_PAINT[1], .2+.2*j, .3+.3*k) for j in range(4) for k in (0, 1)], [.7, .7, .9, .9, 1, 1, 1.06, 1.06])
    for z in (.10, .20, .30): ring_rod(mb, (0, 0, h+z), pr(z)+.016, .010, '#A8743A', 48)
    for i in range(46): a = R.uniform(0, 6.28); q = R.uniform(.62, .78); L = R.uniform(.10, .26); b = R.uniform(0, 6.28); c = Vector((q*math.cos(a), q*math.sin(a), h+.006+.004*(i % 3))); rod(mb, c, c+Vector((L*math.cos(b), L*math.sin(b), .004)), .0045, R.choice(('#D9B26A', '#C9A050', '#E6C888')), n=4) if (c+Vector((L*math.cos(b), L*math.sin(b), 0))).xy.length < .84 else None
    knife(mb, R, -.30, -.70, h, 20); mallet(mb, R, .46, -.60, h, 50); turn(mb, [(.05, 0, .8), (.055, .02, 1), (.05, .10, 1), (0, .10, 1)], '#D9C08A', (.66, -.28, h), PLASTER, 18); return mb
def p_soak_trough(R, L=1.6):
    """Truogolo scavato in un tronco, canne a bagno."""
    mb = MB(); f = lambda u, v: Vector((lerp(-L/2, L/2, u), .24*math.cos(math.pi*v), .36-.30*math.sin(math.pi*v)**.8))
    with tint(mb, '#7E6248'): sheet(mb, f, 8, 12, W_PAINT[1], lambda u, v: .75+.25*abs(math.cos(math.pi*v)), lambda u, v: (u*.9, v*.8), flip=True); sheet(mb, lambda u, v: Vector((lerp(-L/2+.05, L/2-.05, u), .205*math.cos(math.pi*v), .365-.24*math.sin(math.pi*v)**.8)), 8, 12, W_PAINT[1], .50, lambda u, v: (u*.9, v*.8))
    for s_ in (-1, 1): box(mb, R, (s_*(L/2-.03), 0, .21), (.07, .42, .30), '#8A6C4E', 1, bev=.020); box(mb, R, (0, s_*.225, .365), (L, .055, .03), '#8A6C4E', 0, bev=.010); [pole(mb, R, (s_*L*.32, q*.24, 0), (s_*L*.32, -q*.10, .16), .032, '#6E5640') for q in (-1, 1)]
    with tint(mb, '#7FA3A0'): quad(mb, [(-L/2+.06, -.185, .27), (L/2-.06, -.185, .27), (L/2-.06, .185, .27), (-L/2+.06, .185, .27)], PLASTER, 1.)
    for i in range(30): y = R.uniform(-.13, .13); x = R.uniform(-.68, -.2)*L/1.6; rod(mb, (x, y, .24+R.uniform(0, .05)), (x+R.uniform(.7, 1.15), y+R.uniform(-.10, .10), .32+R.uniform(0, .34)*(i % 3 == 0)), .0065, R.choice(('#93984E', '#C4A05E', '#7E8A46', '#D9B26A')), n=5)
    return mb
def p_split_bench(R):
    mb = MB(); box(mb, R, (0, 0, .40), (1.15, .30, .07), '#94744E', 0, bev=.018); [box(mb, R, (s_*.42, 0, .19), (.08, .26, .37), '#7E6248', 2, Matrix.Rotation(s_*.10, 4, 'Y'), .014) for s_ in (-1, 1)]; mallet(mb, R, -.05, .04, .436, 10); knife(mb, R, -.34, -.03, .436, 30)
    for i in range(26): y = R.uniform(-.09, .09); rod(mb, (.16+R.uniform(-.1, .05), y, .442+.008*(i % 4)), (.62+R.uniform(-.1, .14), y+R.uniform(-.05, .05), .445+.008*(i % 4)), .0055, R.choice(('#D9B26A', '#C4A05E', '#B08A4A')), n=4)
    return mb
def p_zigzag_mat(R, w=1.25, h=1.75):
    """Telaio di pertiche con una stuoia a zig zag miele e bruno, ordito ancora sciolto in basso."""
    mb = MB(); [pole(mb, R, (s_*(w/2+.10), -.10, 0), (s_*(w/2+.10), -.06, h+.10), .040, '#75604A') for s_ in (-1, 1)]; [pole(mb, R, (-w/2-.24, -.11, z), (w/2+.24, -.11, z), .034, '#7E6850') for z in (h-.02, .22)]; [lash(mb, (s_*(w/2+.10), -.09, z), .055, (1, 0, 1), 4, .011) for s_ in (-1, 1) for z in (h-.02, .22)]
    A, B = hx('#D2A24C'), hx('#6A3A1E'); f = lambda u, v: Vector((w*(u-.5)*(1+.012*math.sin(v*30)), -.115-.006*((round(u*56)+round(v*52)) % 2)-.010*math.sin(v*5), lerp(.52, h-.05, v))); z_ = lambda u, v: B if ((v*52-9*abs(((u*3.5) % 1)*2-1)) % 14) < 5.5 else A
    [sheet(mb, f, 56, 52, PLASTER, lambda u, v: tuple(k*(.80 if (round(u*56)+round(v*52)) % 2 else 1.04) for k in z_(u, v)), lambda u, v: (tri_wave(u*4), tri_wave(v*4)), flip=fl, smooth=False) for fl in (False, True)]
    for i in range(38): x = w*((i+.5)/38-.5); rod(mb, (x, -.115, .54), (x+R.uniform(-.02, .02), -.115, R.uniform(.20, .30)), .005, R.choice(('#D9B26A', '#C4A05E')), n=4); rod(mb, (x, -.115, h-.07), (x, -.115, h+.015), .005, '#C4A05E', n=4)
    return mb
def p_ball_lantern(R, r=.17, drop=.45):
    """Lanterna di canne intrecciate a sfera: la luce esce dai fori."""
    mb = MB(); tube(mb, [(0, 0, 0), (0, 0, -drop)], .008, col=ROPE, n=5, reg=PLASTER, k=1); c = Vector((0, 0, -drop-r))
    with glow(mb, '#FFC66E'): soft(mb, (0, 0, c.z-.055), (.11, .11, .12), '#FFC66E', 2, 0, 12, 9)
    for i in range(30):
        a = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8))).normalized(); b = a.orthogonal().normalized(); d = a.cross(b); tube(mb, [c+(b*math.cos(t)+d*math.sin(t))*r*(1+.02*math.sin(i)) for t in (6.2832*j/16 for j in range(17))], .0062, col=R.choice(('#B07A3A', '#C48E48', '#96622C')), n=5, reg=W_PAINT[1], k=1)
    ring_rod(mb, (0, 0, -drop-.012), .045, .010, '#8A5A2A', 14); mb.hung = True; return mb
def p_reed_boat_model(R, L=.85, drop=.75):
    """Modellino di barca di canne appeso alla trave."""
    mb = MB(); g = lambda t: .16*abs(2*t-1)**2.3
    for i in range(16):
        a = math.pi*(i+.5)/16; tube(mb, [(L*(t-.5), .13*math.cos(a)*max(.06, 1-abs(2*t-1)**2.6), -.10*math.sin(a)*max(.1, 1-abs(2*t-1)**3)+g(t)) for t in (j/10 for j in range(11))], .016, .013, R.choice(('#C9A050', '#D9B26A', '#B08A44')), 6, W_PAINT[1], 1)
    [lash(mb, (L*(t-.5), 0, g(t)-.03), .10*max(.25, 1-abs(2*t-1)**2.6), (1, 0, 0), 2, .008, '#7E5A30') for t in (.16, .33, .5, .67, .84)]; [tube(mb, [(sx*L*.36, 0, g(.86)), (0, 0, drop)], .006, col=ROPE, n=5, reg=PLASTER, k=1) for sx in (-1, 1)]; tube(mb, [(0, 0, drop), (0, 0, drop+.30)], .007, col=ROPE, n=5, reg=PLASTER, k=1); return mb
def clippings(mb, R, x0, x1, y0, y1, k, cols=('#D9B26A', '#C4A05E', '#E6C888', '#A8894A')):
    for _ in range(k): x, y, a, L = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(0, 3.14), R.uniform(.05, .20); dx, dy = L*math.cos(a), L*math.sin(a); w = (-math.sin(a)*.005, math.cos(a)*.005); z = .006+R.uniform(0, .006); tn = tint(mb, R.choice(cols)); tn.__enter__(); mb.add([(x-w[0], y-w[1], z), (x+dx-w[0], y+dy-w[1], z+.006), (x+dx+w[0], y+dy+w[1], z+.006), (x+w[0], y+w[1], z)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.95, 1, 1.05, .95], smooth=False); tn.__exit__(None, None, None)
# ---------- pezzi di casa
def p_clay_stove(R, col='#DCCBA8', pipe=2.6, bend=True, w=.92):
    """Stufa di fango a due corpi: bocca ad arco col fuoco vero, piano con la pentola, forno sopra, canna di coccio."""
    mb = MB(); d = .74; h = .72; S = lambda c, s, q=1.: soft(mb, c, s, tuple_hex(col, q), 7, .05, 26, 10, dark=.80)
    for sx in (-1, 1): S((sx*(w/2-.15), -d/2, 0), (.32, d, h))
    S((0, -.12, 0), (w*.9, .26, h)); S((0, -d/2, h-.17), (w+.02, d+.02, .20)); S((0, -d/2, 0), (w+.10, d+.12, .11), .92); ash(mb, .1, .1) if False else None
    with tint(mb, '#4A3428'): quad(mb, [(-w/2+.20, -.24, .1), (w/2-.20, -.24, .1), (w/2-.20, -.24, h-.1), (-w/2+.20, -.24, h-.1)], PLASTER, .5)
    r = w/2-.27
    for i in range(9): a = math.pi*(i+.5)/9; box(mb, R, ((r+.05)*math.cos(a), -d-.005, .30+(r+.05)*math.sin(a)), (.11, .09, .125), R.choice(('#B8704A', '#A8603E', '#C47E54')), 2, Matrix.Rotation(-a, 4, 'Y'), .016)
    with put(mb, 0, -.42, .115): embers(mb, R, .32, .30, 22, .06, .8); [pole(mb, R, (-.15, y, .05+z), (.15, y+.04, .06+z), .035, '#5A4234') for y, z in ((-.06, 0), (.06, 0), (0, .05))]
    with put(mb, 0, -.42, .17): flame(mb, R, .30, .24, 3)
    S((.02, -.26, h+.02), (w*.62, .46, .46)); S((.02, -.22, h+.40), (w*.36, .34, .22)); turn_y_at(mb, (.02, -.50, h+.24), .115, .03, '#4A3428'); [box(mb, R, (.02+.135*math.cos(a), -.505, h+.24+.135*math.sin(a)), (.07, .05, .075), '#B8704A', 2, Matrix.Rotation(-a, 4, 'Y'), .012) for a in (6.2832*i/11 for i in range(11))]
    c = '#B0563A'; z0 = h+.55; P = [(.02, -.20, z0), (.02, -.20, 1.72)]+([(.10, -.20, 1.90), (.16, -.20, 2.06)] if bend else [])+[(.16 if bend else .02, -.20, pipe)]; tube(mb, P, .075, col=c, n=16, reg=PLASTER, k=5); [turn(mb, [(.080, -.03, .8), (.092, 0, 1), (.080, .03, 1)], tuple_hex(c, 1.12), (P[k][0], -.20, z), n=20) for k, z in ((1, 1.62), (-1, 2.20), (0, z0+.06))]
    kettle(mb, R, -w*.28, -.52, h+.03, '#4E4A48'); return mb
def p_boat_bed(R, L=2.0, w=1.15, cols=('#B8432F', '#E6DABA', '#D9A64A', '#3F7A78', '#E2D2AE'), hull='#5E9486', wood='#8A5E38'):
    """Letto fatto con una barca tagliata: ordinate in vista, fasciame dipinto, trapunta. Testata a +Y."""
    mb = MB(); H = lambda t: .50+.30*abs(2*t-1)**2.2
    for sx in (-1, 1):
        for i in range(4):
            v0, v1 = i/4, (i+1)/4-.012; f = lambda u, v: (lambda t, q: Vector((sx*(w/2+.02)*(1-.10*abs(2*t-1)**2.2)*(.80+.20*q**.6), L*(t-.5), .10+(H(t)-.10)*q)))(u, lerp(v0, v1, v))
            with tint(mb, R.choice((hull, tuple_hex(hull, .9), tuple_hex(hull, 1.08)))): sheet(mb, lambda u, v: f(u, v)+Vector((sx*.018*v, 0, 0)), 18, 2, W_PAINT[1], lambda u, v: lerp(.74, 1, v), lambda u, v: (u*.95, .1+.2*v), flip=sx < 0); sheet(mb, lambda u, v: f(u, v)*.985, 18, 2, W_PAINT[1], .6, lambda u, v: (u*.95, .1+.2*v), flip=sx > 0)
        tube(mb, [(sx*(w/2+.035)*(1-.10*abs(2*t-1)**2.2), L*(t-.5), H(t)+.01) for t in (i/10 for i in range(11))], .032, col=wood, n=8, reg=W_PAINT[1], k=2)
        for t in (.14, .38, .62, .86): curve_seg(mb, R, (sx*(w/2-.16), L*(t-.5), .07), (sx*(w/2+.07), L*(t-.5), .16), (sx*(w/2+.075)*(1-.10*abs(2*t-1)**2.2), L*(t-.5), H(t)+.05), (.055, .060), wood)
    for sy, h in ((1, 1.18), (-1, .86)):
        [box(mb, R, (0, sy*(L/2-.02), .16+.135*i), (w*(.80+.04*i), .05, .128), tuple_hex(hull, R.uniform(.88, 1.06)), 0, bev=.010) for i in range(int((h-.18)/.135))]; [(pole(mb, R, (sx*(w/2-.04), sy*(L/2+.01), 0), (sx*(w/2+.02), sy*(L/2+.05), h+.10), .045, wood), soft(mb, (sx*(w/2+.02), sy*(L/2+.05), h+.08), (.11, .11, .12), wood, 2, .05, 14, 9)) for sx in (-1, 1)]; tube(mb, [(-w/2, sy*(L/2+.02), h-.04), (0, sy*(L/2+.02), h+.06), (w/2, sy*(L/2+.02), h-.04)], .038, col=wood, n=9, reg=W_PAINT[1])
    soft(mb, (0, 0, .26), (w*.92, L*.94, .26), '#EFE4CC', 4, .02, 28, 9); quilt(mb, w*.84, L*.62, .515, cols, (7, 7), L*.20, .10); [cushion(mb, (x, L*.36, .56), .44, c, -30, r, .15) for x, c, r in ((-.26, '#F0E6D0', 6), (.24, hull, -5))]; return mb
def p_net_drape(R, w=1.5, drop=.62, col='#D9CDB0'):
    """Rete fine drappeggiata come tenda da letto."""
    mb = MB(); f = lambda u, v: Vector((w*(u-.5), -.05-.03*math.sin(u*16)*v, -.16*math.sin(math.pi*((u*2.) % 1))*(1-v)-drop*v*(.75+.25*math.sin(u*5)))); n, k = 26, 12
    [tube(mb, [f(min(1, (i+((j+s_+i) % 2))/n), j/k) for j in range(k+1)], .0042, col=col, n=4, reg=PLASTER, k=1, caps=False) for i in range(n) for s_ in (0, 1)]; tube(mb, [f(i/n, 0) for i in range(n+1)], .009, col=ROPE, n=5, reg=PLASTER, k=1); return mb
def p_framed_boat(R, w=.42, h=.32, sky='#C9BE9A', sea='#6E9A96', sail='#B8593A'):
    """Quadretto dipinto: una barca sull'acqua, dentro una cornice di pezzi di fasciame."""
    mb = MB(); [box(mb, R, (0, -.03, s_*(h/2)), (w+.10, .045, .055), '#8A5E38', 0, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.03, 0), (.055, .045, h), '#7E5432', 2, bev=.010) for s_ in (-1, 1)]; P = lambda pts, c, y: (lambda V: (lambda t: (t.__enter__(), mb.add(V, [tuple(range(len(V)))], [uv(PLASTER, .3+x, .4+z) for x, _, z in V], [1.]*len(V), smooth=False), t.__exit__(None, None, None)))(tint(mb, c)))([(x*w/2, y, z*h/2) for x, z in pts])
    P(((-1, -1), (1, -1), (1, 1), (-1, 1)), sky, -.012); P(((-1, -1), (1, -1), (1, -.18), (.3, -.10), (-.3, -.20), (-1, -.12)), sea, -.014); P(((-.48, -.16), (-.36, -.42), (.34, -.42), (.52, -.12), (0, -.24)), '#5E3E28', -.017); P(((-.02, -.20), (.40, -.14), (.02, .72)), sail, -.018); P(((-.08, -.20), (-.06, .60), (-.34, -.16)), tuple_hex(sail, 1.2), -.018); return mb
def p_shell_mirror(R):
    mb = MB(); n = 26; [soft(mb, (.21*math.cos(a), -.035, .29*math.sin(a)-.03), (.075, .05, .06), R.choice(('#8A6440', '#7E5A3A', '#97704A')), 2.4, .15, 10, 7) for a in (6.2832*i/n for i in range(n))]
    with tint(mb, '#C4D2D0'): mb.add([(0, -.030, 0)]+[(.19*math.cos(6.2832*i/n), -.030, .27*math.sin(6.2832*i/n)) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5+.3*math.cos(i), .5) for i in range(n+1)], [1.05]+[.80+.25*(math.sin(6.2832*i/n+.8) > 0) for i in range(n)], smooth=False)
    return mb
def p_toy_boats(R, w=1.3, k=4):
    mb = MB(); box(mb, R, (0, -.14, 0), (w, .27, .04), '#8A6240', 0, bev=.012); [curve_seg(mb, R, (s_*w*.36, -.02, -.24), (s_*w*.36, -.06, -.06), (s_*w*.36, -.22, -.03), (.045, .045), '#7A5434') for s_ in (-1, 1)]
    for i in range(k):
        with put(mb, -w*.32+w*.62*i/(k-1), -.13, .055, 70+R.uniform(-9, 9), s=.36): boat_hull(mb, R, 1.0, .34, .20, ('#A8703E', '#B8824C', '#94602F')) ; [box(mb, R, (x, 0, .20), (.07, .27, .02), '#7A4A2A', 1, bev=.004) for x in (-.2, .1)]
    merge(mb, _tinbox(R), w*.42, -.13, .02); return mb
def _tinbox(R): m = MB(); box(m, R, (0, 0, .055), (.17, .14, .11), '#7E5A38', bev=.010); box(m, R, (0, 0, .118), (.185, .155, .025), '#8E6A44', bev=.008); return m
def pie(mb, R, x, y, z, r=.17):
    """Torta di pesce con crosta a treccia."""
    turn(mb, [(r*.80, 0, .7), (r, .045, 1), (r*1.04, .05, 1), (r*.96, .05, .8)], '#9A5A38', (x, y, z), n=30); soft(mb, (x, y, z+.022), (r*1.94, r*1.94, .070), '#D6983E', 2.6, .03, 26, 10); [tube(mb, [(x-r*.86*math.cos(a)+q*math.sin(a), y-r*.86*math.sin(a)-q*math.cos(a), z+.056), (x+q*math.sin(a), y-q*math.cos(a), z+.094), (x+r*.86*math.cos(a)+q*math.sin(a), y+r*.86*math.sin(a)-q*math.cos(a), z+.056)], .010, col='#E6B45E', n=6, reg=PLASTER) for a in (.6, 2.17) for q in (-.06, 0, .06)]; ring_rod(mb, (x, y, z+.055), r*.93, .013, '#C9862E', 30)
def p_rudder_table(R):
    """Tavolo ricavato da un vecchio timone su cavalletti, con la cena servita."""
    mb = MB(); h = .76; O_ = [(-.78, -.30), (-.40, -.40), (.45, -.42), (.80, -.32), (.86, 0), (.78, .34), (.30, .42), (-.45, .38), (-.80, .26)]
    for i in range(5): y = -.43+.172*i; [tile(mb, R, clip(rect_poly(-.9, .9, y, y+.172), O_), R.choice(('#A87E52', '#9C744A', '#B48A5C')), W_PAINT, h, bev=.012, h=.06, gap=.003, wood=True)]
    [box(mb, R, (x, 0, h+.004), (.06, .70, .012), IRONC, 1, bev=.003) for x in (-.50, .52)]; [[seg(mb, R, (x, s_*.32, 0), (x, s_*.10, h-.06), (.065, .065), '#7E5A3A', .014) for s_ in (-1, 1)] for x in (-.52, .54)]; [box(mb, R, (x, 0, .30), (.05, .44, .06), '#7E5A3A', 1, bev=.010) for x in (-.52, .54)]; seg(mb, R, (-.52, 0, .30), (.54, 0, .30), (.05, .06), '#7E5A3A')
    pie(mb, R, -.32, .06, h, .17); [bowl(mb, x, y, h, .085, '#6E93A8') for x, y in ((.16, .20), (.20, .20), (.44, -.18))]; candle(mb, R, .40, .12, h, .10); [cup(mb, x, y, h, '#8E5A3A') for x, y in ((.02, -.12), (.62, .08))]; bottle(mb, .02, .28, h, '#9AB0A2', .24, .045); [spoon(mb, R, x, y, h, a) for x, y, a in ((-.02, -.30, 20), (.40, -.32, -10))]; crumbs(mb, R, -.2, -.15, h, .4, .2, 26); return mb
def p_nest_bed(R, r=.80):
    """Letto tondo di canne intrecciate come un nido, coperte spesse in disordine."""
    mb = MB()
    for i in range(170): a = R.uniform(0, 6.28); b = R.uniform(.35, .75); z = R.uniform(.04, .46); q = r+.05*math.sin(z*9)+R.uniform(-.03, .05); tube(mb, [(q*math.cos(a+b*t)*(1+.02*math.sin(i+t*5)), q*1.16*math.sin(a+b*t), z+R.uniform(-.03, .03)+.03*math.sin(t*3+i)) for t in (0, .33, .66, 1)], R.uniform(.012, .020), .010, R.choice(('#A87A40', '#8E6230', '#C4985A', '#7A5228', '#B88C4C')), 6, W_PAINT[1], 2)
    wick(mb, [(r*.93, 0, .7), (r*.97, .22, .9), (r*.98, .42, 1), (r*.90, .42, .8), (r*.88, .2, .5)], '#B8864A', n=48, rep=8) if False else turn(mb, [(r*.92, 0, .6), (r*.96, .22, .8), (r*.96, .42, .9), (r*.88, .43, .7), (r*.86, .2, .5)], '#8E6636', n=48)
    with stretch(mb, 1, 1.12, 1): soft(mb, (0, 0, .16), (2*r*.90, 2*r*.90, .36), '#EFE4CC', 2.6, .03, 32, 10)
    f = lambda u, v: (lambda x, y: Vector((x, y, .50+.045*n3((x*3, y*3, 0), 1.6)+.030*math.sin(x*9+y*4)-.30*max(0, math.hypot(x/r, y/r/1.14)-.90)**.9*1.6)))(lerp(-.86, .80, u)*r, lerp(-1.15, .28, v)*r); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, '#7E8F4A'): sheet(mb, f, 30, 26, PLASTER, lambda u, v: .86+.14*math.sin(u*15+v*6), lambda u, v: (tri_wave(u*2), tri_wave(v*2)))
    g = lambda u, v: f(lerp(.02, .62, u), lerp(.30, 1.05, v))+Vector((0, 0, .040+.020*math.sin(u*12+v*5)))
    with tint(mb, '#E6DABC'): sheet(mb, g, 24, 22, PLASTER, lambda u, v: .88+.12*math.sin(u*12+v*5+1), lambda u, v: (tri_wave(u*2), tri_wave(v*2)))
    mb.cls = o; [cushion(mb, (x, y, z), s_, c, -64, a, .17) for x, y, z, s_, c, a in ((-.36, .50, .57, .50, '#F0E6D0', 26), (.06, .62, .58, .52, '#EADFC4', 2), (.42, .44, .57, .46, '#8A9A52', -28), (-.08, .30, .60, .34, '#6E7E40', 10))]; return mb
def p_hanging_chair(R, top=2.6):
    """Poltrona a uovo intrecciata, appesa a una fune."""
    mb = MB(); z0 = .42; f = lambda u, v: (lambda a, t: Vector((.42*math.sin(t)*math.cos(a)*(1.05), .40*math.sin(t)*math.sin(a), z0+.52-.52*math.cos(t))))(lerp(-.62*math.pi+math.pi/2+.5, 1.62*math.pi-math.pi/2+.62, u), lerp(.02, .90, v)*math.pi)
    f = lambda u, v: (lambda a, t: Vector((.43*math.sin(t)*math.sin(a), .40*math.sin(t)*math.cos(a), z0+.56-.56*math.cos(t))))(lerp(-1, 1, u)*(math.pi if v < .36 else lerp(math.pi, 1.95, min(1, (v-.36)/.16))), lerp(.03, .97, v)*math.pi)
    with tint(mb, '#C08E4C'): [sheet(mb, f, 36, 26, PLASTER, lambda u, v: (.70 if (round(u*36)+round(v*26)) % 2 else 1.0)*(1. if fl else .72), lambda u, v: (tri_wave(u*5), tri_wave(v*3)), flip=fl) for fl in (True, False)]
    [tube(mb, [f(u, v/14) for v in range(15)], .009, col='#8A5E30', n=6, reg=W_PAINT[1], k=1) for u in (i/16 for i in range(17))]; [tube(mb, [f(i/30, v)*1.0 for i in range(31)], .008, col='#A87840', n=5, reg=W_PAINT[1], k=1) for v in (.14, .24, .34, .52, .66, .80, .90)]; tube(mb, [f(0, v) for v in (.36, .44, .52, .62, .72, .84, .97)], .020, col='#7A5028', n=8, reg=W_PAINT[1]); tube(mb, [f(1, v) for v in (.36, .44, .52, .62, .72, .84, .97)], .020, col='#7A5028', n=8, reg=W_PAINT[1]); tube(mb, [f(1, .36)]+[Vector((.43*math.sin(a), .42*math.cos(a), z0+.56-.56*math.cos(.36*math.pi))) for a in (3.14, 2.7, 3.5)][:1]+[f(0, .36)], .018, col='#7A5028', n=8, reg=W_PAINT[1])
    cushion(mb, (0, -.02, z0+.14), .56, '#7E8F4A', 0, 10, .46, .15); cushion(mb, (.04, .18, z0+.24), .40, '#F0E6D0', -20, -6, .15); tube(mb, [(0, 0, z0+1.08), (.01, 0, z0+1.5), (0, 0, top)], .018, col=ROPE, n=7, reg=PLASTER); lash(mb, (0, 0, z0+1.16), .030, (0, 0, 1), 6, .012); return mb
def p_hood_slab(R, zc=2.2, col='#D9B684'):
    """Focolare basso su una lastra di pietra, cappa di canne rivestita di fango, paiolo appeso."""
    mb = MB(); B = [(.62*math.cos(a)*(1+.06*math.sin(3*a)), -.62+.50*math.sin(a)*(1+.05*math.cos(5*a))) for a in (6.2832*i/22 for i in range(22))]; tile(mb, R, B, '#B4AA98', S_PAINT, .15, bev=.05, h=.15, gap=0)
    F_ = lambda u, v: (lambda x, d, z: Vector((x, -d, z)))((u-.5)*2*lerp(.72, .20, v**.62)*(1-.10*math.sin(math.pi*v)), lerp(.92, .30, v**.62)*max(0., math.sin(math.pi*u))**.45, lerp(1.30, zc, v)+.03*math.sin(u*9)*(1-v))
    with tint(mb, col): sheet(mb, F_, 26, 18, PLASTER, lambda u, v: lerp(.80, 1., min(1, v*3))*(.94+.10*n3((u*5, v*5, 0), 1.2)), lambda u, v: (.05+.9*u, .05+.9*v))
    with tint(mb, '#4A362A'): sheet(mb, lambda u, v: (lambda q: Vector((q.x*.96, q.y*.93, q.z)))(F_(u, v)), 26, 18, PLASTER, .5, lambda u, v: (u, v), flip=True)
    tube(mb, [F_(i/18, 0) for i in range(19)], .040, col=tuple_hex(col, .92), n=9, reg=PLASTER, k=1); [soft(mb, F_(u, .05)+Vector((0, -.02, .0)), (.06, .04, .06), '#C98A5A', 2, .1, 9, 7) for u in (.2, .35, .5, .65, .8)]
    with put(mb, 0, -.62, .155): embers(mb, R, .44, .36, 34, .065, .75); [pole(mb, R, (.30*math.cos(a), .24*math.sin(a), .03), (.05*math.cos(a), .04*math.sin(a), .13), .035, '#5A4434') for a in (.3, 1.35, 2.4, 3.5, 4.5, 5.5)]
    with put(mb, 0, -.62, .20): flame(mb, R, .34, .30, 4)
    rod(mb, (-.66, -.62, 1.16), (.66, -.62, 1.16), .017, '#5E4632', reg=W_PAINT[1]); [pole(mb, R, (s_*.62, -.62, .12), (s_*.64, -.62, 1.22), .026, '#6E543C') for s_ in (-1, 1)]; tube(mb, [(0, -.62, 1.16), (0, -.62, .92)], .008, col='#4E4A48', n=6, reg=PLASTER, k=1); merge(mb, p_pot_iron(R, .82, '#B07A3A'), 0, -.62, .52); return mb
def p_tea_table(R, r=.52, h=.36):
    mb = MB(); turn(mb, [(r-.02, h-.05, .7), (r, h-.04, .9), (r, h-.010, 1), (r-.014, h, 1), (r*.7, h+.0005, .95), (r*.68, h-.001, .84), (r*.4, h+.0005, 1), (0, h+.001, 1)], '#8E5E38', reg=W_PAINT[1], n=40); [box(mb, R, (r*.62*math.cos(a), r*.62*math.sin(a), h/2-.03), (.10, .10, h-.05), '#7A4E30', 2, Matrix.Rotation(a, 4, 'Z'), .016) for a in (.5, 2.07, 3.64, 5.21)]
    c = '#54463E'; turn(mb, [(0, 0, .6), (.05, 0, .7), (.085, .05, 1), (.075, .10, 1), (.040, .125, .9), (.042, .13, 1), (.018, .145, 1), (.022, .165, 1), (0, .172, 1)], c, (-.06, .10, h), n=26); tube(mb, [(.015, .10, h+.05), (.065, .10, h+.08), (.09, .10, h+.12)], .015, .009, c, 9, PLASTER); tube(mb, [(-.13, .10, h+.10), (-.17, .10, h+.16), (-.09, .10, h+.19)], .006, col='#A8804E', n=6, reg=PLASTER); [turn(mb, [(0, 0, .6), (.022, 0, .8), (.036, .045, 1), (.032, .044, .7), (.02, .012, .5), (0, .012, .5)], c, (x, y, h), n=20) for x, y in ((-.24, -.02), (-.16, -.14), (.02, -.12), (-.30, .12))]
    turn(mb, [(0, 0, .6), (.13, .004, .9), (.15, .016, 1), (.13, .010, .8), (0, .008, .8)], '#6E4A34', (.24, -.10, h), n=28); [soft(mb, (.24+dx, -.10+dy, h+.010), (.05, .045, .03), '#D9A24A', 2, .1, 10, 7) for dx, dy in ((-.05, 0), (.03, .04), (.02, -.05))]; jar(mb, .22, .20, h, '#6E7E86', .17, .042, .5); [(tube(mb, [(.22, .20, h+.14), (.22+.03*math.cos(a), .20+.03*math.sin(a), h+.26), (.22+.07*math.cos(a), .20+.07*math.sin(a), h+.36)], .003, col='#6E8A4A', n=4, reg=PLASTER), [soft(mb, (.22+.07*math.cos(a)*q, .20+.07*math.sin(a)*q, h+.25+.12*q), (.020, .020, .022), '#8A5EA8', 2, .1, 7, 5) for q in (.6, .75, .9, 1.)]) for a in (1.2*i for i in range(6))]; return mb
def flower_box(mb, R, w=.9):
    """Cassetta sul davanzale con spighe viola e fiori gialli di palude."""
    box(mb, R, (0, -.16, .06), (w, .20, .15), '#8A6240', 0, bev=.014)
    for i in range(30): x, y = R.uniform(-w*.46, w*.46), -.16+R.uniform(-.07, .07); h = R.uniform(.16, .40); tube(mb, [(x, y, .12), (x+R.uniform(-.03, .03), y-.02, .12+h*.6), (x+R.uniform(-.06, .06), y-.04, .12+h)], .004, .003, '#5E7A3E', 4, PLASTER, 2); v = i % 2; [soft(mb, (x+R.uniform(-.012, .012), y-.035, .12+h*(.62+.09*k)), (.026, .024, .028), ('#7A5AA8', '#8E6EC0')[k % 2], 2, .1, 7, 5) for k in range(5)] if v and h > .24 else soft(mb, (x, y-.03, .11+h), (.055, .050, .035), '#E6B42E', 2, .15, 9, 6)
    [leaf(mb, R, Vector((R.uniform(-w*.48, w*.48), -.16+R.uniform(-.10, .06), .12+R.uniform(0, .16))), R.uniform(.08, .14)) for _ in range(34)]
def wave_band(mb, R, x0, x1, z, step=.26, col='#EFE6D2', gaps=(), y=-.050, s=1.):
    """Onda correvole dipinta a mano, a riccioli."""
    n = round((x1-x0)/step); d = (x1-x0)/n
    def ribbon(P, W):
        V = []
        for k, (a, b) in enumerate(P): c, e = P[max(0, k-1)], P[min(len(P)-1, k+1)]; t = Vector((e[0]-c[0], e[1]-c[1])).normalized(); V += [(a-t.y*W[k], y, b+t.x*W[k]), (a+t.y*W[k], y, b-t.x*W[k])]
        with tint(mb, col): mb.add(V, [f for k in range(len(P)-1) for f in ((2*k+1, 2*k+3, 2*k+2, 2*k),)], [uv(PLASTER, .2+.02*k, .4) for k in range(len(V))], [R.uniform(.92, 1.)]*len(V), smooth=False)
    for i in range(n):
        x = x0+i*d
        if any(a < x+d/2 < b for a, b in gaps): continue
        P = [(x+d*(-.10+1.0*k/9), z-.055+.120*(k/9)**2.0) for k in range(10)]; cx, cz = x+d*.92, z+.020     # dorso dell'onda che sale fino al ricciolo
        P += [(cx+(.046*(1-.62*k/12))*math.sin(.05+4.6*k/12), cz+(.046*(1-.62*k/12))*math.cos(.05+4.6*k/12)) for k in range(1, 13)]; ribbon(P, [lerp(.004, .012, min(1, k/6))*(1 if k < 14 else lerp(1, .45, (k-14)/7)) for k in range(len(P))])
        ribbon([(x+d*k/6, z-.082+.006*math.sin(k*2.1)) for k in range(7)], [.0065]*7)
def p_striped(R, w, d, cols):
    """Tappeto a righe tessuto a mano: trama in rilievo, righe un po' storte, bordo ondulato e frange."""
    mb = MB(); nu, nv = round(w/.018), round(d/.030); C_ = [hx(c) for c in cols]; W = [R.uniform(.7, 1.4) for _ in range(2*len(cols))]; T = sum(W); E_ = [sum(W[:i+1])/T for i in range(len(W))]
    f = lambda u, v: Vector((w*(u-.5)+.010*math.sin(v*7), d*(v-.5)*(1+.012*math.sin(u*11)), .009+.0025*(round(u*nu) % 2)+.010*max(0, n3((u*4, v*3, 2), 1.4)))); cc = lambda u, v: tuple(k*(.84 if round(u*nu) % 2 else 1.02) for k in C_[next((i for i, e in enumerate(E_) if u+.006*math.sin(v*9) <= e), 0) % len(cols)])
    sheet(mb, f, nu, nv, PLASTER, cc, lambda u, v: (tri_wave(u*w), tri_wave(v*d)), smooth=False)
    for s_ in (0, 1):
        for i in range(round(d/.026)): p = f(s_, (i+.5)/round(d/.026)); g = (2*s_-1); tube(mb, [p, p+Vector((g*.035, R.uniform(-.01, .01), -.002)), p+Vector((g*R.uniform(.06, .085), R.uniform(-.018, .018), -.005))], .0045, .003, '#E6DABA', 4, PLASTER, 2)
    mb.s = [CLOTH_]*len(mb.v); return mb
def p_reed_chair(R, col='#8A6240', cushion_=None):
    """Sedia di rami scortecciati con schienale ad arco e seduta di paglia intrecciata a quattro spicchi."""
    mb = MB(); w, d, h = .42, .40, .45
    for sx in (-1, 1): pole(mb, R, (sx*w*.52, -d/2, 0), (sx*w*.48, -d/2, h+.02), .021, col, .10); tube(mb, [(sx*w*.48, d/2, 0), (sx*w*.47, d/2, h), (sx*w*.46, d/2+.05, .78)], .021, .018, col, 9, W_PAINT[1])
    tube(mb, [(-w*.46, d/2+.05, .76), (-w*.40, d/2+.075, .95), (0, d/2+.095, 1.04), (w*.40, d/2+.075, .95), (w*.46, d/2+.05, .76)], .019, col=col, n=9, reg=W_PAINT[1]); [tube(mb, [(-w*.46, d/2+y, z), (0, d/2+y+.025, z+.015), (w*.46, d/2+y, z)], .013, col=tuple_hex(col, 1.12), n=7, reg=W_PAINT[1]) for y, z in ((.028, .62), (.050, .76))]; [rod(mb, (x, d/2+.055, .77), (x*.8, d/2+.088, 1.01), .009, tuple_hex(col, 1.12), n=6, reg=W_PAINT[1]) for x in (-.09, 0, .09)]
    for z in (.16, .27): [rod(mb, (sx*w*.5, -d/2, z), (sx*w*.48, d/2, z), .012, col, n=7, reg=W_PAINT[1]) for sx in (-1, 1)]; rod(mb, (-w*.5, -d/2, z+.03), (w*.5, -d/2, z+.03), .012, col, n=7, reg=W_PAINT[1])
    n = 9
    for k in range(n):                                                                              # quadrati concentrici di corda di paglia
        q = (k+.5)/n; a, b, z = w*.54*q, d*.54*q, h+.004*math.cos(q*3)+.010*q; P = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; c = R.choice(('#D9B878', '#C9A460', '#E0C48A')); [rod(mb, P[i], P[(i+1) % 4], .0145, c, n=6) for i in range(4)]
    if cushion_: soft(mb, (0, 0, h+.012), (w*.90, d*.88, .065), cushion_, 4, .03, 20, 8)
    return mb
def p_mat(R, w, d, a='#C9A050', b=None, kind=0):
    """Stuoia di canna intrecciata, tre disegni; bordo rilegato."""
    mb = MB(); A, B = hx(a), hx(b or a); nu, nv = round(w/.030), round(d/.030)
    def cc(u, v): i, j = round(u*nu), round(v*nv); q = .80 if ((i//2)+(j//2)) % 2 else 1.03; k = B if (kind == 1 and (abs((i % 14)-7)+abs((j % 14)-7)) in (3, 4, 7)) or (kind == 2 and (j % 9) < 3) else A; return tuple(x*q for x in k)
    f = lambda u, v: Vector((w*(u-.5), d*(v-.5), .008+.0022*(((round(u*nu)//2)+(round(v*nv)//2)) % 2)+.006*max(0, n3((u*3, v*3, 1), 1.5)))); sheet(mb, f, nu, nv, PLASTER, cc, lambda u, v: (tri_wave(u*w*2), tri_wave(v*d*2)), smooth=False)
    for p, q in (((-w/2, -d/2), (w/2, -d/2)), ((w/2, -d/2), (w/2, d/2)), ((w/2, d/2), (-w/2, d/2)), ((-w/2, d/2), (-w/2, -d/2))): tube(mb, [(*p, .010), (*q, .010)], .014, col=tuple_hex(b or a, .8), n=6, reg=PLASTER, k=6)
    return mb
def pickles(mb, R, x, y, z, col='#6E8A3E', h=.19, r=.058):
    turn(mb, [(0, 0, .6), (r, 0, .7), (r*1.05, h*.12, .9), (r*1.05, h*.72, 1), (r*.80, h*.84, 1)], col, (x, y, z), n=22); turn(mb, [(r*.80, h*.84, .9), (r*.80, h*.92, 1), (r*1.25, h*.86, .8), (r*1.05, h*.98, 1), (0, h*1.02, 1)], R.choice(('#E6DAC0', '#D9C08A')), (x, y, z), n=22, wob=.05); ring_rod(mb, (x, y, z+h*.89), r*.90, .005, '#8A5E30', 18); [soft(mb, (x+r*1.0*math.cos(a), y+r*1.0*math.sin(a), z+h*q), (.024, .024, .034), tuple_hex(col, 1.35), 2, .2, 7, 5) for a, q in ((R.uniform(0, 6.28), R.uniform(.1, .6)) for _ in range(9))]
def p_pickle_shelf(R, w=.95):
    mb = MB(); [box(mb, R, (s_*w/2, -.14, .27), (.05, .26, .54), '#7E5E42', 2, bev=.012) for s_ in (-1, 1)]; box(mb, R, (0, -.14, .50), (w+.10, .28, .04), '#8E6A48', 0, bev=.010); box(mb, R, (0, -.14, .10), (w, .26, .035), '#8E6A48', 0, bev=.010); [pickles(mb, R, -w*.38+w*.25*i, -.14, .52, c) for i, c in enumerate(('#6E8A3E', '#8A9A3E', '#A87A2E', '#5E7E46'))]; [reed_basket(mb, R, 'hand', x, -.14, .12, .95) for x in (-.25, .20)]; return mb
def p_loft(R, w=2.2, d=.85, zt=2.12):
    """Soppalchetto carico di ceste, con la scala a pioli legata."""
    mb = MB(); [pole(mb, R, (-w/2, -y, zt-.06), (w/2, -y, zt-.06), .050) for y in (.10, d-.08)]; k = round(w/.17); [box(mb, R, (-w/2+w*(i+.5)/k, -d/2, zt), (w/k-.007, d+R.uniform(-.05, .07), .035), R.choice(('#9A8A70', '#8A7A62', '#A89878')), 1, bev=.008) for i in range(k)]; [curve_seg(mb, R, (s_*(w/2-.10), -.03, zt-.62), (s_*(w/2-.10), -.12, zt-.24), (s_*(w/2-.10), -d*.72, zt-.10), (.07, .07), DRIFT) for s_ in (-1, 1)]
    [reed_basket(mb, R, k_, x, -.36, zt+.02, s_) for k_, x, s_ in (('lid', -.72, 1.5), ('hand', -.24, 1.4), ('hive', .18, 1.4))]
    for i in range(6): y = -.20-.09*(i % 3); rod(mb, (.42, y, zt+.06+.075*(i//3)), (1.02, y+.02, zt+.06+.075*(i//3)), .036, R.choice(('#C4A05E', '#A8894A', '#B8945A')), n=10, reg=WICK)
    with put(mb, -.05, -d-.01, zt+.02): towel(mb, .42, .40, '#C9B86A', over=.30)
    return mb
# ---------- stanze
def _marsh_walls(R, col, low=None, bare=(), zl=.95, foot=None):
    def f(m, w, g): mud(m, R, w, f.h, col, [q[1:] for q in bare if q[0] == g], low=low, zl=zl); foot and foot(m, w, g)
    f.h = 2.4; return f
def marsh_net_shop(R):
    rm = Room('marsh_net_shop'); X, Y, h = 2.7, 2.1, 2.42; b = rm.g['Base']; marsh_deck(rm, R, X, Y, DECK, ('#6E8480', '#7E8C98')); wall = _marsh_walls(R, '#D6C08C', bare=(('WallBack', 1.55, 2.02, .8, .5), ('WallLeft', 3.35, 1.98, .72, .55), ('WallLeft', .62, 1.95, .55, .5), ('WallRight', 3.45, 1.9, .7, .55), ('WallFront', 2.75, 1.95, .7, .5)), foot=lambda m, w, g: reed_foot(m, R, .1, w-.1, .66, ((X+1.35-.72, X+1.35+.72),) if g == 'WallFront' else ())); wall.h = h
    F = shell_in(rm, R, X, Y, h, wall, (('WallLeft', 2.1, 1.12), ('WallRight', 2.1, 1.05), ('WallFront', 1.55, 1.02)), -1.35, n=(3, 2)); reed_ceiling(rm, R, X, Y, h)
    on_wall(rm, F, 'WallLeft', p_spool_bench(R, 2.35), 2.42, out=.10); rm.put(p_hung_net(R), .50, .20, 24); [rm.box((.50+.38*k-.22, .20+.17*k+.05, 0), (.50+.38*k+.22, .20+.17*k+.55, 1.2)) for k in (-1, 0, 1)]
    rm.put(p_rope_wheel(R), -X+.52, -Y+.62, 8); rm.put(p_rope_post(R), -.55, -1.28)
    m = MB(); [tube(m, sag((-X+.36+.0, -Y+.62+y, .69), (-.55, -1.28+.02*i, .36), .05), .012, col=ROPE, n=7, reg=PLASTER, k=1) for i, y in enumerate((-.14, 0, .14))]; rm.put(m, 0, 0, 0, 0, 'Base', False)
    on_wall(rm, F, 'WallBack', p_shelf(R, 1.25, 2, .30, .42, '#7E5E40', fill_nets), .98, 1.36, .05, False); m = MB(); box(m, R, (0, -.045, 0), (1.10, .05, .09), '#7E5E40', 0, bev=.012); [(rod(m, (x, -.06, 0), (x, -.15, .02), .012, '#8A6844', reg=W_PAINT[1]), hank(m, R, x, .02, L, c)) for x, L, c in ((-.42, .46, ROPE), (-.20, .40, '#A8804E'), (.03, .50, '#8E7A5A'), (.26, .42, ROPE), (.45, .36, '#6E5A44'))]; on_wall(rm, F, 'WallBack', m, 2.55, 1.98, .04, False)
    m = MB(); box(m, R, (0, -.045, 0), (.95, .05, .09), '#7E5E40', 0, bev=.012); [(rod(m, (x, -.06, 0), (x, -.15, .02), .012, '#8A6844', reg=W_PAINT[1]), hank(m, R, x, .02, L, c)) for x, L, c in ((-.34, .40, '#A8804E'), (-.10, .52, ROPE), (.14, .44, '#8E7A5A'), (.35, .38, ROPE))]; on_wall(rm, F, 'WallBack', m, 4.05, 1.98, .04, False)
    m = MB(); rod(m, (0, -.05, 0), (0, -.13, .02), .012, '#8A6844', reg=W_PAINT[1]); P = [Vector((.16*math.sin(6.2832*i/13), -.13, -.30+.28*math.cos(6.2832*i/13))) for i in range(13)]; tube(m, P+P[:1], .008, col=ROPE, n=5, reg=PLASTER); [soft(m, (p.x, p.y, p.z-.045), (.090, .085, .085), ('#B8452E', '#8FB0B8', '#D9B24A')[i % 3], 2, .03, 14, 9) for i, p in enumerate(P)]; on_wall(rm, F, 'WallBack', m, 4.95, 1.92, .04, False)
    m = MB(); [reed_basket(m, R, k, x, y, 0, q) for k, x, y, q in (('hand', 0, 0, 1.7), ('bowl', .40, .02, 1.5))]; [yarnball(m, R, x, y, .10, .075, c) for x, y, c in ((-.06, 0, '#B8392A'), (.07, .04, '#D9A62E'), (.38, .02, '#6E5238'))]; rm.put(m, -.62, 1.72, 0); on_wall(rm, F, 'WallBack', p_chop_block(R) if False else p_trunk(R, .80, .42, .44, '#6E8480', IRONC, ROPE), 4.55, out=.05) if False else None
    m = MB(); [(rod(m, (x, -.05, 0), (x, -.13, .02), .010, '#8A6844', reg=W_PAINT[1]), soft(m, (x, -.12, -.16), (.034, .020, .22), c, 2.4, .05, 10, 8)) for x, c in ((-.18, '#A8804E'), (-.08, '#8E6A40'), (.02, '#B98A52'), (.12, '#7E5A34'), (.22, '#A8804E'))]; on_wall(rm, F, 'WallBack', m, 3.30, 1.52, .04, False)
    rm.put(p_brazier(R), .35, 1.42, 20); rm.put(p_dye_barrel(R), 1.12, 1.55, 15); rm.put(p_fleece_stool(R), 1.62, .72, -18); on_wall(rm, F, 'WallRight', p_traps(R), .62, out=.36); on_wall(rm, F, 'WallRight', p_shelf(R, .85, 1, .24, .34, '#7E5E40', fill_nets), 3.35, 1.42, .05, False); rm.put(p_net_heap(R), 1.35, -.72, 30, .004, 'Base', False)
    m = MB(); yarnball(m, R, 0, 0, 0, .13, '#5E4630'); yarnball(m, R, .28, .04, 0, .12, '#B8945E'); rm.put(m, -1.62, -.72, 0, 0, 'Base', False); rm.put(p_barrel(R, .22, .46), -X+.34, -.62+.05); rm.put(p_crate(R, .52, .34, None), 2.28, -1.62, 8); m = MB(); fold_net(m, R, 0, 0, 0, .40, .28, .16, '#8E9698'); rm.put(m, 2.28, -1.62, 8, .345, 'Base', False); on_wall(rm, F, 'WallFront', p_cloaks(R, .8), 2.72, 1.60, .05, False)
    on_wall(rm, F, 'WallRight', p_wall_lantern(R), .98, 1.62, .05, False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.30, 1.86, .05, False); m = p_hanging_lantern(R, .42); m.hung = True; rm.put(m, -.95, -.35, 0, h-.05, 'Ceiling', False)
    rm.light('omni', (.35, 1.42, .62), '#FF8A3A', 1.5, 3.4, True); rm.light('omni', (-.95, -.35, 1.85), '#FFB45E', 1.7, 4.8); rm.light('omni', (2.35, 1.0, 1.60), '#FFB45E', 1.0, 3.6); rm.light('omni', (.6, 1.75, 1.8), '#FFB45E', .9, 3.4); rm.light('omni', (-2.35, 1.15, 1.25), '#FFB45E', .8, 3.0)
    rm.exits += [dict(to='outside', at=[-1.35, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-1.35, .05, Y-.62], cam='corner', sky=2.4); return rm
def marsh_net_home(R):
    rm = Room('marsh_net_home'); X, Y, h, zr = 2.85, 2.2, 2.22, 4.35; b = rm.g['Base']; marsh_deck(rm, R, X, Y, DECK, ('#7E9688', '#B87A44', '#6E8480')); wall = _marsh_walls(R, '#E2D3AC', '#6FA090', bare=(('WallBack', 5.1, 1.75, .6, .5), ('WallLeft', .55, 1.70, .55, .5), ('WallFront', 1.95, 1.75, .5, .45)), zl=1.32); wall.h = h
    F = shell_in(rm, R, X, Y, h, wall, (('WallLeft', 2.45, 1.10), ('WallRight', 2.2, 1.10), ('WallFront', .95, 1.02), ('WallFront', 4.75, 1.02)), -.05, '#A8794C', '#4F9486', n=(3, 2), curtains=None); thatch_in(rm, R, X, Y, h, zr, gable='#E2D3AC')
    rm.put(p_clay_stove(R, pipe=3.0), -X+.10, Y-.78, 90); rm.put(p_boat_bed(R), -.82, Y-1.12, 0); on_wall(rm, F, 'WallBack', p_net_drape(R, 1.5, .55), X-.82, 1.78, .04, False); [on_wall(rm, F, 'WallBack', p_framed_boat(R, .40, .30, *c), t, 1.62, .04, False) for t, c in ((.98, ()), (3.10, ('#D9C08A', '#5E8A8E', '#D9A64A')))]
    on_wall(rm, F, 'WallBack', p_toy_boats(R, 1.35), 4.22, 1.58, .05, False); rm.put(p_hammock(R, 1.95, '#4F8C86', PLASTER), 1.52, 1.62, 0, 0, 'Base', True, .98)
    rm.put(p_rudder_table(R), 1.36, -.34, 10); [rm.put(p_reed_chair(R, c, q), x, y, a) for c, q, x, y, a in (('#8A6240', '#3F8A86', .92, -1.12, 170), ('#9A7048', '#C9973E', 1.78, -1.04, 192), ('#7E5A3A', '#B8432F', 1.36, .30, 8))]
    m = p_pegs(R, 1.0, ((-.26, .36, .92, '#C99A28'), (.16, .36, .95, '#4A9A92'))); on_wall(rm, F, 'WallRight', m, 3.35, 1.70, .05, False); m = MB(); [boots(m, R, x, 0, 0, c, a) for x, c, a in ((-.24, '#5E4432', 0), (.16, '#6E4E36', 8))]; on_wall(rm, F, 'WallRight', m, 3.35, 0, .26, False); on_wall(rm, F, 'WallRight', p_washstand(R), 1.0, out=.06); on_wall(rm, F, 'WallRight', p_shell_mirror(R), 1.0, 1.55, .05, False)
    rm.put(p_striped(R, 1.75, 1.05, ('#E6DABA', '#A8392A', '#E6DABA', '#2E5E72', '#5E94A8', '#E6DABA', '#B8432F', '#E6DABA', '#2E5E72')), -1.18, -.95, 8, .005, solid=False); m = p_barrel(R, .20, .42, None); [pole(m, R, (.02*i-.06, .03*(i % 2), .20), (.05*i-.12, .06*(i % 3)-.05, .74), .030, '#8A6440') for i in range(6)]; rm.put(m, -X+.36, .10); rm.put(p_logs(R, .55, 2), -1.62+.10, Y-.05, 0) if False else None; on_wall(rm, F, 'WallLeft', p_store_rack(R, .85, 1.35, 3, 1), .62, out=.05); on_wall(rm, F, 'WallFront', p_trunk(R, .85, .48, .50, '#4F7E78', IRONC, BRASS), 4.75, out=.32)
    for g, t, z, k in (('WallBack', 5.30, 1.95, 'onion'), ('WallRight', 2.88, 1.98, 'herb'), ('WallLeft', 3.0, 1.98, 'herb')): on_wall(rm, F, g, p_hanging_food(R, .5, (k, 'garlic', k)), t, z, .05, False)
    on_wall(rm, F, 'WallFront', p_shelf(R, .95, 2, .24, .34, '#7E5E40', fill_pots(('#6E93A8', '#B8693E', '#D9CDB4'))), 1.98, 1.22, .05, False); [on_wall(rm, F, g, p_wall_lantern(R), t, 1.68, .05, False) for g, t in (('WallBack', 3.32+.12), ('WallRight', .42), ('WallLeft', 1.62))]
    m = p_hanging_lantern(R, .80); m.hung = True; rm.put(m, .60, -.10, 0, zr-.25, 'Ceiling', False)
    rm.light('omni', (-X+.85, Y-.80, .55), '#FF8A3A', 2.0, 4.0, True); rm.light('omni', (.60, -.10, 3.0), '#FFB45E', 2.0, 5.6); rm.light('omni', (1.40, -.10, 1.05), '#FFB45E', .8, 3.0); rm.light('omni', (.60, 1.85, 1.62), '#FFB45E', .9, 3.4); rm.light('omni', (2.5, 1.7, 1.62), '#FFB45E', .8, 3.2); rm.light('omni', (-2.5, -.55, 1.62), '#FFB45E', .9, 3.4)
    rm.exits += [dict(to='outside', at=[-.05, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[-.05, .05, Y-.62], cam='corner', sky=2.4); return rm
def marsh_reed_shop(R):
    rm = Room('marsh_reed_shop'); X, Y, h = 2.7, 2.1, 2.42; b = rm.g['Base']; marsh_deck(rm, R, X, Y, ('#A09888', '#ABA292', '#958C7C', '#B4AC9C'), ('#8A6A4C',), side='#7A6A58')
    def wall(m, w, g):
        wall_planks_in(m, R, w, h, ('#C08E3A', '#B8863A', '#C99A46', '#A87A34', '#BE9450', '#C4923C'), pw=.24); reed_foot(m, R, .1, w-.1, .34, ((X+1.35-.72, X+1.35+.72),) if g == 'WallFront' else ())
        for _ in range(int(w*5)): x, z = R.uniform(.2, w-.2), R.uniform(.5, h-.3); box(m, R, (x, -.022, z), (R.uniform(.02, .06), .004, R.uniform(.08, .30)), '#94826A', 2, bev=.001)                              # vernice scrostata
    F = shell_in(rm, R, X, Y, h, wall, (('WallLeft', 2.1, 1.12), ('WallRight', 2.1, 1.05), ('WallFront', 1.55, 1.02)), -1.35, n=(3, 2)); reed_ceiling(rm, R, X, Y, h, cols=('#8E7456', '#9A8060', '#84694C'))
    for x, y, q, k, c, hd, p in ((-X+.32, -.98, 1.75, 44, ('#7E8A46', '#93984E', '#6E7A3C'), .45, False), (-X+.30, -.42, 1.15, 26, ('#A8984E', '#8A8A46'), .0, True), (-X+.30, 1.02, 1.20, 26, ('#93984E', '#A8A05A'), .0, True), (-X+.36, 1.58, 1.85, 40, ('#C4A05E', '#B08A4A', '#9A8A4A'), .1, False), (-X+.34, -1.60, 1.60, 34, ('#C9A961', '#B8984E'), .2, False)): rm.put(p_reed_sheaf(R, q, .16 if not p else .12, k, c, hd, p), x, y, R.uniform(0, 360))
    on_wall(rm, F, 'WallBack', p_basket_rack(R, 1.95), 1.92, out=.05); rm.put(p_giant_basket(R), -.42, .06, solid=.62); rm.put(p_zigzag_mat(R), 1.78, Y-.10, 0); rm.put(p_soak_trough(R), X-.42, .32, 90); rm.put(p_split_bench(R), .78, -1.0, 24)
    m = p_stool(R, .17, .36, '#7E6248'); rm.put(m, 1.50, .30, 20); m = p_reed_boat_model(R); rm.put(m, 1.72, .85, 28, 1.42, 'WallBack', False); clippings(b, R, -2.2, 2.2, -1.7, 1.5, 420); clippings(b, R, .4, 1.6, -1.4, -.4, 160)
    on_wall(rm, F, 'WallFront', p_shelf(R, .95, 2, .30, .36, '#7E6248', lambda mb, R, w, k: [reed_basket(mb, R, t, x, -.16, 0, .85) for t, x in (('lid', -.32), ('bowl', 0), ('hive', .32))]), 2.62, 1.30, .05, False); m = MB(); [reed_basket(m, R, k, x, y, 0, s) for k, x, y, s in (('hand', 0, 0, 1.7), ('lid', .42, .05, 1.5), ('bowl', .18, -.34, 1.4))]; rm.put(m, 1.98, -1.70, 0, solid=.8)
    on_wall(rm, F, 'WallRight', p_tool_rail(R, ('knife', 'hammer', 'saw') if False else ('hammer', 'saw', 'hammer'), .8), 3.45, 1.70, .05, False) if False else None; on_wall(rm, F, 'WallRight', p_straw(R, 'disc'), .78, 1.62, .05, False); m = MB(); bunch(m, R, 0, 0, 0, '#A8894A', .46, .14); on_wall(rm, F, 'WallBack', m, 3.68, 1.95, .10, False); on_wall(rm, F, 'WallRight', p_cloaks(R, .75), 3.40, 1.62, .05, False)
    for x, y, d in ((-1.75, .35, .42), (.95, 1.12, .34), (.60, -1.10, .46)): rm.put(p_ball_lantern(R, .17, d), x, y, 0, h-.06, 'Ceiling', False)
    rm.light('omni', (-1.75, .35, 1.75), '#FFB45E', 1.8, 4.6); rm.light('omni', (.95, 1.12, 1.82), '#FFB45E', 1.7, 4.4); rm.light('omni', (.60, -1.10, 1.72), '#FFB45E', 1.5, 4.4)
    rm.exits += [dict(to='outside', at=[-1.35, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-1.35, .05, Y-.62], cam='corner', sky=2.6); return rm
def marsh_reed_home(R):
    rm = Room('marsh_reed_home'); X, Y, h, zr = 2.85, 2.2, 2.22, 4.35; b = rm.g['Base']; marsh_deck(rm, R, X, Y, ('#8E8A82', '#9A968C', '#847E74', '#A29C90'), ('#A8784C',), side='#7A6A58'); G = {'WallLeft': ((1.95, 2.95),), 'WallRight': ((1.6, 2.8),), 'WallFront': ((.40, 1.5), (2.2, 3.6), (4.2, 5.3)), 'WallBack': ()}
    def wall(m, w, g): mud(m, R, w, h, '#B4543C', [q[1:] for q in (('WallBack', 1.15, 1.92, .62, .48), ('WallBack', 5.25, 1.82, .5, .6), ('WallLeft', 1.35, 1.86, .6, .5), ('WallLeft', 3.75, .52, .6, .5), ('WallRight', 3.7, 1.8, .6, .5), ('WallFront', 3.9, 1.7, .5, .5)) if q[0] == g]); wave_band(m, R, .15, w-.15, 1.06, gaps=G[g])
    F = shell_in(rm, R, X, Y, h, wall, (('WallLeft', 2.45, 1.10), ('WallRight', 2.2, 1.10), ('WallFront', .95, 1.02), ('WallFront', 4.75, 1.02)), -.05, '#A8794C', '#4F9486', n=(3, 2)); thatch_in(rm, R, X, Y, h, zr, gcol='#B4543C', straw='#B8A684')
    m = MB(); flower_box(m, R, .82); on_wall(rm, F, 'WallLeft', m, 2.45, 1.06, .12, False); rm.put(p_nest_bed(R), -X+.98, -1.02, 0, solid=.78); rm.put(p_hanging_chair(R, 3.05), -1.78, 1.14, 38, solid=.6); rm.put(p_reed_screen(R), -.62, Y-.42, 6); rm.put(p_cradle(R, '#E6DABC', '#B8864A'), -.25, .82, -12)
    on_wall(rm, F, 'WallBack', p_hood_slab(R), 4.12, out=.05); on_wall(rm, F, 'WallBack', p_loft(R, 2.35, .80, 2.22), 4.20, 0, .02, False) if False else on_wall(rm, F, 'WallRight', p_loft(R, 2.0, .80, 2.18), 1.20, 0, .02, False); m = p_ladder(R, 2.35, .42, .55, '#8A7050'); rm.put(m, X-.86, .62, -90); on_wall(rm, F, 'WallRight', p_pickle_shelf(R), 3.28, out=.05)
    on_wall(rm, F, 'WallBack', p_shelf(R, .80, 1, .22, .34, '#7E5E42', fill_pots(('#6E4A34', '#8A9A52', '#D9CDB4'))), 2.92, 1.42, .05, False); m = MB(); [reed_basket(m, R, k, x, y, 0, s) for k, x, y, s in (('hand', 0, 0, 1.9), ('lid', .40, .16, 1.3))]; rm.put(m, 2.05, .62, 0, solid=.7)
    for w, d, x, y, a, q in ((2.3, 1.5, -.42, -.55, 3, ('#C9A050', None, 0)), (1.6, 1.25, 1.35, -.62, -6, ('#D9B878', '#A8442E', 1)), (1.5, .75, .42, .72, 2, ('#C4984A', '#8A7A3A', 2))): rm.put(p_mat(R, w, d, *q), x, y, a, .004+.006*(q[2]), 'Base', False)
    rm.put(p_tea_table(R), .52, -.72, solid=.7); [rm.put(p_floor_cushion(R, .56, c, d), .52+.86*math.cos(a), -.72+.86*math.sin(a), math.degrees(a)+12, .012, 'Base', False) for a, c, d in ((.25, '#8A9A3E', '#D9D0A0'), (1.75, '#A8442E', '#E6D2A8'), (3.0, '#B8593A', '#E6C88A'), (4.15, '#7E8F4A', '#D9D0A0'), (5.3, '#D9C9A0', '#A8442E'))]
    on_wall(rm, F, 'WallFront', p_store_rack(R, .95, 1.35, 3, 2), 1.90, out=.05); on_wall(rm, F, 'WallFront', p_trunk(R, .80, .46, .48, '#8A9A52', '#7E5A30', '#D9B26A'), .52, out=.32); on_wall(rm, F, 'WallFront', p_cloaks(R, .8), 3.72+.10, 1.62, .05, False) if False else None; on_wall(rm, F, 'WallBack', p_hanging_food(R, .7, ('herb', 'garlic', 'herb')), 2.30, 1.98, .05, False); on_wall(rm, F, 'WallRight', p_hanging_food(R, .6, ('herb', 'onion', 'herb')), 3.45, 1.95, .05, False)
    for x, y, d in ((.52, -.55, 1.15), (-1.75, -.35, 1.0)): rm.put(p_ball_lantern(R, .19, d), x, y, 0, lerp(h, zr, 1-abs(y)/Y)-.12, 'Ceiling', False)
    [on_wall(rm, F, g, p_wall_lantern(R), t, 1.70, .05, False) for g, t in (('WallBack', 5.32), ('WallLeft', 3.45))]
    rm.light('omni', (1.27, Y-.85, .70), '#FF8A3A', 2.2, 4.2, True); rm.light('omni', (.52, -.55, 2.25), '#FFB45E', 1.8, 5.2); rm.light('omni', (-1.75, -.35, 2.45), '#FFB45E', 1.6, 5.0); rm.light('omni', (2.45, 1.75, 1.62), '#FFB45E', .8, 3.2); rm.light('omni', (-2.5, 1.25, 1.62), '#FFB45E', .8, 3.2)
    rm.exits += [dict(to='outside', at=[-.05, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[-.05, .05, Y-.62], cam='corner', sky=2.4); return rm
ROOMS.update(marsh_net_shop=marsh_net_shop, marsh_net_home=marsh_net_home, marsh_reed_shop=marsh_reed_shop, marsh_reed_home=marsh_reed_home)
THEME_OF.update(marsh_net_shop='store', marsh_net_home='bed', marsh_reed_shop='wood', marsh_reed_home='bed')
