# ---------- villaggio su palafitte di Stillmere (concept 05-stillmere-palafitte): case di taglie diverse, torre, pontili, barche di canne
# Quota 0 = pelo dell'acqua; i pali scendono a -2 m. Piani a 0,6 / 1,2 / 3 m, come i moduli marsh_ gia' esistenti.
AQUA, GREY_, MA_STRAW, MA_LIME = '#4F9486', '#7E6A54', '#A6B2D6', '#D6C59C'
def slab(mb, R, x0, x1, y0, y1, F, m=.28):
    """Piano di assi con travi sotto e bordo; quota F al calpestio."""
    planks_y(mb, R, x0, x1, y0, y1, F)
    with tint(mb, BOAT2):
        for y in (y0+m, y1-m, *([(y0+y1)/2] if y1-y0 > 2.6 else [])): log(mb, R, (x0-.22, y, F-.28), (x1+.22, y, F-.28), .12, .11, wob=.13)
        for x in (x0+m, x1-m): log(mb, R, (x, y0-.10, F-.15), (x, y1+.10, F-.15), .085, .08, wob=.10)
def legs(mb, R, xs, ys, F, r=.13, brace=True, ropes=True):
    """Pali storti fin sotto l'acqua, con croci di controvento e legature."""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys): pile(mb, R, x, y, -2., F-.12, r, .10, F-.34 if ropes and (i+j) % 2 == 0 else None); wrap(mb, x, y, .55+R.uniform(-.1, .2), r*1.18, 2) if (i*3+j) % 4 == 1 else None
    if not brace or F < 2: return
    with tint(mb, BOAT2):
        for y in (ys[0], ys[-1]):
            for a, b in zip(xs, xs[1:]): q = R.choice((0, 1)); log(mb, R, (a, y-.14, .35 if q else F-.55), (b, y-.14, F-.55 if q else .35), .06, wob=.14)
        for x in (xs[0], xs[-1]):
            for a, b in zip(ys, ys[1:]): q = R.choice((0, 1)); log(mb, R, (x+.12, a, .35 if q else F-.55), (x+.12, b, F-.55 if q else .35), .06, wob=.14)
def leg_boxes(xs, ys, F): return [((x-.15, y-.15, -2.), (x+.15, y+.15, F-.1)) for x in xs for y in ys]
def web(mb, R, f, nu, nv, col='#B99C6C', r=.010, floats=3):
    """Rete: maglie annodate su una superficie f(u, v), v = 0 in alto; sugheri rossi e azzurri sul filo basso."""
    nu, nv = L3(nu, nu//2+1, max(2, nu//4)), L3(nv, nv//2+1, max(2, nv//4)); k = L3(1, 1.7, 3); P_ = [[f(i/nu, j/nv) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu+1):
        if nv > 1: cord(mb, P_[i], r*k, col)
    for j in range(nv+1): cord(mb, [P_[i][j] for i in range(nu+1)], r*k*(1.7 if j in (0, nv) else 1), col)
    if C.lod < 2:
        for q in range(floats):
            p = f((q+.5)/floats, 1)
            with put(mb, p.x, p.y, p.z-.10), tint(mb, ('#C4543A', '#8FB0B8', '#D8C48E')[q % 3]): lathe(mb, [(0, 0, .7), (.07, .04, 1), (.085, .11, 1), (.06, .19, 1), (0, .22, .9)], PLASTER, n=L3(12, 8, 5))
def fishes(mb, R, a, b, k, L=.42):
    """Pesci in fila appesi per la coda a una pertica da a a b: corpo affusolato, pancia chiara, pinne."""
    a, b = Vector(a), Vector(b); n = L3(8, 6, 4)
    for i in range(max(2, round(k*L3(1, .7, .4)))):
        p = a.lerp(b, (i+.5)/max(2, round(k*L3(1, .7, .4)))); l = L*R.uniform(.8, 1.15); c = R.choice(('#7F98A6', '#93A9AE', '#6F8794', '#A8AFA0'))
        with put(mb, p.x, p.y, p.z-.13, R.gauss(90, 14), R.gauss(0, 4)), tint(mb, c):
            prof = ((0, .012), (.10, .020), (.22, .055), (.45, .090), (.68, .100), (.84, .080), (.95, .045), (1., .008)); vs, cs = [], []
            for t, w in prof:
                for q in range(n): h = 2*math.pi*q/n; vs.append((math.cos(h)*w*l/.42, math.sin(h)*w*.45*l/.42, -t*l)); cs.append(1.25 if math.cos(h) > .4 else .62 if math.cos(h) < -.4 else .95)
            mb.add(vs, [(j*n+q, j*n+(q+1) % n, (j+1)*n+(q+1) % n, (j+1)*n+q)[::-1] for j in range(len(prof)-1) for q in range(n)], [uv(PLASTER, .3+.05*(q % 4), .3+.05*j) for j in range(len(prof)) for q in range(n)], cs)
            for T_ in (((0, 0, -.05), (.11, 0, .09), (.02, 0, .045), (-.11, 0, .09)), ((-.06, 0, -.36*l), (-.14, 0, -.42*l), (-.07, 0, -.60*l))): mb.add([Vector(q)*1. for q in T_], [tuple(range(len(T_))), tuple(range(len(T_)))[::-1]], [uv(PLASTER, .5, .5)]*len(T_), [.7]*len(T_), smooth=False)
def trap(mb, R, x, y, z, r=.34, h=.62, tilt=0, rz=0):
    """Nassa di vimini a cupola: costole, cerchi e imboccatura."""
    m, k = L3(14, 8, 5), L3(6, 4, 2); pr = lambda t: r*(1-t**2.6)**.5 if t < 1 else 0
    with put(mb, x, y, z, rz, tilt):
        for i in range(m): a = 2*math.pi*i/m; cord(mb, [Vector((math.cos(a)*max(.05, pr(t)), math.sin(a)*max(.05, pr(t)), t*h)) for t in (0, .25, .5, .75, .92, 1.)[::L3(1, 1, 2)]], .013*L3(1, 1.6, 2.6), '#8A6238')
        for j in range(k): t = j/k*.94; cord(mb, [Vector((math.cos(a)*(pr(t)+.012), math.sin(a)*(pr(t)+.012), t*h+.02)) for a in (2*math.pi*i/L3(16, 9, 5) for i in range(L3(16, 9, 5)+1))], (.018 if j else .03)*L3(1, 1.4, 2), '#A67C48')
        cord(mb, [Vector((math.cos(a)*.08, math.sin(a)*.08, h+.02)) for a in (2*math.pi*i/8 for i in range(9))], .022, '#6E4C2C')
def ridge_roll(mb, R, x0, x1, zz, n):
    """Rotolo di canne sul colmo, gonfio e irregolare."""
    m = L3(9, 6, 4); P_ = [Vector((lerp(x0, x1, i/n), 0, zz(i/n))) for i in range(n+1)]; rr = [.21+.035*math.sin(i*2.7)+.02*(i % 2) for i in range(n+1)]
    vs = [p+Vector((0, math.cos(2*math.pi*q/m)*r_*1.15, math.sin(2*math.pi*q/m)*r_*.85)) for p, r_ in zip(P_, rr) for q in range(m)]; F = [(i*m+q, i*m+(q+1) % m, (i+1)*m+(q+1) % m, (i+1)*m+q) for i in range(n) for q in range(m)]
    with tint(mb, '#C6A274', False): mb.add(vs, F+[tuple(range(m))[::-1], tuple(range(n*m, n*m+m))], [uv(THATCH, tri_wave(q/m*2), .1+.8*tri_wave(i*.23)) for i in range(n+1) for q in range(m)], [(1.05 if math.sin(2*math.pi*q/m) > 0 else .62) for i in range(n+1) for q in range(m)])
    return P_, rr
def thatch_gable(mb, R, x0, x1, yh, zE, zR, sag=.16):
    """Tetto di canne a due falde: gronda spessa e irta, colmo fasciato da un rotolo legato e corna di legno alle punte (colmo lungo X)."""
    with tint(mb, MA_STRAW, False): gable_roof(mb, R, x0, x1, yh, zE, zR, 'thatch', sag=sag, flare=.10, ridge=False, T=.24)
    zz = lambda u: zR+sag*(2*u-1)**2+.10; n = L3(14, 8, 4); P_, rr = ridge_roll(mb, R, x0-.05, x1+.05, zz, n)
    if C.lod < 2:
        for i in range(1, n, 2): p = P_[i]; cord(mb, [p+Vector((0, math.cos(a)*rr[i]*1.24, math.sin(a)*rr[i]*.96)) for a in (2*math.pi*q/10 for q in range(11))], .026, '#8A6A42')
        for u in (.10, .36, .64, .90):                                                              # pertiche che tengono la paglia
            for sg in (-1, 1): a = gable_f(x0, x1, sg*yh, zE, zR, sag, .10); q0, q1 = a(u, .93), a(u, .62); log(mb, R, q0+Vector((0, sg*.05, .24)), q1+Vector((0, sg*.10, .22)), .032, wob=.14, seg=2)
    for x, d in ((x0, -1), (x1, 1)):
        for sg in (-1, 1): log(mb, R, (x+d*.03, sg*.34, zR+sag-.30), (x+d*.10, -sg*.30, zR+sag+.52), .075, .055, wob=.14)
def shell(mb, R, X, Y, z, H, wins=(), doors=(), col=MA_LIME, wood=GREY_, trim=AQUA, bays=(3, 2)):
    """Quattro muri di fango e canne chiari con telaio di legno grigio. wins e doors: (lato, x lungo il muro, ...); lati 0 fronte, 1 destra, 2 retro, 3 sinistra."""
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with thick(1.12): timber_wall(mb, R, w, H, z, col, bays[q % 2], brace=(0,) if q % 2 else (), wood=wood)
            if C.lod < 2:                                                                          # fascia bassa di canne a vista dove il fango e' caduto
                with tint(mb, '#A07E50'):
                    x_ = w*.04; e = w*R.uniform(.22, .40)
                    if not any(d[0] == q and d[1]-.6 < e for d in doors): [log(mb, R, (x_+.055*i, -.035, z+.10), (x_+.055*i, -.035, z+.10+(.50+.16*math.sin(i*.9))), .030, wob=.05, seg=1, ends=(0, 1)) for i in range(int((e-x_)/.055))]
                with tint(mb, wood): [log(mb, R, (-.05, -.10, z+h_), (w+.05, -.10, z+h_), .045, wob=.12) for h_ in (H*.98,)]
            for d in doors:
                if d[0] == q:
                    with put(mb, d[1], -.04, z): door(mb, R, .92, 1.88, arch=False, col=d[2] if len(d) > 2 else trim, stones=False, step=False)
            for v in wins:
                if v[0] == q:
                    with put(mb, v[1], -.07, z+v[2] if len(v) > 2 else z+.88): win(mb, R, .66, .74, frame=trim if R.random() < .4 else wood, shutters=trim if (len(v) < 4 or v[3]) else None, box=q == 0 and R.random() < .5, lit=True)
def cabin(mb, R, X, Y, z, H, rise, front='gable', over=.62, **k):
    """Casa con tetto di canne. front = 'gable' (timpano di assi verso -Y) o 'eave' (gronda verso -Y). Restituisce la quota del colmo."""
    shell(mb, R, X, Y, z, H, **k); g = front == 'gable'; hw, hl = (X, Y) if g else (Y, X); top = z+H; zR = top+rise; zE = zR-rise*(hw+over)/hw+.10
    with put(mb, 0, 0, 0, 90 if g else 0): thatch_gable(mb, R, -hl-.62, hl+.62, hw+over, zE, zR+.12)
    for sg in (-1, 1):
        with put(mb, 0 if g else sg*hl, sg*hl if g else 0, 0, (0 if sg < 0 else 180) if g else 90*sg):
            wall_boards(mb, R, -hw, hw, -.05, top-.06, lambda x: top+rise*(1-abs(x)/hw)-.10, ('#A08C70', '#8E7B62', '#B09C80', '#7F735E'), gaps=[(-.30, .30, top+rise*.24, top+rise*.24+.62)] if rise > 1.5 else ())
            quad(mb, [(-hw, .02, top), (hw, .02, top), (0, .02, top+rise-.05), (0, .02, top+rise-.06)], PLASTER, (.20, .15, .11))
            if rise > 1.5: glow(mb, R, 0, -.06, top+rise*.24, .58, .58, False)
            with tint(mb, GREY_): log(mb, R, (-hw-.12, -.12, top+.02), (hw+.12, -.12, top+.02), .10, wob=.13); [log(mb, R, (s_*(hw+.30), -.20, top-rise*.30/hw), (0, -.20, top+rise+.02), .085, wob=.12) for s_ in (-1, 1)]
    return zR
def stovepipe(mb, R, x, y, z0, z1, r=.13):
    with put(mb, x, y, z0): 
        with tint(mb, '#A2583C'): lathe(mb, [(r*1.3, 0, .6), (r*1.25, .12, .9), (r, .16, 1), (r*.94, z1-z0-.12, 1), (r*1.35, z1-z0-.08, 1), (r*1.35, z1-z0, 1), (r*.7, z1-z0, .3)], PLASTER, n=L3(10, 7, 5))
def goods(mb, R, F, items):
    """Oggetti di lavoro sul piano F: (tipo, x, y)."""
    for t, x, y in items:
        with put(mb, x, y, F, R.uniform(-20, 20)):
            if t == 'barrel': barrel(mb, R, R.uniform(.24, .30), R.uniform(.58, .74))
            elif t == 'crate': crate(mb, R, .52, .38)
            elif t == 'basket': merge(mb, basket(R, .26, .24))
            elif t == 'pot': merge(mb, pot(R, 1.0, True))
            elif t == 'trap': trap(mb, R, 0, 0, 0, R.uniform(.28, .36), R.uniform(.5, .62))
            elif t == 'rope': [cord(mb, [Vector((math.cos(a)*r_, math.sin(a)*r_, .03+.05*q)) for a in (2*math.pi*j/L3(14, 8, 5) for j in range(L3(15, 9, 6)))], .032) for q, r_ in enumerate((.22, .20, .17))] if C.lod < 2 else None
def hung_net(mb, R, x0, x1, y, z, drop=1.1, seed=0):
    """Rete buttata su una ringhiera o una trave, a pieghe."""
    web(mb, R, lambda u, v: Vector((lerp(x0, x1, u)+.05*math.sin(v*4+seed), y-.09-.07*math.sin(u*11+seed)*v, z-v*drop*(.72+.28*math.sin(u*4.2+seed)))), max(6, round((x1-x0)*9)), max(5, round(drop*8)))
def marsh_house_small(R):
    """Casetta: piano a 3 m, timpano sul fronte, balconcino di lavoro con reti stese e scala a pioli."""
    mb = MB(); F = 3.; X, Y = 1.65, 1.6; x0, x1, y0, y1 = -2.15, 2.15, -3.0, 2.0; xs, ys = (-1.85, 0, 1.85), (-2.7, -.5, 1.7); legs(mb, R, xs, ys, F, .125); slab(mb, R, x0, x1, y0, y1, F)
    zR = cabin(mb, R, X, Y, F, 2.05, 1.95, doors=((0, 2.35),), wins=((0, .95), (1, 1.6), (3, 1.6)), bays=(3, 2))
    rail(mb, R, (x0+.1, y0+.1, F), (.35, y0+.1, F), .92, 2); rail(mb, R, (1.25, y0+.1, F), (x1-.1, y0+.1, F), .92, 1); rail(mb, R, (x0+.1, y0+.1, F), (x0+.1, -Y, F), .92, 1); rail(mb, R, (x1-.1, y0+.1, F), (x1-.1, -Y, F), .92, 1)
    ladder(mb, R, (.8, y0-.95, -.6), (.8, y0-.02, F+.85), .56); stovepipe(mb, R, .75, .7, F+2.9, zR+.75); lantern(mb, R, .0, -Y-.34, F+1.95); hung_net(mb, R, x0+.2, -.4, y0+.06, F+.88, 1.7, 1.)
    fishes(mb, R, (-1.55, -Y-.36, F+1.72), (-.25, -Y-.36, F+1.72), 5, .34); log(mb, R, (-1.7, -Y-.36, F+1.78), (-.1, -Y-.36, F+1.78), .028, wob=.1)
    goods(mb, R, F+.01, (('barrel', -1.7, -2.45), ('basket', -1.05, -2.2), ('trap', 1.75, -2.35), ('pot', 1.5, -1.95))); reeds(mb, R, [(R.choice((-1, 1))*R.uniform(1.6, 2.6), R.uniform(-2.4, 2.2)) for _ in range(14)], 1.4)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, zR-.6))]+leg_boxes(xs, ys, F)
def marsh_house_gable(R):
    """Casa media: piano a 3 m, ballatoio su tre lati, porta verde acqua e abitazione piu' larga."""
    mb = MB(); F = 3.; X, Y = 2.35, 2.0; x0, x1, y0, y1 = -3.5, 3.5, -3.35, 2.4; xs, ys = (-3.15, -1.05, 1.05, 3.15), (-3.0, -.4, 2.05); legs(mb, R, xs, ys, F, .14); slab(mb, R, x0, x1, y0, y1, F)
    zR = cabin(mb, R, X, Y, F, 2.25, 2.35, doors=((0, 2.95),), wins=((0, 1.05), (1, 1.1), (1, 2.9), (3, 1.2), (3, 2.8)), bays=(4, 3))
    rail(mb, R, (x0+.1, y0+.1, F), (-.55, y0+.1, F), .95, 3); rail(mb, R, (.65, y0+.1, F), (x1-.1, y0+.1, F), .95, 3); [rail(mb, R, (sg*(x1-.1), y0+.1, F), (sg*(x1-.1), y1-.2, F), .95, 4) for sg in (-1, 1)]
    ladder(mb, R, (.05, y0-1.0, -.6), (.05, y0-.02, F+.9), .60); lantern(mb, R, -.05, -Y-.36, F+2.0); stovepipe(mb, R, -1.0, .9, F+3.2, zR+.6, .14)
    hung_net(mb, R, x0+.3, -1.5, y0+.06, F+.92, 1.9, 2.); draped(mb, R, 1.7, y0+.1, F+.97, .7, .62, '#5E9384', '#D9D0A8'); draped(mb, R, 2.55, y0+.1, F+.97, .5, .50, '#B9563E', '#E8C978')
    fishes(mb, R, (X+.42, -1.5, F+1.95), (X+.42, 1.2, F+1.95), 8, .40); log(mb, R, (X+.42, -1.8, F+2.02), (X+.42, 1.5, F+2.02), .035, wob=.1)
    goods(mb, R, F+.01, (('barrel', -3.0, -2.6), ('barrel', -2.4, -2.75), ('crate', 2.95, -2.3), ('basket', 2.9, -1.5), ('trap', -2.95, -.6), ('trap', -2.95, .35), ('rope', 1.4, -2.8), ('pot', 1.7, -2.3))); reeds(mb, R, [(R.choice((-1, 1))*R.uniform(2.6, 3.9), R.uniform(-2.8, 2.6)) for _ in range(18)], 1.5)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, zR-.8)), ((x0, y0, F), (-.55, y0+.18, F+1)), ((.65, y0, F), (x1, y0+.18, F+1)), ((x0, y0, F), (x0+.18, y1, F+1)), ((x1-.18, y0, F), (x1, y1, F+1))]+leg_boxes(xs, ys, F)
def marsh_house_two(R):
    """Casa a due livelli: bottega a pelo di pontile (1,2 m), ballatoio e abitazione sopra (3,6 m), gronda sul fronte."""
    mb = MB(); F, F2 = 1.2, 3.62; X, Y = 2.35, 1.75; x0, x1, y0, y1 = -3.2, 3.2, -3.4, 2.1; xs, ys = (-2.9, -.95, .95, 2.9), (-3.1, -.6, 1.8); legs(mb, R, xs, ys, F, .15); slab(mb, R, x0, x1, y0, y1, F)
    shell(mb, R, X, Y, F, F2-F-.10, doors=((0, 1.15), ), wins=((0, 3.35, .80, False), (1, 1.7, .8), (3, 1.75, .8)), bays=(3, 2)); yb = -Y-1.25
    with tint(mb, BOAT2):
        for x in (-2.2, -.75, .75, 2.2): log(mb, R, (x, yb-.12, F2-.22), (x, Y, F2-.22), .10, wob=.12); log(mb, R, (x, -Y-.06, F2-1.05), (x, yb+.18, F2-.30), .07, wob=.14, seg=2)
    planks_y(mb, R, -X-.25, X+.25, yb, -Y+.05, F2-.06); quad(mb, [(-X, -Y, F2-.12), (X, -Y, F2-.12), (X, Y, F2-.12), (-X, Y, F2-.12)][::-1], W_NAT[1], .5)
    zR = cabin(mb, R, X+.12, Y+.12, F2-.02, 2.42, 2.1, 'eave', over=.50, doors=((0, 2.5, '#A8794C'),), wins=((0, .95), (0, 3.9), (1, 1.9), (3, 1.9)), bays=(4, 2)); zb = F2-.05
    rail(mb, R, (-X-.18, yb+.08, zb), (-.35, yb+.08, zb), .92, 2); rail(mb, R, (.45, yb+.08, zb), (X+.18, yb+.08, zb), .92, 2); [rail(mb, R, (sg*(X+.18), yb+.08, zb), (sg*(X+.18), -Y-.1, zb), .92, 1) for sg in (-1, 1)]
    ladder(mb, R, (.05, yb-.80, F), (.05, yb-.02, zb+.85), .56); stovepipe(mb, R, 1.35, .75, F2+2.6, zR+1.5); lantern(mb, R, -.2, -Y-.40, F2+1.75); lantern(mb, R, 1.95, -Y-.36, F+1.9)
    hung_net(mb, R, -X, -.6, yb+.04, zb+.88, 1.9, 3.); hung_net(mb, R, x0+.1, x0+1.0, y0+.4, F+1.5, 1.2, 5.); [log(mb, R, (x, y0+.4, F-.1), (x, y0+.4, F+1.65), .05, wob=.16) for x in (x0+.05, x0+1.05)]; log(mb, R, (x0-.05, y0+.4, F+1.58), (x0+1.15, y0+.4, F+1.58), .04, wob=.12)
    bunches(mb, R, (.6, yb+.5, F2-.34), (2.1, yb+.5, F2-.34), 5, ('#8C7A46', '#A98A4A', '#7E8F4E')); fishes(mb, R, (-2.2, -Y-.32, F2+1.45), (-1.05, -Y-.32, F2+1.45), 4, .34)
    goods(mb, R, F+.01, (('barrel', 2.75, -2.1), ('barrel', 2.75, -2.75), ('crate', 1.6, -2.85), ('basket', 1.9, -2.3), ('trap', -2.75, -2.0), ('trap', -2.7, -1.2), ('rope', -1.7, -2.9), ('pot', .45, -2.1))); goods(mb, R, zb+.01, (('basket', 1.9, -2.55), ('pot', 1.2, -2.7)))
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(2.6, 3.7), R.uniform(-3.0, 2.4)) for _ in range(16)], 1.3)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, F2)), ((-X-.12, -Y-.12, F2), (X+.12, Y+.12, zR-.7)), ((-X-.25, yb, F2-.25), (X+.25, -Y, F2-.05))]+leg_boxes(xs, ys, F)
def path_rail(mb, R, P_, z, h=.98):
    for a, b in zip(P_, P_[1:]): rail(mb, R, (a[0], a[1], z), (b[0], b[1], z), h, max(1, round(math.hypot(b[0]-a[0], b[1]-a[1])/1.25)))
def marsh_smokehouse(R):
    """L'affumicatoio, l'edificio piu' grande: magazzino con porta rossa e pesci appesi in basso, abitazione tonda a un capo sopra, balcone che gira, lanterna di fumo sul tetto."""
    mb = MB(); F, F2 = 1.2, 4.1; xl, xc, r, rb = -3.5, 1.5, 2.35, 3.75; H = 2.50; n = L3(8, 6, 4)
    x0, x1, y0, y1 = -4.6, 5.0, -4.4, 3.0; xs, ys = (-4.2, -2.1, 0, 2.1, 4.6), (-4.0, -1.4, .8, 2.6); legs(mb, R, xs, ys, F, .16); slab(mb, R, x0, x1, y0, y1, F)
    ring = lambda q: [(xl, -q), (xc-1.7, -q), (xc, -q)]+[(xc+math.sin(math.pi*i/n)*q, -math.cos(math.pi*i/n)*q) for i in range(1, n)]+[(xc, q), (xc-1.7, q), (xl, q)]
    with put(mb, (xl+xc+.4)/2, 0, 0): shell(mb, R, (xc+.4-xl)/2-.15, 1.95, F, F2-F-.10, doors=((0, 3.0, '#C1502F'),), wins=((0, 4.35, .85, False), (1, 2.0, .85), (3, 2.0, .85)), bays=(4, 3))
    O, B_ = ring(r), ring(rb); O[0] = (xl, -r); B_[0], B_[-1] = (xl-.35, -rb), (xl-.35, rb)
    for i, (a, b) in enumerate(zip(O, O[1:])):                                                     # muri del piano alto, un pannello per lato
        w = math.hypot(b[0]-a[0], b[1]-a[1]); rz = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        with put(mb, a[0], a[1], 0, rz):
            timber_wall(mb, R, w, H, F2, MA_LIME, max(1, round(w/1.5)), brace=(), wood=GREY_)
            with tint(mb, AQUA): [beam(mb, R, (-.04, F2+z_), (w+.04, F2+z_), .17, .16) for z_ in (H-.10,)]
            if i == 1:
                with put(mb, w*.5, -.05, F2): door(mb, R, .92, 1.80, arch=False, col='#C1502F', stones=False, step=False)
            elif w > .9:
                for x_ in ((w*.27, w*.74) if w > 2.6 else (w/2,)):
                    with put(mb, x_, -.07, F2+.86): win(mb, R, min(.72, w*.62), .82, frame=AQUA, box=i in (0, 2), lit=True)
    with put(mb, xl, r, 0, -90): timber_wall(mb, R, 2*r, H, F2, MA_LIME, 3, brace=(0,), wood=GREY_)
    k = L3(15, 9, 4)                                                                              # solaio di assi sotto l'abitazione, con tre travi: da sotto il balcone si vede
    for q in range(k):
        y_ = lerp(-r, r, (q+.5)/k); e_ = xc+math.sqrt(max(0, r*r-min(abs(y_)+r/k, r)**2))+.10
        with tint(mb, R.choice((BOAT, '#A08A6E', '#86755F', '#9C9484'))): plank(mb, R, ((xl+e_)/2, y_, F2-.05), (e_-xl, 2*r/k-.015, .07), long=0)
    with tint(mb, BOAT2): [log(mb, R, (x_, -r, F2-.17), (x_, r, F2-.17), .09, wob=.1) for x_ in (-2.6, -.2, 2.2)]
    for a, b, c, d in zip(O, O[1:], B_, B_[1:]):                                                   # balcone di assi radiali
        w = math.hypot(d[0]-c[0], d[1]-c[1]); k = max(1, round(w/L3(.27, .4, .8)))
        for q in range(k):
            t0, t1 = (q+.03)/k, (q+.97)/k; P4 = [Vector((*[lerp(c[m], d[m], t) for m in (0, 1)], F2)) for t in (t0, t1)]+[Vector((*[lerp(a[m], b[m], t) for m in (0, 1)], F2)) for t in (t1, t0)]; e = R.uniform(-.012, .006); dn = Vector((0, 0, .08)); P4 = [p+Vector((0, 0, e)) for p in P4]
            us = [uv(R.choice(W_PAINT[:1]+[W_PAINT[1]]), *z_) for z_ in ((.05, .1), (.05, .9), (.6, .9), (.6, .1))]
            with tint(mb, R.choice((BOAT, '#A08A6E', '#86755F', '#9C9484'))): mb.add(P4+[p-dn for p in P4], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], us+us, [1.]*4+[.6]*4, smooth=False)
        with tint(mb, BOAT2): log(mb, R, (*c, F2-.16), (*d, F2-.16), .11, wob=.12); log(mb, R, (a[0]*.9+c[0]*.1, a[1]*.6, F2-.20), (c[0], c[1], F2-.20), .09, wob=.12)
    with tint(mb, BOAT2):
        for x, y in ((xl+.1, -rb+.2), (-1.4, -rb+.2), (xc-.1, -rb+.2), (xc+2.55, -2.45), (xc+3.45, .1), (xc+2.3, 2.6), (-1.4, rb-.9), (xl+.1, rb-.9)): log(mb, R, (x+R.uniform(-.08, .08), y, F-.1), (x, y, F2-.2), .13, .12, wob=.18); wrap(mb, x, y, F2-.45, .15, 3)
    path_rail(mb, R, [(xl-.3, -r+.1)]+[(x*1.-(.05 if i else 0), y*.985) for i, (x, y) in enumerate(B_[:-1])]+[(xl-.3, rb*.985)], F2)
    top, rise = F2+H, 2.25; T_ = [(xl-.55, -r-.75), (xc-1.7, -r-.75), (xc, -r-.75)]+[(xc+math.sin(math.pi*i/12)*(r+.75), -math.cos(math.pi*i/12)*(r+.75)) for i in range(1, 12)]+[(xc, r+.75), (xc-1.7, r+.75), (xl-.55, r+.75)]
    ln = [0]
    for a, b in zip(T_, T_[1:]): ln.append(ln[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    def f(u, v):                                                                                   # una sola falda che gira attorno al capo tondo
        s_ = min(max(u, 0), 1)*ln[-1]; i = next(i for i in range(1, len(ln)) if s_ <= ln[i]+1e-6); t = (s_-ln[i-1])/(ln[i]-ln[i-1]); x, y = lerp(T_[i-1][0], T_[i][0], t), lerp(T_[i-1][1], T_[i][1], t)
        return Vector((lerp(x, min(x, xc-.35), v), y*(1-v)+.015*(1-2*(y < 0)), top-.42+(rise+.42)*v**1.08+.07*math.sin(u*17)*(1-v)))
    with tint(mb, MA_STRAW, False): roof_face(mb, R, f, 'thatch', curved=3, T=.26)
    ridge_roll(mb, R, xl-.6, xc-.1, lambda u: top+rise+.12, n=L3(10, 6, 3))
    for i in range(L3(9, 4, 0)): x = lerp(xl-.3, xc-.5, i/8); cord(mb, [Vector((x, math.cos(a)*.25, top+rise+.11+math.sin(a)*.25)) for a in (2*math.pi*q/9 for q in range(10))], .026, '#8A6A42')
    with put(mb, xl, 0, 0, -90):                                                                   # timpano di assi
        wall_boards(mb, R, -r, r, -.05, top-.05, lambda x: top+rise*(1-abs(x)/r)-.12, ('#A08C70', '#8E7B62', '#B09C80', '#7F735E')); glow(mb, R, 0, -.06, top+.55, .7, .7, False)
        with tint(mb, GREY_): log(mb, R, (-r-.1, -.12, top), (r+.1, -.12, top), .11, wob=.12); [log(mb, R, (s_*(r+.45), -.30, top-.42), (0, -.30, top+rise+.05), .09, wob=.12) for s_ in (-1, 1)]
    zc = top+rise-.25                                                                              # lanterna di fumo: graticci sovrapposti e cappello di canne
    with put(mb, -1.0, 0, zc):
        with tint(mb, '#5A4636'): [plank(mb, R, (sx*.44, sy*.44, .55), (.11, .11, 1.5), long=2) for sx in (-1, 1) for sy in (-1, 1)]; quad(mb, [(-.36, -.36, .2), (.36, -.36, .2), (.36, -.36, 1.2), (-.36, -.36, 1.2)], DARK, .8); quad(mb, [(.36, .36, .2), (-.36, .36, .2), (-.36, .36, 1.2), (.36, .36, 1.2)], DARK, .8); quad(mb, [(.36, -.36, .2), (.36, .36, .2), (.36, .36, 1.2), (.36, -.36, 1.2)], DARK, .8); quad(mb, [(-.36, .36, .2), (-.36, -.36, .2), (-.36, -.36, 1.2), (-.36, .36, 1.2)], DARK, .8)
        for k in range(L3(6, 6, 3)):
            z_ = .28+k*(1.0/L3(6, 6, 3))
            with tint(mb, R.choice(('#8A6A4A', '#7A5C42', '#96764F'))):
                for q in range(4):
                    with put(mb, 0, 0, z_, 90*q, 0): plank(mb, R, (0, -.55, 0), (1.22, .17, .05), Matrix.Rotation(math.radians(32), 4, 'X'))
        with tint(mb, MA_STRAW, False): roof_face(mb, R, cone_f(.98, .06, 1.20, .95, lambda v: (1-v)**1.05), 'thatch', curved=2, T=.12)
        log(mb, R, (0, 0, 2.0), (.03, 0, 2.45), .06, .045, wob=.1)
    log(mb, R, (-3.3, -2.45, F+2.45), (-.95, -2.45, F+2.45), .05, wob=.12); fishes(mb, R, (-3.2, -2.45, F+2.40), (-1.0, -2.45, F+2.40), 11, .62); log(mb, R, (-3.3, -2.80, F+2.25), (-1.3, -2.80, F+2.25), .045, wob=.12); fishes(mb, R, (-3.2, -2.80, F+2.20), (-1.4, -2.80, F+2.20), 8, .5)
    with put(mb, .95, -r-.12, F2-.95): fish_sign(mb, R, '#B98A54')
    with put(mb, -3.7, -rb-.02, F2+1.15): log(mb, R, (0, 0, -1.2), (0, 0, .75), .07, wob=.12); log(mb, R, (0, 0, .62), (0, -1.15, .68), .05, wob=.1); [log_iron(mb, R, (0, y, .62), (0, y, .40)) for y in (-.35, -.95)]; plank(mb, R, (0, -.65, .10), (.06, .85, .58), long=1); [(put_fish(mb, R, sx)) for sx in (-1, 1)]
    for x, y, z in ((-.35, -r-.40, F2+1.9), (xc+.2, -r-.40, F2+1.9), (.9, -2.35, F+2.0), (-1.0, -2.35, F+1.9)): lantern(mb, R, x, y, z)
    ladder(mb, R, (3.9, -3.2, F), (3.9, -2.55, F2+.85), .55)
    goods(mb, R, F+.01, (('barrel', -4.1, -3.0), ('barrel', -3.5, -3.6), ('barrel', -4.2, -3.7), ('crate', 1.7, -2.6), ('barrel', 2.4, -2.5), ('trap', 3.2, -3.7), ('trap', 4.4, -3.8), ('basket', 1.1, -3.0), ('basket', -2.4, -3.5), ('rope', .2, -3.6), ('trap', 2.8, -1.2), ('crate', 3.6, .6), ('barrel', 2.8, 1.6)))
    goods(mb, R, F2+.01, (('pot', -3.2, -3.2), ('pot', -2.4, -3.3), ('basket', -1.2, -3.25), ('pot', .8, -3.3), ('barrel', 1.6, -3.1), ('pot', 3.6, -2.3), ('pot', 4.6, -.6))); hung_net(mb, R, 1.6, 3.1, y0+.05, F-.05, 1.0, 1.)
    draped(mb, R, -.6, -rb*.985, F2+1.0, .7, .6, '#5E9384', '#D9D0A8'); reeds(mb, R, [(R.choice((R.uniform(-5.2, -4.5), R.uniform(4.9, 5.6))), R.uniform(-4., 3.)) for _ in range(20)]+[(R.uniform(-4, 4.5), 3.2+R.uniform(0, .5)) for _ in range(10)], 1.5)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((xl, -1.95, F), (xc+.4, 1.95, F2)), ((xl, -r, F2), (xc, r, top+.6)), ((xc, -r*.82, F2), (xc+r*.75, r*.82, top+.4)), ((xl-.35, -rb, F2-.25), (xc, rb, F2)), ((xc, -rb*.86, F2-.25), (xc+rb*.6, rb*.86, F2)), ((xc+rb*.6, -rb*.62, F2-.25), (xc+rb*.92, rb*.62, F2)), ((xl-.35, -rb, F2), (xc, -rb+.12, F2+1.))]+leg_boxes(xs, ys, F)
def put_fish(mb, R, sx):
    with put(mb, sx*.04, -.65, .10, 90), tint(mb, '#D8B25E'): fish_sign(mb, R, '#D8B25E')
def marsh_watchtower(R, LEAN=.15):
    """Torre di vedetta storta: quattro montanti legati, scala che gira fuori su quattro rampe, casotto con lanterna e cappello di canne a 9,2 m."""
    mb = MB(); a, w = 1.75, 1.0; F, rise, n = .9, 2.1, 4; top = F+rise*n; e = a+.18+w
    for sx in (-1, 1):
        for sy in (-1, 1):
            with tint(mb, BOAT2):
                for z0, z1 in ((-2., 3.2), (3.0, 6.3), (6.1, top)): log(mb, R, (sx*a, sy*a, z0), (sx*a*(1 if z1 < 9 else .98), sy*a, z1), .17-.012*z0/3, .155-.012*z0/3, wob=.12)
            for z in (F-.1, 3.1, 6.2, top-.35): wrap(mb, sx*a, sy*a, z, .19, 4)
    with tint(mb, BOAT2):
        for k in range(n+1):
            z = F+rise*k-.16
            for q in range(4):
                with put(mb, 0, 0, 0, 90*q): log(mb, R, (-a-.35, -a-.02, z), (a+.35, -a-.02, z), .11, wob=.12); (log(mb, R, (-a, -a+.1, z+.25), (a, -a+.1, z+rise-.2), .07, wob=.14), log(mb, R, (a, -a+.18, z+.25), (-a, -a+.18, z+rise-.2), .07, wob=.14)) if k < n else None
    for q in range(2):                                                                             # rivestimento di assi storte sui due lati di sopravvento
        with put(mb, 0, 0, 0, 90+90*q): wall_boards(mb, R, -a+.05, a-.05, -a+.26, 3.2 if q else 5.2, top-.4, ('#8E7B66', '#7A6A58', '#9C8A74', '#6E6152'), gaps=[(-.3, .3, 6.9, 7.6)])
    slab(mb, R, -e, e, -e, -a-.18, F); boxes = [((-e, -e, F-.3), (e, -a-.18, F))]
    for k in range(n):                                                                             # rampe: fronte, destra, retro, sinistra
        z = F+rise*k; q = k; L = a+.18
        with put(mb, 0, 0, 0, 90*q):
            stair(mb, R, (-L, -a-.18-w/2, z), (L, -a-.18-w/2, z+rise), w-.14, rails=(-1,)) 
            c = [(L, -e), (e, -e), (e, -L), (L, -L)]; planks_y(mb, R, L, e, -e, -L, z+rise)
            with tint(mb, BOAT2): log(mb, R, (L-.2, -e+.15, z+rise-.16), (e+.1, -e+.15, z+rise-.16), .09, wob=.1); log(mb, R, (e-.15, -e+.05, z+rise-.17), (a, -a, z+rise-1.25), .075, wob=.13); log(mb, R, (e-.12, -e-.05, z+rise-.10), (e-.12, -L+.1, z+rise-.10), .08, wob=.1)
            if k < n-1: rail(mb, R, (L, -e+.07, z+rise), (e-.07, -e+.07, z+rise), .92, 1); rail(mb, R, (e-.07, -e+.07, z+rise), (e-.07, -L, z+rise), .92, 1)
        M_ = Matrix.Rotation(math.radians(90*q), 3, 'Z')
        def rb(p0, p1, *h): A_, B_ = M_ @ Vector(p0), M_ @ Vector(p1); return (tuple(round(min(s, t), 4) for s, t in zip(A_, B_)), tuple(round(max(s, t), 4) for s, t in zip(A_, B_)), *h)
        up = q in (0, 1); boxes += [rb((-L, -e, z-.4), (L, -a-.18, z), *((z, z+rise) if up else (z+rise, z)), *(('x',) if q % 2 == 0 else ())), rb((L, -e, z+rise-.25), (e, -L, z+rise))]
    D = 2.75; hole = (-e, -L)                                                                      # casotto
    slab(mb, R, -a-.35, D, -a-.35, a+.35, top+.0); boxes.append(((-a-.35, -a-.35, top-.3), (D, a+.35, top)))
    X = 1.25; H = 2.0
    with put(mb, .12, 0, 0):
        for q, (x, y, rz, w_) in enumerate(face_sides(-X, X, -X, X)):
            with put(mb, x, y, 0, rz):
                wall_boards(mb, R, 0, w_, 0, top, top+H, ('#9C7A54', '#86684A', '#AA8860', '#7C6248'), gaps=[(w_/2-.44, w_/2+.44, *((top, top+1.75) if q == 1 else (top+.72, top+1.62)))])
                with tint(mb, '#6E523A'): beam(mb, R, (-.06, top+.08), (w_+.06, top+.08), .16, .16); beam(mb, R, (-.06, top+H-.04), (w_+.06, top+H-.04), .18, .18); [beam(mb, R, (x_, top), (x_, top+H), .17, .17) for x_ in (0, w_)]
                if q == 1:
                    with put(mb, w_/2, -.03, top): door(mb, R, .8, 1.7, arch=False, col=AQUA, stones=False, step=False)
                else: glow(mb, R, w_/2, -.02, top+.72, .86, .88)
        with put(mb, 0, 0, top+H-.10, 45), tint(mb, MA_STRAW, False): roof_face(mb, R, cone_f(2.45, .08, 0, 3.0, lambda v: (1-v)**1.10), 'thatch', curved=3, T=.22)
        log(mb, R, (0, 0, top+H+2.75), (.04, 0, top+H+3.35), .08, .05, wob=.1); cord(mb, [Vector((math.cos(t)*.16, math.sin(t)*.16, top+H+2.85)) for t in (2*math.pi*i/9 for i in range(10))], .035, '#8A6A42')
        lantern(mb, R, -.95, -X-.55, top+1.75); log(mb, R, (-.95, -X, top+1.95), (-.95, -X-.65, top+1.93), .04, wob=.1)
        boxes.append(((-X+.12, -X, top), (X+.12, X, top+H+1.2)))
    y_ = a+.28; path_rail(mb, R, [(-a-.28, -L+.05), (-a-.28, y_), (D-.08, y_), (D-.08, -y_), (-.6, -y_)], top)
    web(mb, R, lambda u, v: Vector((lerp(-1.3, .4, u), a+.42+.05*math.sin(u*9), top+.9-v*(1.9+.5*math.sin(u*4)))), 12, 12); ladder(mb, R, (D+.18, .6, top-3.4), (D+.12, .6, top+.5), .5)
    goods(mb, R, F+.01, (('barrel', -2.45, -2.5), ('trap', 2.5, -2.5))); reeds(mb, R, [(R.uniform(-3.2, 3.2), R.choice((-1, 1))*R.uniform(1.2, 3.2)) for _ in range(18)], 1.5)
    lean = lambda z: LEAN*max(0, z-F)+.0016*max(0, z-F)**2
    for v in mb.v: v.x += lean(v.z)
    DOORS[:] = [(d[0], (round(d[1][0]+lean(d[1][2]), 3), *d[1][1:]), *d[2:]) for d in DOORS]
    # le rampe lungo X seguono la torre storta ai due capi: se no in cima resta uno scalino e in fondo un vuoto
    return mb, [((p[0]+lean(h[0] if h[2:] else q[2]), p[1], p[2]), (q[0]+lean(h[1] if h[2:] else q[2]), q[1], q[2]), *h) for p, q, *h in boxes]
def pier(kind):
    def go(R):
        """Pontile largo 2,6 m, piano a 0,6 m, modulo da 4 m lungo Y; 'end' chiude con lanterna, scaletta e nasse."""
        mb = MB(); F, W, L = .6, 1.3, 2.; planks_y(mb, R, -W, W, -L, L, F, gone=(.36,) if kind == 'b' else (), th=.09, wide=.30)
        with tint(mb, BOAT2):
            for x in (-.95, 0, .95): log(mb, R, (x, -L, F-.20), (x, L, F-.20), .10, .10, wob=.07)
            for y in (-1.1, 1.1): log(mb, R, (-W-.30, y, F-.38), (W+.30, y, F-.38), .125, .12, wob=.14)
        for sg in (-1, 1):
            for y in (-1.1, 1.1): h = R.choice((.35, .55, .8, .95)); pile(mb, R, sg*(W+.12), y, -2., F+h, .155, .07, F+h-.18, R.random() < .3); wrap(mb, sg*(W+.12), y, F-.36, .19, 3)
        if kind == 'end':
            for x in (-.75, .75): pile(mb, R, x, -L-.10, -2., F+.7, .15, .05, F+.5)
            with tint(mb, BOAT2): log(mb, R, (W+.12, 1.1, F), (W+.16, 1.1, F+2.3), .085, .07, wob=.12); log(mb, R, (W+.14, 1.1, F+2.1), (W-.55, 1.1, F+2.16), .05, wob=.1)
            lantern(mb, R, W-.48, 1.1, F+1.98); ladder(mb, R, (0, -L-.42, -1.2), (0, -L-.12, F+.45), .5); goods(mb, R, F+.01, (('trap', -.85, .6), ('trap', -.9, 1.35), ('rope', .8, -1.3), ('barrel', .95, .35)))
        elif kind == 'b': goods(mb, R, F+.01, (('rope', -.9, -1.0), ('trap', .9, 1.2)))
        reeds(mb, R, [(R.choice((-1, 1))*R.uniform(1.5, 2.1), R.uniform(-1.9, 1.9)) for _ in range(9)], 1.2)
        return mb, [((-W, -L, F-.35), (W, L, F))]+[((sg*(W+.12)-.15, y-.15, -2.), (sg*(W+.12)+.15, y+.15, F+.3)) for sg in (-1, 1) for y in (-1.1, 1.1)]
    return go
def marsh_catwalk(R):
    """Passerella sospesa: campata di 6 m, larga 1,3 m, piano a 1,2 m che cede al centro di 25 cm; corde ai lati."""
    mb = MB(); F, W, L = 1.2, .65, 3.; zf = lambda y: F-.25*(1-(y/L)**2); n = L3(26, 20, 10)
    for i in range(n):
        y = lerp(-L, L, (i+.5)/n)
        with tint(mb, R.choice((BOAT, '#A08A6E', '#86755F', '#9C9484'))): plank(mb, R, (R.uniform(-.05, .05), y, zf(y)-.035), (2*W+R.uniform(-.06, .10), 2*L/n-.025, .07), Matrix.Rotation(R.gauss(0, .02), 4, 'Z') @ Matrix.Rotation(math.atan(.5*y/L**2)+R.gauss(0, .015), 4, 'X'))
    Y_ = [lerp(-L, L, i/L3(12, 8, 4)) for i in range(L3(13, 9, 5))]
    for sg in (-1, 1):
        cord(mb, [Vector((sg*W*.8, y, zf(y)-.10)) for y in Y_], .05); [cord(mb, [Vector((sg*(W+.10), y, zf(y)+h-.10*(1-(y/L)**2))) for y in Y_], r_) for h, r_ in ((1.0, .034), (.52, .024))]
        for y in Y_[1:-1]: cord(mb, [Vector((sg*W*.85, y, zf(y)-.08)), Vector((sg*(W+.10), y, zf(y)+1.0-.10*(1-(y/L)**2)))], .018)
        for y in (-L+.05, L-.05): pile(mb, R, sg*(W+.12), y, -2., F+1.18, .12, .06, F+.98, sg > 0 and y < 0)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(.8, 1.5), R.uniform(-2.8, 2.8)) for _ in range(9)], 1.3)
    return mb, [((-W, y0, .6), (W, y1, F), zf(y0), zf(y1)) for y0, y1 in ((-L, -1.5), (-1.5, 0), (0, 1.5), (1.5, L))]
def marsh_reed_boat(R):
    """Barca di canne lunga 5,4 m: fasci legati affiancati, punte rialzate, panche e remo. Galleggia con la chiglia a -0,18 m."""
    mb = MB(); L = 2.7; B = lambda t: .68*max(0, 1-abs(t)**2.0)**.85+.03; k = lambda t: -.18+1.02*abs(t)**3.6; g = lambda t: .36+.66*abs(t)**2.4; V = L3(13, 9, 6); n = L3(20, 12, 7); m = L3(6, 5, 3)
    f = lambda t, v: (lambda a: Vector((L*t, -B(t)*math.cos(a), lerp(g(t), k(t), math.sin(a)**.8))))(math.pi*v)
    for j in range(V):                                                                             # fasci di canne: tubi continui che si assottigliano alle punte
        v = (j+.5)/V; vs, cs, us = [], [], []
        for i in range(n+1):
            t = lerp(-.985, .985, i/n); p = f(t, v); d = (f(min(1, t+.02), v)-f(max(-1, t-.02), v)).normalized(); o = (f(t, min(1, v+.03))-f(t, max(0, v-.03))).normalized(); w = o.cross(d).normalized(); r_ = (.098 if 0 < j < V-1 else .115)*(13/V)*max(.30, (1-abs(t)**3)**.6)
            for q in range(m): a = 2*math.pi*q/m; vs.append(p+(o*math.cos(a)+w*math.sin(a))*r_); cs.append((.74+.30*math.sin(i*2.2+j))*.18+.86 if (i % 4) else .70); us.append(uv(THATCH, tri_wave(j*.31+q/m*.35), tri_wave(i/n*2.2)))
        with tint(mb, R.choice(('#C6AA88', '#B69672', '#D2B898')), False): mb.add(vs, [(i*m+q, i*m+(q+1) % m, (i+1)*m+(q+1) % m, (i+1)*m+q)[::-1] for i in range(n) for q in range(m)]+[tuple(range(m)), tuple(range(n*m, n*m+m))[::-1]], us, cs)
    for t in (-.93, -.74, -.5, -.22, .06, .34, .6, .82, .94)[::L3(1, 1, 2)]:                      # legature
        for dt in (-.012, .012)[:L3(2, 1, 1)]: cord(mb, [(lambda p: p+(p-Vector((p.x, 0, g(t)))).normalized()*.10)(f(t+dt, v)) for v in (.04+.92*i/L3(12, 8, 5) for i in range(L3(13, 9, 6)))], .024, '#8A6238')
    for t in (-.45, .05, .5):
        with tint(mb, '#8A6844'): plank(mb, R, (L*t, 0, .24), (.24, 2*B(t)+.02, .05), long=1)
    with tint(mb, '#A07C52'): log(mb, R, (-1.5, .25, .32), (1.0, -.62, .56), .032, wob=.06); plank(mb, R, (1.18, -.70, .575), (.55, .17, .035), Matrix.Rotation(-.34, 4, 'Z') @ Matrix.Rotation(-.09, 4, 'Y'), bev=.012)
    goods(mb, R, .02, (('basket', -1.75, .0), ('rope', 1.75, 0)))
    if C.lod == 2: blade(mb, R, (0, 0, .1), .1, .02, .3, 0, 1, .6)
    else: [blade(mb, R, (L*sg*.97, R.gauss(0, .03), g(1)-.02), R.uniform(.12, .26), .022, .4, R.uniform(0, 6.28), 1, .85) for sg in (-1, 1) for _ in range(9)]
    return mb, [((-1.9, -.68, -.3), (1.9, .68, .30))]
def marsh_net_rack(R):
    """Stenditoio di reti: tre pali storti, pertica e una rete larga coi sugheri. 4 m; quota 0 = piano su cui poggia."""
    mb = MB(); xs = (-1.95, .1, 1.95)
    for x in xs: pile(mb, R, x, 0, -.5, 2.2+R.uniform(-.1, .2), .075, .10, 2.0)
    with tint(mb, BOAT2): log(mb, R, (-2.25, -.06, 2.02), (.35, -.06, 2.08), .048, wob=.12); log(mb, R, (-.1, -.06, 2.10), (2.25, -.06, 2.0), .048, wob=.12)
    web(mb, R, lambda u, v: Vector((lerp(-1.85, .2, u), -.12-.16*v*math.sin(u*8)-.12*v, 2.0-v*(1.55-.30*math.cos(u*7)))), 20, 14, floats=4); web(mb, R, lambda u, v: Vector((lerp(.25, 1.85, u), -.12+.14*v*math.sin(u*7), 2.02-v*(1.05+.30*math.sin(u*6)))), 14, 9, '#A88C62', floats=2)
    goods(mb, R, 0, (('trap', -1.3, .55), ('basket', .9, .45))); [blade(mb, R, (x+R.gauss(0, .12), R.gauss(0, .12), 0), R.uniform(.1, .35), .03*L3(1, 2, 3), .4, R.uniform(0, 6.28), R.choice((0, 1)), .7) for x in xs for _ in range(L3(8, 3, 1))]
    return mb, [((x-.10, -.10, -.4), (x+.10, .10, 2.2)) for x in xs]
def marsh_fish_rack(R):
    """Essiccatoio: due cavalletti, tre pertiche a gradoni e file di pesci. 3 m."""
    mb = MB()
    with tint(mb, BOAT2):
        for x in (-1.45, 1.45): log(mb, R, (x, -.75, -.4), (x+.04, .12, 2.35), .065, wob=.14); log(mb, R, (x, .75, -.4), (x-.04, -.12, 2.35), .065, wob=.14); wrap(mb, x, 0, 2.18, .10, 4); log(mb, R, (x, -.55, .62), (x, .55, .66), .045, wob=.1)
        P_ = ((0, 2.22), (-.36, 1.62), (.36, 1.66)); [log(mb, R, (-1.75, y, z), (1.75, y, z+R.uniform(-.03, .03)), .042, wob=.12) for y, z in P_]
    for (y, z), k in zip(P_, (11, 10, 10)): fishes(mb, R, (-1.35, y, z-.05), (1.35, y, z-.05), k, .46)
    goods(mb, R, 0, (('basket', -.6, -.1), ('crate', .7, .1))); [blade(mb, R, (R.choice((-1.45, 1.45))+R.gauss(0, .1), R.choice((-.7, .7)), 0), R.uniform(.1, .32), .03*L3(1, 2, 3), .4, R.uniform(0, 6.28), 1, .7) for _ in range(L3(22, 8, 3))]
    return mb, [((-1.6, -.6, 0), (1.6, .6, 2.2))]
def marsh_laundry(R):
    """Panni ad asciugare su una corda tra due pali, 4 m: tela, verde acqua e ruggine."""
    mb = MB(); P_ = sag((-1.9, 0, 2.15), (1.9, 0, 2.2), .22)
    for x in (-1.95, 1.95): pile(mb, R, x, 0, -.5, 2.35, .07, .10, 2.15)
    cord(mb, P_, .022); z = lambda x: 2.17-.22*(1-(x/1.9)**2)
    for x, w, h, c in ((-1.25, .55, .85, '#E2D6B8'), (-.55, .60, .95, '#5E9C8C'), (.15, .50, .72, '#D8CBA8'), (.80, .58, .98, '#C0553A'), (1.38, .36, .60, '#7C97A0')):
        with put(mb, x, 0, z(x)+.03): cloth(mb, R, w, h, c, .06)
    blade(mb, R, (-1.95, 0, 0), .2, .04, .3, 0, 1, .7); [blade(mb, R, (R.choice((-1.95, 1.95))+R.gauss(0, .1), R.gauss(0, .1), 0), R.uniform(.1, .3), .03, .4, R.uniform(0, 6.28), 1, .7) for _ in range(L3(14, 5, 0))]
    return mb, [((x-.10, -.10, -.4), (x+.10, .10, 2.3)) for x in (-1.95, 1.95)]
def marsh_traps(R):
    """Gruppo di nasse, una rovesciata, con un barile mezzo affondato."""
    mb = MB(); trap(mb, R, 0, 0, 0, .46, .80); trap(mb, R, .95, .25, 0, .40, .66); trap(mb, R, .45, -.62, .30, .36, .62, 78, 25)
    with put(mb, -.75, .45, .02, 20, 82): barrel(mb, R, .28, .72)
    cord(mb, [Vector((.2+.35*math.cos(a)*(1+.1*a), -.35+.25*math.sin(a), .03)) for a in (i*.6 for i in range(14))], .025); reeds(mb, R, [(-.9, -.2), (1.3, -.3), (.4, .7)], .9)
    return mb, [((-.45, -.45, 0), (.45, .45, .75)), ((.6, -.1, 0), (1.3, .6, .6)), ((-1.1, .1, 0), (-.4, .8, .5))]
def marsh_lamp_post(R):
    """Palo da lanterna del pontile: tronco da ormeggio, braccio con saetta e lampione appeso. Il lampione sporge verso -Y; quota 0 = piano su cui poggia."""
    mb = MB(); H = 2.55; pile(mb, R, 0, 0, -.5, H+.12, .085, .015, rope=.95)
    with tint(mb, BOAT2): log(mb, R, (0, .10, H-.03), (0, -.62, H+.04), .052, .045, wob=.10); log(mb, R, (0, -.02, H-.55), (0, -.38, H), .036, wob=.08)
    wrap(mb, 0, 0, H-.02, .105, 4); wrap(mb, 0, 0, H-.55, .10, 3)
    hang_lamp(mb, R, 0, -.55, H, drop=.14, s=1.)
    [blade(mb, R, (R.gauss(0, .12), R.gauss(0, .12), 0), R.uniform(.08, .22), .025, .4, R.uniform(0, 6.28), 1, .7) for _ in range(L3(9, 4, 1))]
    return mb, [((-.11, -.11, -.4), (.11, .11, H+.1))]
def marsh_gouged_stump(R):
    """Ceppo tagliato con due solchi di corna alla stessa altezza (traccia dell'hodag, scena 1.2): legno chiaro a vista, schegge e trucioli a terra. I solchi guardano -Y."""
    mb = MB(); bark_log(mb, R, (0, 0, -.4), (.02, 0, .88), .40, .34, caps=(0, 1), col='#5E5246', seg=L3(6, 3, 1))
    for i in range(6): a = 1.05*i+R.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0)); limb(mb, R, [d*.28+Vector((0, 0, .14)), d*.48+Vector((0, 0, -.02)), d*.72+Vector((0, 0, -.30))], lambda t: lerp(.11, .04, t), '#5E5246', 7, .14, .14, .5, i)
    on = lambda a, z, out=0.: Vector((math.sin(a)*(lerp(.40, .34, (z+.4)/1.28)+out), -math.cos(a)*(lerp(.40, .34, (z+.4)/1.28)+out), z))
    for k, a0 in enumerate((-.82, .08)):                                                          # due solchi diagonali, stessa quota
        path = [(a0+t*.74, .36+t*.34) for t in (0, .2, .4, .6, .8, 1.)]; fat = lambda r: (lambda t: .002+r*math.sin(math.pi*min(.97, max(.03, t))))
        for dz, out, r, col in ((.056, -.010, .040, '#E0BE86'), (0., -.004, .030, '#5A3A24'), (-.056, -.010, .040, '#D2AA70')):   # labbro chiaro, fondo scuro, labbro chiaro
            limb(mb, R, [on(a, z+dz*math.sin(math.pi*min(.95, max(.05, (a-a0)/.74))), out) for a, z in path], fat(r), col, 8, .08, .12, .5, k)
        for q in range(L3(9, 5, 2)):                                                              # schegge corte ai bordi
            t = R.uniform(.1, .9); a, z = a0+t*.74, .36+t*.34; side = R.choice((-1, 1)); b = on(a, z+side*.045, -.004)
            limb(mb, R, [b, on(a+R.uniform(-.05, .05), z+side*R.uniform(.07, .10), .022)], lambda u: lerp(.009, .001, u), R.choice(('#C9A671', '#8A6C4C')), 5, .2, .1, .3, q)
    for i in range(L3(11, 7, 3)):                                                                 # cima: qualche fibra strappata, bassa
        a, q = R.uniform(0, 6.28), R.uniform(.05, .30); b = Vector((math.cos(a)*q, math.sin(a)*q, .86)); limb(mb, R, [b, b+Vector((R.gauss(0, .025), R.gauss(0, .025), R.uniform(.025, .07)))], lambda u: lerp(.022, .001, u), '#C39C66', 5, .2, .2, .4, i)
    chips(mb, R, 0, -.45, .85, L3(60, 30, 10))
    for _ in range(L3(9, 5, 2)): a = R.uniform(0, 6.28); moss(mb, R, (math.cos(a)*.38, math.sin(a)*.38, R.uniform(.0, .12)), R.uniform(.07, .15), flat=.3, hang=.04)
    for _ in range(L3(30, 12, 3)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.52, math.sin(a)*.52, 0), R.uniform(.12, .34), L3(.02, .036, .08), R.uniform(.4, 1.), a, R.choice((0, 1, 2)), .7)
    return mb, [((-.38, -.38, -.4), (.38, .38, .86))]
def marsh_reek_vent(R):
    """Sfiato del puzzo (traccia dell'hodag, scena 1.2): cumulo basso di fango crepato con croste di zolfo, sassi bagnati ed erba secca. La nube gialla si aggiunge nel gioco."""
    mb = MB()
    for i in range(L3(34, 22, 9)):
        a = 6.283*i/L3(34, 22, 9)+R.uniform(-.12, .12); q = R.uniform(.34, .78); moss(mb, R, (math.cos(a)*q, math.sin(a)*q, .02+.16*(.8-q)), R.uniform(.17, .30), col=R.choice(('#4E4232', '#5C4C38', '#443A2E')), flat=.45, fuzz=.25)
    for i in range(L3(46, 26, 9)):
        a, q = R.uniform(0, 6.28), R.uniform(.22, .52); moss(mb, R, (math.cos(a)*q, math.sin(a)*q, .17+.20*(.52-q)), R.uniform(.04, .095), col=R.choice(('#C7A634', '#A88A2C', '#D9C25A', '#8C7A2A')), flat=.5, fuzz=.5)
    moss(mb, R, (0, 0, .13), .22, col='#1E1A14', flat=.2, fuzz=.0)
    for _ in range(L3(46, 20, 5)): a = R.uniform(0, 6.28); q = R.uniform(.7, 1.1); blade(mb, R, (math.cos(a)*q, math.sin(a)*q, 0), R.uniform(.14, .42), L3(.018, .032, .07), R.uniform(.5, 1.2), a, R.choice((0, 1, 2)), .7)
    return mb, [((-.6, -.6, -.3), (.6, .6, .12))]
TAR = '#4A4243'
def tar_hull(mb, R, L, B, k, g, n=8, hole=None, col=TAR, posts=True, cols=None, rim=1.):
    """Scafo nero di pece a fasciame sovrapposto: ogni corso copre quello sotto con un labbro. hole(x, y, z) toglie i corsi dove c'e' un'apertura. Restituisce f(u, v) come hull."""
    def f(u, v): t = 2*u-1; a = math.pi*(1+v); c, s_ = math.cos(a), math.sin(a); return Vector((L*t, B(t)*(1 if c > 0 else -1)*abs(c)**.75, g(t)-(g(t)-k(t))*abs(s_)**.85))
    out = lambda u, v, d: (lambda p, q: p+(p-q).normalized()*d)(f(u, v), Vector((L*(2*u-1), 0, g(2*u-1)+.3)))
    N = L3(34, 20, 11); n = L3(n, n, 5)
    for sg in (0, 1):
        for q in range(n):
            va, vb = (.5+.5*q/n, .5+.5*(q+1)/n) if sg else (.5-.5*q/n, .5-.5*(q+1)/n); w0 = R.random(); sh = R.uniform(.82, 1.15)
            for i in range(N):
                u0, u1 = .001+.998*i/N, .001+.998*(i+1)/N; m = f((u0+u1)/2, (va+vb)/2)
                if hole and hole(m.x, m.y, m.z): continue
                j0, j1 = (.012*math.sin(e*31+q*2.3) for e in (u0, u1)); P4 = [out(u0, va, .125+j0), out(u1, va, .125+j1), out(u1, vb, .012+j1), out(u0, vb, .012+j0)]; lo = [out(u0, va, -.02), out(u1, va, -.02)]
                U = [uv(W_PAINT[1], tri_wave(w0+e*3.2), h) for e, h in ((u0, .1), (u1, .1), (u1, .9), (u0, .9))]; F_ = [(0, 1, 2, 3), (4, 5, 1, 0)]; F_ = F_ if not sg else [z[::-1] for z in F_]
                with tint(mb, cols[q % len(cols)] if cols else col): mb.add(P4+lo, [z[::-1] for z in F_] if False else F_, U+U[:2], [1.0*sh, 1.0*sh, .78*sh, .78*sh, .22, .22], smooth=False)
    with tint(mb, col):
        for v in (.0, 1.): P_ = [f(.01+.98*i/L3(16, 10, 6), v)+Vector((0, 0, .02)) for i in range(L3(17, 11, 7))]; [log(mb, R, p, q+(q-p)*(.12 if rim < 1 else 0), .12*rim, .12*rim, wob=.05*rim, seg=1, ends=(0, 0)) for p, q in zip(P_, P_[1:])]
        P_ = [f(.005+.99*i/L3(18, 11, 7), .5)-Vector((0, 0, .05)) for i in range(L3(19, 12, 8))]; [log(mb, R, p, q, .13*rim, wob=.05*rim, seg=1, ends=(0, 0)) for p, q in zip(P_, P_[1:])]
        for sg in ((0, 1) if posts else ()):                                                       # dritti di prua e di poppa: seguono la chiglia e salgono oltre il bordo
            e = lambda q: abs(sg-q); P_ = [f(e(q), .5)-Vector((0, 0, .04)) for q in (.12, .06, .02, .002)]; d = (1 if sg else -1); t_ = f(e(.001), 0); P_ += [Vector((d*(L+.10), 0, t_.z-.05)), Vector((d*(L+(.20 if sg else .34)), 0, t_.z+(.65 if sg else .95)))]; W_ = (.13, .16, .18, .19, .18, .13); [log(mb, R, p, q, a, b, wob=.04, seg=1, ends=(0, 1)) for p, q, a, b in zip(P_, P_[1:], W_, W_[1:])]
            wrap(mb, d*(L+.12), 0, t_.z+.02, .21, 4)
    return f
def tarp(mb, R, f, B, h=.95, ropes=(.16, .30, .46, .62, .78), patches=(), col='#4C4546'):
    """Telo incatramato gonfio da un bordo all'altro, con pieghe, toppe chiare e corde che scendono fin sotto lo scafo."""
    c_ = lambda u, v, e=0: (lambda p, q: Vector((p.x, lerp(p.y, q.y, v), lerp(p.z, q.z, v)+.06+e+h*max(0, 1-(2*v-1)**2)**.75*max(0, 1-abs(2*u-1)**3.2)**.6+.035*math.sin(v*19+u*3)*math.sin(math.pi*v)+.03*math.sin(u*37)*math.sin(math.pi*v))))(f(u, 0), f(u, 1))
    with tint(mb, col): sheet(mb, lambda u, v: c_(lerp(.005, .995, u), v), L3(40, 22, 10), L3(20, 12, 6), W_PAINT[1], lambda u, v: .80+.35*abs(math.sin(v*19/2+u*1.5)), lambda u, v: (tri_wave(v*3), tri_wave(u*5)))
    if C.lod < 2:
        for u in ropes:
            w = R.uniform(-.015, .015)
            for d in (0, .010)[:L3(2, 1, 1)]: cord(mb, [c_(u+w*q/12+d, q/12, .045) for q in range(13)], .034)
            for a, b in ((0, .42), (1, .58)): cord(mb, [(lambda p: p+(p-Vector((p.x, 0, f(u, 0).z+.3))).normalized()*.13)(f(u+w*(a > .5), lerp(a, b, q/7))) for q in range(8)], .034) if not (a == 0 and .40 < u < .74) else None
        for u, v, a, b, c in patches:
            n = 4
            with tint(mb, c): sheet(mb, lambda s_, t: c_(u+a*(s_-.5), v+b*(t-.5), .05), n, n, CANVAS if 'CANVAS' in globals() else PLASTER, 1., lambda s_, t: (.2+.5*s_, .2+.5*t))
def marsh_boat_house(R):
    """La barca-bottega del concept: grande scafo nero di pece alzato su pali, telo legato, laboratorio aperto nel fianco e camino di coccio."""
    mb = MB(); F = 1.2; L = 5.1; x0, x1 = -1.75, 1.95; zb, zt = F+.72, F+2.95
    B = lambda t: 2.25*max(0, 1-abs(t)**2.5)**.66+.05; k = lambda t: F+.22+(4.3 if t < 0 else 2.7)*abs(t)**3.3; g = lambda t: F+3.35+(2.5 if t < 0 else 1.2)*abs(t)**2.1
    px0, px1, py0, py1 = -3.4, 3.6, -3.3, 2.2; xs, ys = (-3.1, -1.05, 1.05, 3.3), (-3.0, -.4, 1.9); legs(mb, R, xs, ys, F, .16); slab(mb, R, px0, px1, py0, py1, F)
    f = tar_hull(mb, R, L, B, k, g, 9, lambda x, y, z: y < 0 and x0 < x < x1 and zb < z < zt)
    tarp(mb, R, f, B, 1.05, patches=((.30, .30, .085, .20, '#A89680'), (.27, .52, .06, .16, '#8E7F70'), (.70, .26, .07, .18, '#B7A58C')))
    yb = -.25; ye = lambda z: -B(0)*(1-((g(0)-z)/(g(0)-k(0)))**(2/.85))**.375                      # y del fianco alla quota z, a mezza nave
    with tint(mb, '#D2B888'): quad(mb, [(x0, yb, zb), (x1, yb, zb), (x1, yb, zt+.1), (x0, yb, zt+.1)], PLASTER, 1.)
    Z_ = [lerp(zb, zt, i/6) for i in range(7)]
    with tint(mb, '#7A6A58'):
        for x, s_ in ((x0, 1), (x1, -1)):
            for a, b in zip(Z_, Z_[1:]): p = [(x, yb, a), (x, ye(a)-.02, a), (x, ye(b)-.02, b), (x, yb, b)]; quad(mb, p if s_ < 0 else p[::-1], W_NAT[1], .8)
        quad(mb, [(x0, ye(zt)-.05, zt), (x1, ye(zt)-.05, zt), (x1, yb, zt), (x0, yb, zt)][::-1], W_NAT[1], .45)
    planks_y(mb, R, x0-.02, x1+.02, ye(zb)-.22, yb, zb+.03)
    with tint(mb, '#7C5F44'):
        for x in (x0, x1): [log(mb, R, (x, ye(a)-.10, a), (x, ye(b)-.10, b), .11, wob=.05, seg=1) for a, b in zip(Z_[::2], Z_[2::2])]
        log(mb, R, (x0-.2, ye(zt)-.10, zt), (x1+.2, ye(zt)-.10, zt), .13, wob=.1); log(mb, R, (x0-.15, ye(zb)-.24, zb-.05), (x1+.15, ye(zb)-.24, zb-.05), .11, wob=.1)
        [beam(mb, R, (x, zb), (x, zt), .14, .14) for x in ()]
    with put(mb, 1.15, yb-.03, zb+.03): door(mb, R, .88, 1.80, arch=False, col=AQUA, stones=False, step=False)
    with put(mb, .10, yb-.05, zb+.95): win(mb, R, .62, .66, lit=True, shutters=AQUA, frame=GREY_)
    with put(mb, -1.05, yb-.03, zb):                                                                # banco da lavoro e mensole con attrezzi
        with tint(mb, '#A27C54'): plank(mb, R, (0, -.32, .80), (1.15, .58, .07), long=0); [plank(mb, R, (x, y, .40), (.09, .09, .80), long=2) for x in (-.5, .5) for y in (-.55, -.10)]; [plank(mb, R, (0, -.12, z), (1.1, .22, .04), long=0) for z in (1.32, 1.72)]
        for x, z in ((-.35, 1.34), (.02, 1.34), (.34, 1.34), (-.2, 1.74), (.25, 1.74)):
            with put(mb, x, -.12, z, 0, 0, 0, .55): merge(mb, pot(R, .8, False)) if x != .02 else barrel(mb, R, .2, .5)
        with put(mb, .15, -.32, .84, 25): plank(mb, R, (0, 0, .03), (.5, .10, .05), long=0); log(mb, R, (-.1, .15, .03), (.3, .12, .03), .025, wob=.1)
    for i, x in enumerate((-1.5, -1.25, .55)): cord(mb, [Vector((x, ye(zt)-.12, zt)), Vector((x, ye(zt)-.12, zt-.35-.1*i))], .02); fishes(mb, R, (x-.08, ye(zt)-.12, zt-.28), (x+.08, ye(zt)-.12, zt-.28), 2, .3)
    stair(mb, R, (.6, py0+.25, F), (.6, ye(zb)-.22, zb+.03), 1.1, rails=())
    with tint(mb, BOAT2):
        for x in (-3.0, -2.2, 2.4, 3.2):
            z = k(x/L)+.2; [log(mb, R, (x, sg*1.45, F-.05), (x+.05, sg*(1.0+.18*abs(x)*.4), z+.9), .13, .11, wob=.16) for sg in (-1, 1)]; log(mb, R, (x, -.9, F+.10), (x, .9, F+.10), .13, wob=.1); log(mb, R, (x, 0, F), (x, 0, z-.1), .16, .14, wob=.1)
        for x in (-2.35, 2.5): log(mb, R, (x, -2.35, F-.05), (x+.05, -2.28, F+3.25), .13, .11, wob=.16); wrap(mb, x+.04, -2.29, F+2.95, .14, 4)
    stovepipe(mb, R, 1.55, .35, g(.3)+.6, g(.3)+2.5, .20); lantern(mb, R, x1+.35, -2.45, F+2.35); lantern(mb, R, -.35, ye(zt)-.18, zt-.22)
    rail(mb, R, (px0+.1, py0+.1, F), (-.1, py0+.1, F), .92, 2); rail(mb, R, (1.4, py0+.1, F), (px1-.1, py0+.1, F), .92, 2); hung_net(mb, R, px0+.2, -1.7, py0+.05, F+.9, 1.7, 2.)
    goods(mb, R, F+.01, (('barrel', 2.95, -2.6), ('crate', 2.2, -2.75), ('trap', -2.9, -2.7), ('basket', -1.2, -2.6), ('rope', -.55, -2.75), ('barrel', -1.75, -2.65), ('trap', 3.1, 1.6))); ladder(mb, R, (px1+.75, -1.6, -1.2), (px1+.02, -1.6, F+.8), .55)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(3.4, 4.4), R.uniform(-3., 2.4)) for _ in range(18)], 1.4)
    return mb, [((px0, py0, F-.3), (px1, py1, F)), ((-3.4, -1.6, F+1.4), (x0, 1.6, F+4.2)), ((x1, -1.7, F+1.0), (3.4, 1.7, F+4.2)), ((x0, yb, F), (x1, 2.1, F+4.4)), ((x0, ye(zb)-.2, F), (x1, yb, zb+.03)), ((x0, -2.2, zt), (x1, yb, F+4.4)), ((-L, -.7, F+3.2), (-3.4, .7, F+6.)), ((3.4, -.7, F+2.2), (L, .7, F+4.9)), ((.05, py0+.25, F-.2), (1.15, ye(zb)-.2, zb), F, zb+.03)]+leg_boxes(xs, ys, F)
def reed_bed(n, L, W):
    def go(R):
        """Canneto: ciuffi fitti al centro e radi ai bordi, tife brune e ninfee a pelo d'acqua. Base a -0,8 m."""
        mb = MB()
        for _ in range(n):
            a = R.uniform(0, 6.283); q = R.random()**.6; x, y = L*q*math.cos(a), W*q*math.sin(a); h = lerp(2.5, 1.2, q)*R.uniform(.8, 1.15)
            for _ in range(L3(13, 5, 2)): blade(mb, R, (x+R.gauss(0, .16), y+R.gauss(0, .16), -.8), (h+.8)*R.uniform(.65, 1.1), .055*L3(1, 1.8, 3.2), R.uniform(.10, .42), R.uniform(0, 6.28), R.choice((0, 2, 1, 3)), .55)
            if C.lod < 2 and R.random() < .5:
                p = Vector((x, y, -.6)); q_ = Vector((x+R.gauss(0, .12), y+R.gauss(0, .12), h*.95)); log(mb, R, p, q_, .016, .012, wob=.02, seg=1, ends=(0, 0)); d = (q_-p).normalized()
                with tint(mb, '#7A4A2C'): log(mb, R, q_-d*.34, q_-d*.06, .048, .044, wob=.02, seg=1)
        for _ in range(L3(n, n//2, 3)):                                                            # ninfee
            a = R.uniform(0, 6.283); q = R.uniform(.75, 1.25); x, y = L*q*math.cos(a)+R.gauss(0, .2), W*q*math.sin(a)+R.gauss(0, .3); r = R.uniform(.12, .26); m = L3(12, 8, 6); a0 = R.uniform(0, 6.28); rs = S_PAINT[R.choice((0, 3, 4, 7))]
            pts = [Vector((x, y, .025))]+[Vector((x+math.cos(a0+5.75*i/m)*r, y+math.sin(a0+5.75*i/m)*r, .03+R.uniform(0, .025))) for i in range(m+1)]
            with tint(mb, R.choice(('#6F9448', '#7FA352', '#5E8446', '#97A35A'))): mb.add(pts, [(0, 1+i, 2+i) for i in range(m)], [uv(rs, .5+(p.x-x)*1.5, .5+(p.y-y)*1.5) for p in pts], [.8]+[1.1]*(m+1))
            if C.lod == 0 and R.random() < .22:
                for k, (r_, z_, c) in enumerate(((.09, .05, '#E9C7CF'), (.055, .09, '#F2DEDA'))):
                    with tint(mb, c):
                        for i in range(7): t = 2*math.pi*(i+.5*k)/7; u_ = Vector((math.cos(t), math.sin(t), 0)); w_ = Vector((-u_.y, u_.x, 0)); b_ = Vector((x, y, .04)); mb.add([b_, b_+u_*r_*.6+w_*.028+Vector((0, 0, z_*.5)), b_+u_*r_+Vector((0, 0, z_)), b_+u_*r_*.6-w_*.028+Vector((0, 0, z_*.5))], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [.8, 1, 1.2, 1])
        return mb, []
    return go
def beehive_skep(R):
    """Arnia di paglia sfusa sul suo banchetto, per file e muretti."""
    mb = MB()
    with put(mb, 0, 0, .16): plank(mb, R, (0, 0, .03), (.78, .70, .06)); 
    for x in (-.26, .26):
        for y in (-.22, .22): log(mb, R, (x*1.1, y*1.1, -.12), (x, y, .17), .045, wob=.1, seg=1)
    with put(mb, 0, .02, .22): skep(mb, R, .33, .72)
    [blade(mb, R, (R.gauss(0, .30), R.gauss(0, .26), -.02), R.uniform(.08, .22), L3(.02, .04, .1), .6, R.uniform(0, 6.28), R.choice((0, 1)), .8) for _ in range(L3(26, 8, 2))]
    return mb, [((-.36, -.33, -.1), (.36, .33, .92))]
MARSH = {"marsh_house_small": marsh_house_small, "marsh_house_gable": marsh_house_gable, "marsh_house_two": marsh_house_two, "marsh_smokehouse": marsh_smokehouse, "marsh_watchtower": marsh_watchtower, "marsh_boat_house": marsh_boat_house, "marsh_pier_4": pier('a'), "marsh_pier_4_b": pier('b'), "marsh_pier_end": pier('end'), "marsh_catwalk_6": marsh_catwalk, "marsh_reed_boat": marsh_reed_boat, "marsh_net_rack": marsh_net_rack, "marsh_fish_rack": marsh_fish_rack, "marsh_laundry": marsh_laundry, "marsh_fish_traps": marsh_traps, "marsh_reed_bed": reed_bed(26, 1.9, 1.1), "marsh_reed_bed_b": reed_bed(14, 1.0, .9), "stairs_worn_curve": stairs_curve(1), "stairs_worn_curve_m": stairs_curve(-1), "beehive_skep": beehive_skep}
