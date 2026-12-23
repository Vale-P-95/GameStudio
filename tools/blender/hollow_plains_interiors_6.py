"""Case 9-16 di Hollow Plains, prima parte (D-055, zero crediti), dai concept hollow-plains-interni-15, 16 e 18: casa nella collina, casa a due torri,
casa a capanna e casa a gradoni. Sono nel villaggio svuotato: tavole apparecchiate, giochi per terra, lavori lasciati a meta'."""
# ---------- pezzi comuni
def oval_at(rm, X, Y, cx=0., cy=0.):
    """Posa contro un muro ellittico: at(pezzo, gradi, distanza dal muro). Ritorna anche punto(gradi, distanza) e rotazione(gradi)."""
    def pt(deg, inset=0.):
        t = math.radians(deg); n = Vector((math.cos(t)/X, math.sin(t)/Y, 0)).normalized(); return Vector((cx+X*math.cos(t), cy+Y*math.sin(t), 0))-n*inset, math.degrees(math.atan2(n.y, n.x))-90
    def at(p, deg, inset, z=0., g=None, solid=True, rz=0, sc=1.): q, r = pt(deg, inset); rm.put(p, q.x, q.y, r+rz, z, g or ('Base' if z < .3 else side(deg)), solid, sc)
    return at, pt
def side(deg): deg %= 360; return 'WallBack' if 45 <= deg < 135 else 'WallLeft' if deg < 225 and deg >= 135 else 'WallFront' if 225 <= deg < 315 else 'WallRight'
def curved_wall(rm, X, Y, h, col, spans, cx=0., cy=0., foot=.76, step=6, skirt=None, front=(0, 0)):
    """Muro ellittico intonacato, diviso nei gruppi delle quattro pareti; spans = tratti di gradi (a0, a1)."""
    for a0, a1 in spans:
        n = max(1, round((a1-a0)/step))
        for i in range(n):
            u0, u1 = lerp(a0, a1, i/n), lerp(a0, a1, (i+1)/n); g = rm.g['WallFront' if front[0] <= (u0+u1)/2 % 360 < front[1] else side((u0+u1)/2)]
            def f(u, v): t = math.radians(lerp(u0, u1, u)); c, s_ = math.cos(t), math.sin(t); k = 1-.012*n3((c*4, s_*4, v*4), 1.5)-.10*(1-v)**8*.25; return Vector((cx+X*k*c, cy+Y*k*s_, h*v))
            with tint(g, col): sheet(g, f, 3, 14, PLASTER, lambda u, v: lerp(foot, 1, min(1, v*2.4)), lambda u, v: (tri_wave(math.radians(lerp(u0, u1, u))*(X+Y)/8), v*.95), flip=True)
            p, q = f(0, 0), f(1, 0); L = (q-p).length; an = math.atan2(q.y-p.y, q.x-p.x); rm.col.append((Matrix.Translation((p.x, p.y, 0)) @ Matrix.Rotation(an, 4, 'Z'), [-.06, -.30, 0], [L+.06, 0, max(2.2, h)]))
def sprig(mb, R, P, U, N, s=1., cols=('#C9973E', '#D9AE52'), leaf='#4E7096'):
    """Spiga dipinta fra due foglioline, appena staccata dal muro: P base, U verso l'alto, N verso la stanza."""
    T = U.cross(N).normalized(); P = P+N*.006
    for i in range(4): [leaf_to(mb, R, P+U*s*(.03+.030*i), P+U*s*(.058+.030*i)+T*sx*.024*s, cols) for sx in (-1, 1)]
    leaf_to(mb, R, P+U*s*.13, P+U*s*.185, cols); [leaf_to(mb, R, P+T*sx*.052*s+U*s*.03, P+T*sx*.088*s+U*s*.085, (leaf,)) for sx in (-1, 1)]
def painted_band(mb, R, pt, z, n, s=1., **k):
    """Fregio dipinto: pt(u) = (punto, normale verso la stanza) lungo il muro."""
    for i in range(n): p, N = pt((i+.5)/n); sprig(mb, R, p+Vector((0, 0, z)), Vector((0, 0, 1)), N, s, **k)
def oval_table(mb, R, rx, ry, h, col='#9A6A40'):
    """Tavolo ovale di assi con bordo consumato e gambe grosse."""
    B = [(rx*math.cos(6.2832*i/48), ry*math.sin(6.2832*i/48)) for i in range(48)]; n = 6; y = -ry
    for i in range(n): e = 2*ry/n; tile(mb, R, clip(rect_poly(-rx, rx, y, y+e), B), R.choice((col, '#A8764A', '#8E5E38')), W_PAINT, h, bev=.012, h=.06, gap=.0025, wood=True); y += e
    [turn(mb, [(.05, 0, .7), (.065, .06, 1), (.045, .16, .8), (.062, h*.6, 1), (.05, h-.06, .8)], '#7E5232', (sx*rx*.62, sy*ry*.58, 0), W_PAINT[1], 12) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, h-.11), (rx*1.3, ry*1.1, .09), '#7E5232', bev=.015)
def p_side_table(R, r=.24, h=.46, col='#9A6A40'):
    """Tavolino tondo tornito: piano pieno col bordo, colonna, tre piedi curvi."""
    mb = MB(); turn(mb, [(r-.02, h-.045, .7), (r, h-.035, .9), (r+.004, h-.012, 1), (r-.010, h, 1), (r*.62, h+.0005, .97), (r*.60, h-.001, .84), (r*.57, h+.0005, 1), (0, h+.001, 1)], col, reg=W_PAINT[1], n=32); ring_rod(mb, (0, 0, h-.030), r+.002, .006, '#6E4630', 28)
    turn(mb, [(.030, .08, .7), (.050, .13, .9), (.028, .20, 1), (.040, h*.62, 1), (.026, h-.10, .9), (.075, h-.045, .8)], '#7E5232', reg=W_PAINT[1], n=16, sm=1); [curve_seg(mb, R, (.02*math.cos(a), .02*math.sin(a), .14), (r*.55*math.cos(a), r*.55*math.sin(a), .13), (r*.86*math.cos(a), r*.86*math.sin(a), 0), (.045, .040), '#7E5232') for a in (.4, 2.494, 4.589)]; return mb
def cushion(mb, c, w, col, tilt=0, rz=0, t=.13, h=None):
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X'); soft(mb, (0, 0, 0), (w, t, h or w*.92), col, 3.4, .05, 18, 10); mb.M = o
def p_floor_cushion(R, w=.62, col='#C9832E', deco='#E8D6A8'):
    """Cuscino da pavimento con rombo ricamato e fiocchi agli angoli."""
    mb = MB(); soft(mb, (0, 0, 0), (w, w, .17), col, 5, .03, 26, 9, dark=.55)
    for q, c in ((.30, deco), (.21, col), (.13, deco)): z = .1705+.0012*(3-round(q*10)); mb_quad(mb, [(-w*q, 0, z), (0, -w*q, z), (w*q, 0, z), (0, w*q, z)], c)
    [soft(mb, (sx*w*.44, sy*w*.44, .05), (.05, .05, .07), deco, 2, .1, 8, 6) for sx in (-1, 1) for sy in (-1, 1)]; return mb
def p_bench_seat(R, w=1.0, cu=('#6E8A3E', '#7E9A48', '#5E7E38'), throw='#A8A060', wood='#8A5A36'):
    """Panca imbottita: sedile, cuscini diritti contro il muro, coperta frangiata."""
    mb = MB(); d = .46; box(mb, R, (0, -d/2, .19), (w, d, .38), wood, bev=.016); soft(mb, (0, -d/2, .36), (w, d, .13), cu[0], 7, .02, 24, 8)
    for i, c in enumerate(cu): cushion(mb, (-w/2+w*(i+.5)/len(cu), -.13, .47), w/len(cu)*1.10, c, -16, R.uniform(-7, 7), .14, .32)
    with put(mb, w*.18, -d-.012, .485): drape(mb, w*.52, .32, throw, .34, 0, 3, .014)
    return mb
def p_roots(R, w=1.2, L=.8):
    """Radici sottili che bucano il soffitto e pendono."""
    mb = MB(); [root(mb, R, [(x, 0, .05), (x+R.uniform(-.06, .06), R.uniform(-.05, .05), -L*.4*k), (x+R.uniform(-.14, .14), R.uniform(-.10, .10), -L*k)], .026*k, .006, R.choice(('#B79A74', '#A88860', '#8E7050')), 0) for x, k in ((-w/2+w*i/7+R.uniform(-.05, .05), R.uniform(.35, 1.)) for i in range(8))]; return mb
def p_curved_counter(R, r=1.5, a0=-60, a1=20, h=.86, d=.50, col='#C99A66', front='#D9BE92', doors=('#4E8A86', '#8A5A36')):
    """Banco di cucina curvo lungo un muro tondo (centro nell'origine): piano di legno, corpo intonacato, sportelli tondi, acquaio."""
    mb = MB(); n = max(4, round((a1-a0)/9)); f = lambda q, a: (q*math.cos(math.radians(a)), q*math.sin(math.radians(a)))
    for i in range(n): u0, u1 = lerp(a0, a1, i/n), lerp(a0, a1, (i+1)/n); tile(mb, R, [f(r-d-.05, u0), f(r, u0), f(r, u1), f(r-d-.05, u1)], R.choice((col, '#B98A58', '#D2A672')), W_PAINT, h, bev=.010, h=.065, gap=.001, wood=True)
    with tint(mb, front): sheet(mb, lambda u, v: Vector((*f(r-d+.012*math.sin(v*3), lerp(a0+1, a1-1, u)), (h-.06)*v)), n*3, 8, PLASTER, lambda u, v: lerp(.68, 1, min(1, v*2.)), lambda u, v: (tri_wave(u*1.6), v), flip=True); sheet(mb, lambda u, v: Vector((*f(r-.01, lerp(a0+1, a1-1, u)), (h-.06)*v)), n*3, 4, PLASTER, .85, lambda u, v: (tri_wave(u*1.6), v), flip=False)
    for a, k in ((a0+.8, 1), (a1-.8, 0)): p, q = f(r-d, a), f(r, a); V = [(*p, 0), (*q, 0), (*q, h-.05), (*p, h-.05)]; tn = tint(mb, front); tn.__enter__(); quad(mb, V if k else V[::-1], PLASTER, .85); tn.__exit__(None, None, None)
    k = max(2, round((a1-a0)/34))
    for i in range(k):
        a = lerp(a0, a1, (i+.5)/k); x, y = f(r-d-.012, a)
        with put(mb, x, y, 0, a+90): turn_y_at(mb, (0, 0, .42), .215, .05, '#7E5232'); turn_y_at(mb, (0, -.02, .42), .180, .05, doors[i % 2]); soft(mb, (.11, -.055, .405), (.035, .035, .035), BRASS, 2, 0, 9, 6)
    a = lerp(a0, a1, .5); x, y = f(r-d*.52, a)
    with put(mb, x, y, h, a+90): box(mb, R, (0, 0, .006), (.40, .32, .022), '#8E959A', bev=.008); tn = tint(mb, '#4E5458'); tn.__enter__(); quad(mb, [(-.16, -.12, .0185), (.16, -.12, .0185), (.16, .12, .0185), (-.16, .12, .0185)], PLASTER, .7); tn.__exit__(None, None, None); tube(mb, [(0, .15, .02), (0, .15, .20), (0, .06, .24), (0, .02, .19)], .013, .011, BRASS, 8, PLASTER)
    return mb
# ---------- casa nella collina
def house_hill(R):
    rm = Room('house_hill'); X, Y, h0, H = 3.8, 2.55, 1.05, 2.95; b = rm.g['Base']; B = [(X*math.cos(6.2832*i/40), Y*math.sin(6.2832*i/40)) for i in range(40)]; at, pt = oval_at(rm, X, Y); wood, teal = '#7A4A2E', '#3E7E86'; rm.box((-X-.3, -Y-.3, -.3), (X+.3, Y+.3, 0))
    fl_hex(b, R, B, .235, ('#B8593A', '#C4683F', '#A84E34', '#CC7A48', '#B4603C', '#BE8A4E')); rim(rm, R, B, wood, '#B8A488', .22); cream = '#E6CE9C'; curved_wall(rm, X, Y, h0, cream, ((0, 360),), foot=.70)
    P = lambda a, v: (lambda t, q: Vector((X*math.cos(t)*math.cos(q)**.72, Y*math.sin(t)*math.cos(q)**.72, h0+(H-h0)*math.sin(q))))(math.radians(a), min(v, .995)*math.pi/2)
    for i in range(12):                                                                              # volta di intonaco che nasce dal muro
        a0, a1 = 30*i, 30*i+30; g = rm.g[side(a0+15) if 30 <= a0 < 210 else 'Ceiling']
        with tint(g, cream): sheet(g, lambda u, v: (lambda q: q*(1-.008*n3((q.x*1.3, q.y*1.3, q.z*1.3), 1.5)))(P(lerp(a0, a1, u), v)), 6, 14, PLASTER, lambda u, v: lerp(.98, .84, v)*(.95+.10*n3((3*math.cos(math.radians(lerp(a0, a1, u))), 3*math.sin(math.radians(lerp(a0, a1, u))), v*6), 1.)), lambda u, v: (tri_wave((i+u)*.55), .05+.9*v), flip=True)
    for a, k in ((18, .98), (52, .98), (90, .98), (133, .98), (200, .98), (270, .98), (342, .98)):  # costole curve di radice
        g = rm.g[side(a) if 30 <= a < 210 else 'Ceiling']; Q = [P(a, v)*.985-Vector((0, 0, .02)) for v in (.02, .16, .32, .5, .68, .84, k)]; root(g, R, [tuple(q) for q in Q], .105, .070, R.choice(('#6E4630', '#7A4E34', '#64402C')), 0)
    zf = h0+.03                                                                                     # fregio dipinto sull'imposta della volta
    for i in range(120):
        a0, a1 = 3*i, 3*i+3
        if any(abs((a0+1.5-c+180) % 360-180) < w_ for c, w_ in ((40, 21), (163, 21), (66, 9), (17, 8.5), (92, 13))): continue
        g = rm.g[side(a0+1.5)]; p, q = pt(a0, .035)[0], pt(a1, .035)[0]
        for z in (zf-.035, zf+.235): seg(g, R, p+Vector((0, 0, z)), q+Vector((0, 0, z)), (.016, .022), '#A8553A', .003)
        t = math.radians(a0+1.5); N = Vector((-math.cos(t)/X, -math.sin(t)/Y, 0)).normalized(); i % 2 or sprig(g, R, pt(a0+1.5, .045)[0]+Vector((0, 0, zf)), Vector((0, 0, 1)), N, 1.05, leaf='#4E8A86')
    top = rm.g['Ceiling']; turn(top, [(0, H-.16, .7), (.16, H-.15, .9), (.24, H-.09, 1), (.26, H+.01, .8), (0, H+.02, .5)], '#6E4630', reg=W_PAINT[1], n=22, wob=.05)         # nodo di radice in cima alla volta
    for a, z, s_ in ((66, 1.02, .62), (17, 1.02, .66)):                                              # finestre
        q, r_ = pt(a, .13)
        with put(rm.g[side(a)], q.x, q.y, 0, r_): m = rm.g[side(a)]; window_in(m, R, 0, z, s_, .78, wood, sill='#A8764A', muntins=(1, 2)); plant(m, R, .12, -.16, z+.02, .42)
    q, r_ = pt(40, .20); m = rm.g[side(40)]                                                           # porta tonda
    with put(m, q.x, q.y, 0, r_):
        r = .93; z = r+.03; n = 26; [box(m, R, ((r+.07)*math.cos(a), -.05, z+(r+.07)*math.sin(a)), (.17, .24, 6.2832*(r+.09)/n), R.choice(('#8A5636', '#7A4A2E')), 2, Matrix.Rotation(-a, 4, 'Y'), .02) for a in (6.2832*i/n for i in range(n))]
        for i in range(9): x0, x1 = lerp(-r, r, i/9), lerp(-r, r, (i+1)/9); xm = (x0+x1)/2; H_ = math.sqrt(max(.03, r*r-xm*xm))*.99; box(m, R, (xm, -.02, z), (x1-x0-.005, .06, 2*H_), R.choice((teal, '#46888E', '#387478')), 2, bev=.010)
        for dz in (-.48, .48): w_ = 2*math.sqrt(r*r-dz*dz)-.16; box(m, R, (-.05, -.062, z+dz), (w_*.86, .020, .085), IRONC, bev=.006); [soft(m, (-w_*.38+w_*.19*i, -.075, z+dz-.016), (.036, .024, .036), '#6A6866', 2, 0, 8, 5) for i in range(5)]
        ring_rod(m, (.30, -.085, z-.06), .095, .014, IRONC, 22, 'y'); soft(m, (.30, -.07, z+.02), (.06, .04, .06), IRONC, 2, 0, 9, 6)
    at(p_small_fireplace(R, 1.35, '#A89A8C'), 92, .16); m = MB(); kettle(m, R, -.05, 0, .02, '#4E4A48'); candle(m, R, .42, 0, 0, .16); candle(m, R, .55, .03, 0, .11); jar(m, -.45, 0, 0, '#B8693E', .20, .07, .6); at(m, 92, .42, 1.135, 'WallBack', False)
    with tint(b, '#8E8478'): [boulder(b, R, (pt(92, .82)[0].x-.62+.21*i, pt(92, .86+.05*(i % 2))[0].y, .02), (.13, .10, .09), .15) for i in range(7)]
    at(p_bench_seat(R, .98), 122, .10, rz=-4); at(p_bench_seat(R, .78, ('#6E8A3E', '#7E9A48'), '#B8AE72'), 66, .08, rz=4)
    q, r_ = pt(163, .10); g = rm.g['WallLeft']                                                       # alcova tonda
    with put(g, q.x, q.y, 0, r_):
        r = 1.0; z = 1.12; n = 26; [box(g, R, ((r+.06)*math.cos(a), -.05, z+(r+.06)*math.sin(a)), (.15, .22, 6.2832*(r+.08)/n), R.choice(('#8A5636', '#7A4A2E')), 2, Matrix.Rotation(-a, 4, 'Y'), .02) for a in (6.2832*i/n for i in range(n)) if z+r*math.sin(a) > .30]
        tn = tint(g, '#6E4E38'); tn.__enter__(); V = [(0, .02, z)]+[(r*math.cos(6.2832*i/30), .02, max(.05, z+r*math.sin(6.2832*i/30))) for i in range(30)]; g.add(V, [(0, 1+i, 1+(i+1) % 30) for i in range(30)], [uv(PLASTER, .5+.4*x, .3+.3*zz) for x, _, zz in V], [.55]+[.9]*30, smooth=False); tn.__exit__(None, None, None)
        [curtain(g, s_*.60, z+.80, .62, 1.25, c, s_, -.15) for s_, c in ((-1, '#C98A3E'), (1, '#4E8A86'))]
    m = MB(); rx, ry = .82, 1.12                                                                     # letto tondo a tinozza
    for i in range(22): a = 6.2832*(i+.5)/22; box(m, R, (rx*math.cos(a), ry*math.sin(a), .20), (.06, .30, .40), R.choice(('#9A6A40', '#8A5A36', '#A8764A')), 2, Matrix.Rotation(math.atan2(math.sin(a)*rx, math.cos(a)*ry), 4, 'Z'), .012)
    [turn(m, [(.99, z_-.025, .8), (1.045, z_-.025, .9), (1.045, z_+.025, 1), (.99, z_+.025, .9)], '#6A5A4A', n=32) if False else tube(m, [((rx+.045)*math.cos(6.2832*i/24), (ry+.045)*math.sin(6.2832*i/24), z_) for i in range(25)], .016, col=IRONC, n=6, reg=PLASTER) for z_ in (.10, .30)]
    soft(m, (0, 0, .24), (2*rx*.97, 2*ry*.97, .28), '#EFE2C6', 2.3, .02, 30, 10); o = getattr(m, 'cls', None); m.cls = CLOTH_; C_ = [[hx(c) for c in q_] for q_ in (('#4E8A86', '#E6D8B4', '#C98A4A'), ('#E6D8B4', '#6E9A8E', '#D9C08A'), ('#B8683E', '#4E8A86', '#E6D8B4'))]
    def cov(u, v):
        x, y = lerp(-1.16, 1.16, u), lerp(-1.18, .30, v); q_ = math.hypot(x, y); e = max(0, q_-.97); k = min(1, .93/max(q_, .01)); return Vector((x*k*rx, y*k*ry, .572+.012*math.sin(u*11)*math.sin(v*9)-.16*e-.05*min(q_, 1.)**4))
    t0 = getattr(m, 't', None); m.t = None
    for i in range(7):
        for j in range(5): cc = C_[j % 3][(i+j) % 3]; [sheet(m, lambda u, v: cov((i+u)/7, (j+v)/5), 4, 4, PLASTER, lambda u, v: tuple(k*(.74 if u in (0, 1) or v in (0, 1) else .98) for k in cc), lambda u, v: (.2+.2*u, .2+.2*v), flip=fl) for fl in (False, True)]
    m.t = t0; m.cls = o; [cushion(m, (x, .66, .50), .44, c, -34, r_, .15) for x, c, r_ in ((-.34, '#F0E6D0', 8), (.30, '#F0E6D0', -6), (.02, '#3E7E86', 0))]; cushion(m, (.34, .42, .52), .32, '#C9683E', -40, 14, .13)
    rm.put(m, -2.42, .18, 72)
    m = MB(); box(m, R, (0, 0, .25), (.42, .40, .50), '#8A5A36', bev=.014); box(m, R, (0, 0, .515), (.48, .46, .04), '#A8764A', bev=.012); candle(m, R, -.06, .04, .535, .13); book(m, R, .08, -.08, .535, '#A8432F', (.18, .14, .04), 12); rm.put(m, -2.62, -1.12, 20)
    m = MB(); oval_table(m, R, .92, .60, .62)                                                         # cena interrotta
    h = .62; [plate(m, R, x, y, h, .115, c, f) for x, y, c, f in ((-.55, -.18, '#D9CDB4', 'stew'), (.05, -.38, '#C9A878', 'cheese'), (.58, -.08, '#D9CDB4', 'bones'), (.12, .34, '#C9A878', 'stew'), (-.40, .28, '#D9CDB4', 'bones'))]; candle(m, R, 0, .02, h, .18); jug(m, R, .32, .18, h, '#8A7A66', .28, 40); loaf(m, R, -.18, -.02, h, .24, 25); [cup(m, x, y, h, c, 1.1) for x, y, c in ((-.68, .06, '#8E5A3A'), (.26, -.30, '#5E7F86'), (.66, .16, '#8E5A3A'))]; crumbs(m, R, .1, -.15, h, .5, .3, 40); spoon(m, R, -.30, -.30, h, 40)
    rm.put(m, .55, -.42, 6)
    for x, y in ((-.52, -.12), (.62, .38), (1.78, -.22), (.30, -1.30)): rm.put(p_stool(R, .185, .42, R.choice(('#9A6A40', '#8A5A36'))), x, y, R.uniform(0, 90))
    m = p_stool(R, .185, .42, '#A8764A'); f_ = MB(); o = f_.M.copy(); f_.M = Matrix.Translation((0, 0, .19)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation((0, 0, -.2)); merge(f_, m, 0, 0, 0); f_.M = o; rm.put(f_, -.72, -1.42, 35)
    rm.put(p_rug_oval(R, 1.62, 1.12, ('#C4683F', '#E2CC9A', '#6E8A4A', '#A84E34', '#D9A860')), .52, -.42, 6, .004, solid=False); rm.put(p_rug_round(R, .46, ('#A84E34', '#E2CC9A', '#6E8A4A')), 2.40, .30, 0, .005, solid=False)
    m = MB(); toy_horse(m, R, 0, 0, 0, 1.25, -30, '#C0905A'); rm.put(m, 1.45, -1.62, 0, .012, solid=False); m = MB(); spoon(m, R, 0, 0, .012, 30, '#9A9C9C'); m2 = MB(); soft(m2, (0, 0, .012), (.12, .12, .05), '#D9A24A', 2, .1, 10, 6); rm.put(m, -.25, -1.78, 0, 0, solid=False); rm.put(m2, .62, -1.85, 0, 0, solid=False)
    m = p_curved_counter(R, 1.62, -52, 24); rm.put(m, 1.86, -.02, 0, 0, 'Base', False)
    for a in range(-48, 24, 12): t = math.radians(a); x, y = 1.86+1.38*math.cos(t), -.02+1.38*math.sin(t); rm.box((x-.22, y-.18, 0), (x+.22, y+.18, .88))
    m = MB(); veg(m, R, 1.30, .28, .865, 6); herb_pile(m, R, 1.36, -.30, .865, 10); jar(m, 1.10, .56, .865, '#C98A4A', .18, .07); [bowl(m, x, y, .865, .11, c) for x, y, c in ((1.22, -.62, '#8E5A3A'), (.98, -.96, '#5E7F86'))]; rm.put(m, 1.86, -.02, 0, 0, 'Base', False)
    for a, z in ((2, 1.42), (-14, 1.42)):
        q, r_ = pt(a, .20); gg = rm.g['WallRight']
        with put(gg, q.x, q.y, z, r_): merge(gg, p_shelf(R, .72, 2, .20, .30, '#8A5A36', fill_pots(('#B8693E', '#5E7F86', '#C9A05A'))), 0, 0, 0)
    at(p_shelf(R, .85, 1, .20, .3, '#8A5A36', fill_pots(('#B8693E', '#8E5A3A', '#C9A05A'))), 122, .26, 1.42, 'WallBack', False)
    for a, z in ((116, 1.30), (128, 1.30), (76, 1.75), (108, 1.85)): m = MB(); bunch(m, R, 0, 0, 0, R.choice(('#8A9A4A', '#A8894A', '#7E9A5A')), .36, .12); at(m, a, .30, z, 'WallBack', False)
    at(p_basket(R, .20, .24, 'straw'), 330, .55); at(p_logs(R, .55, 3), 52, .55, rz=0) if False else at(p_logs(R, .55, 2), 78.5, .42, rz=10); m = MB(); folded(m, R, 0, 0, 0, .34, .28, 2); rm.put(m, -1.35, -1.15, 30, 0, solid=False); at(p_basket(R, .22, .26, 'straw'), 212, .30); at(p_trunk(R, .80, .46, .48, '#4E8A86', IRONC, BRASS), 262, .36, rz=0)
    for x, y, d_, k in ((.45, -.35, .82, 0), (1.62, .55, .62, 1)): m = p_hanging_lantern(R, d_); m.hung = True; rm.put(m, x, y, 0, h0+(H-h0)*math.sin(math.acos(min(.98, (math.hypot(x/X, y/Y))**1.39)))-.02, 'Ceiling', False)
    m = p_wall_lantern(R); at(m, 25.5, .14, 1.55, None, False)
    rm.light('omni', (pt(92, 1.25)[0].x, pt(92, 1.25)[0].y, .55), '#FF8A3A', 1.7, 4.0, True); rm.light('omni', (.45, -.35, 1.75), '#FFB45E', 1.05, 4.2); rm.light('omni', (1.62, .55, 1.80), '#FFB45E', .75, 3.6); rm.light('omni', (-2.5, -1.0, .95), '#FFB45E', 1.0, 3.0); rm.light('omni', (3.0, .55, 1.45), '#FFB45E', .9, 2.8)
    q = pt(40, .42)[0]; rm.exits += [dict(to='outside', at=[q.x, 0, -q.y])]; q = pt(40, 1.05)[0]; rm.info = dict(size=[2*X, 2*Y, H], spawn=[q.x, .05, -q.y], cam='corner', sky=1.8); return rm
# ---------- casa a due torri
def p_hanging_hood(R, zr=4.1, z0=1.30, r=.74, col='#C06A3A'):
    """Cappa di rame a cono appesa a catene sopra il focolare, con canna fino al colmo."""
    mb = MB(); turn(mb, [(r-.03, z0-.05, .7), (r+.02, z0-.05, .9), (r+.03, z0+.02, 1), (r-.02, z0+.05, .95), (r*.60, z0+.42, 1), (r*.30, z0+.86, 1), (.13, z0+1.02, 1), (.11, z0+1.06, .9), (.115, zr, 1)], col, reg=PLASTER, n=36, sm=2)
    turn(mb, [(r-.05, z0-.04, .5), (r*.58, z0+.40, .4), (.12, z0+.98, .3)][::-1], '#6E3E28', reg=PLASTER, n=36); [ring_rod(mb, (0, 0, z), q, .014, '#8E4A28', 30) for z, q in ((z0+.03, r+.025), (z0+.44, r*.60), (z0+1.05, .135), (z0+1.7, .125))]
    for i in range(16): a = 6.2832*i/16; soft(mb, (.985*r*math.cos(a), .985*r*math.sin(a), z0+.055), (.035, .035, .030), '#E09A62', 2, 0, 7, 5)
    for i in range(3): a = 2.094*i+.5; chain(mb, [((r-.02)*math.cos(a), (r-.02)*math.sin(a), z0+.04), (.42*math.cos(a), .42*math.sin(a), zr-.75)], .040)
    return mb
def p_round_hearth(R, r=.66, h=.34):
    """Focolare tondo al centro della stanza: due giri di pietra, brace viva, paiolo e ciocchi."""
    mb = MB(); cs = ('#B8AC98', '#A89C8A', '#C6BAA4', '#9A8E7E')
    for j in range(2):
        n = 13
        for i in range(n): a0, a1 = 6.2832*(i+.5*j)/n, 6.2832*(i+1+.5*j)/n; tile(mb, R, [(q*math.cos(a), q*math.sin(a)) for q, a in ((r-.21, a1), (r-.21, a0), (r, a0), (r+.015, (a0+a1)/2), (r, a1))], R.choice(cs), S_PAINT, h*(j+1)/2, bev=.030, h=h/2, gap=.004)
    with put(mb, 0, 0, h-.12): turn(mb, [(r-.17, -.02, .5), (r*.4, .02, .7), (0, .04, .8)][::-1], '#5A4A40', reg=PLASTER, n=20); [log(mb, R, (.32*math.cos(a), .32*math.sin(a), .03), (-.10*math.cos(a), -.10*math.sin(a), .15), .042, wob=.15, seg=2) for a in (.2, 1.5, 2.7, 3.9, 5.2)]; embers(mb, R, .72, .72, 40, .065, .85); flame(mb, R, .50, .50, 6)
    return mb
def p_upright_loom(R, w=1.35, h=1.95):
    """Telaio verticale: ordito teso dai pesi, tappeto a spighe a meta', pettine appoggiato."""
    mb = MB(); c = '#8A5A36'
    for s_ in (-1, 1): seg(mb, R, (s_*w/2, -.50, 0), (s_*w/2, -.08, h), (.09, .10), c, .016); seg(mb, R, (s_*w/2, -.04, 0), (s_*w/2, -.10, h*.92), (.07, .07), '#7A4A2E', .014)
    y = lambda z: -.50+.42*z/h; rod(mb, (-w/2-.12, y(h-.05), h-.03), (w/2+.12, y(h-.05), h-.03), .052, '#9A6A40', reg=W_PAINT[1], n=14); rod(mb, (-w/2-.05, y(.42)-.06, .42), (w/2+.05, y(.42)-.06, .42), .034, '#9A6A40', reg=W_PAINT[1])
    for z in (1.02, 1.28): rod(mb, (-w/2-.08, y(z)-.10, z), (w/2+.08, y(z)-.10, z), .017, '#B98A58', reg=W_PAINT[1])
    n = 44
    for i in range(n): x = -w/2+.12+(w-.24)*i/(n-1); rod(mb, (x, y(h)-.055, h-.02), (x, y(.42)-.095, .20), .0035, '#EFE4C8', n=4)
    [soft(mb, (-w/2+.16+(w-.32)*i/10, y(.3)-.10, .10), (.055, .055, .10), '#B07A52', 2, .05, 9, 7) for i in range(11)]
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; W = w-.22; f = lambda u, v: Vector((W*(u-.5), y(lerp(.52, 1.10, v))-.108, lerp(.52, 1.10, v)))
    with tint(mb, '#5578A8'): [sheet(mb, f, 10, 10, PLASTER, 1., lambda u, v: (u*.9, v*.8), flip=fl) for fl in (False, True)]
    N = Vector((0, -1, .2)).normalized(); U = Vector((0, .21, .97)).normalized(); [sprig(mb, R, f((i+.5)/6, .10+.42*j)+N*.004, U, N, 1.05, leaf='#D9C48A') for i in range(6) for j in range(2)]
    [mb_quad(mb, [tuple(f(0, a)+N*.006), tuple(f(1, a)+N*.006), tuple(f(1, a+.035)+N*.006), tuple(f(0, a+.035)+N*.006)], '#D9B25E') for a in (.03, .47, .92)]; mb.cls = o; return mb
def p_clay_oven(R, r=.52, col='#B9623E'):
    """Forno di terracotta a cupola da appoggiare su un banco: bocca ad arco, brace, canna."""
    mb = MB(); turn(mb, [(r, 0, .7), (r*1.02, .10, .9), (r*.95, .34, 1), (r*.72, .58, 1), (r*.36, .74, 1), (.10, .79, .9), (.09, 1.45, 1), (0, 1.45, .8)], col, reg=PLASTER, n=36, sm=2, wob=.015)
    with put(mb, 0, -r+.05, 0):
        q = .22; k = 11; [box(mb, R, ((q+.045)*math.cos(a), -.06, .06+(q+.045)*math.sin(a)), (.09, .16, 3.1416*(q+.045)/k), R.choice(('#C9784E', '#A8553A')), 2, Matrix.Rotation(-a, 4, 'Y'), .010) for a in (math.pi*(i+.5)/k for i in range(k))]
        m = 14; V = [(0, -.066, .06)]+[(q*math.cos(math.pi*i/m), -.066, .05+q*math.sin(math.pi*i/m)) for i in range(m+1)]
        with tint(mb, '#3E2A22'): mb.add(V, [(0, 1+i, 2+i) for i in range(m)], [uv(PLASTER, .4+x, .3+z) for x, _, z in V], [.35]+[.7]*(m+1), smooth=False)
        box(mb, R, (0, -.13, .02), (.62, .24, .05), '#A8553A', bev=.012)
        with put(mb, 0, -.09, .045): embers(mb, R, .34, .10, 20, .045, .9); flame(mb, R, .20, .20, 4)
    return mb
def yarn_basket(R, r=.24, cs=('#3E5E86', '#C9973E', '#A8432F', '#E6D8B8', '#6E8A9A')):
    mb = p_basket(R, r, r*.95); [soft(mb, (r*.55*math.cos(1.26*i), r*.55*math.sin(1.26*i), r*.62), (r*.72, r*.72, r*.68), c, 2, .05, 14, 9) for i, c in enumerate(cs)]; soft(mb, (0, 0, r*.95), (r*.72, r*.72, r*.68), cs[0], 2, .05, 14, 9); return mb
def half_cone_roof(rm, R, cx, cy, r, h, zr, pr, wood, back=(60, 215), boards=('#8A6238', '#96703F', '#7E5832'), n=16, over=.26, cap=True):
    """Tetto conico visto da dentro: assicelle a corsi, travetti a raggiera; pr(gradi) accorcia la falda dove incontra l'altra torre."""
    z = lambda q: lerp(h, zr, 1-q/(r+over)); P = lambda a, q, dz=0.: Vector((cx+min(q, pr(a))*math.cos(math.radians(a)), cy+min(q, pr(a))*math.sin(math.radians(a)), z(min(q, pr(a)))+dz)); K = 9
    for i in range(48):
        a0, a1 = 7.5*i, 7.5*i+7.5; g = rm.g['WallBack' if back[0] <= a0 < back[1] else 'Ceiling']
        for j in range(K):
            q0, q1 = (r+over)*(1-j/K), (r+over)*(1-(j+1)/K); c = R.choice(boards)
            if q1 >= max(pr(a0), pr(a1))-.01: continue
            with tint(g, c): V = [P(a0, q0, .10), P(a1, q0, .10), P(a1, max(q1, .02), .10), P(a0, max(q1, .02), .10)]; quad(g, V[::-1], R.choice(W_PAINT), R.uniform(.78, .98)); quad(g, [v+Vector((0, 0, .05)) for v in V], W_PAINT[0], .8)
    for i in range(n):
        a = 360*(i+.5)/n; g = rm.g['WallBack' if back[0] <= a < back[1] else 'Ceiling']; q = min(r+over, pr(a)); seg(g, R, P(a, q), P(a, .10), (.09, .12), wood, .02)
        if cap: soft(g, tuple(P(a, r*.98)-Vector((0, 0, .10))), (.13, .13, .14), '#B98A58', 5, .05, 8, 6, W_PAINT[1])
    ring = [P(360*i/36, r*.50, -.03) for i in range(37)]; [seg(rm.g['WallBack' if back[0] <= 10*i < back[1] else 'Ceiling'], R, ring[i], ring[i+1], (.08, .10), wood, .015) for i in range(36) if (ring[i]-ring[i+1]).length > .05]
def house_twin(R):
    rm = Room('house_twin'); r1, r2, h, wood = 2.55, 1.80, 2.30, '#7E5232'; c1, c2 = Vector((-1.72, .42, 0)), Vector((1.72, -.62, 0)); d = (c2-c1).length; ax = math.degrees(math.atan2(c2.y-c1.y, c2.x-c1.x)); b = rm.g['Base']; white = '#E8DCC0'
    x1 = (d*d+r1*r1-r2*r2)/(2*d); A1 = math.degrees(math.acos(x1/r1)); x2 = d-x1; A2 = math.degrees(math.acos(x2/r2)); u = (c2-c1)/d; n_ = Vector((-u.y, u.x, 0)); half = math.sqrt(r1*r1-x1*x1); M_ = c1+u*x1
    rm.box((c1.x-r1-.3, min(c1.y-r1, c2.y-r2)-.3, -.3), (c2.x+r2+.3, c1.y+r1+.3, 0))
    B1 = [(c1.x+r1*math.cos(math.radians(a)), c1.y+r1*math.sin(math.radians(a))) for a in (ax+A1+(360-2*A1)*i/40 for i in range(41))]; B2 = [(c2.x+r2*math.cos(math.radians(a)), c2.y+r2*math.sin(math.radians(a))) for a in (ax+180+A2+(360-2*A2)*i/30 for i in range(31))]
    clay = ('#D09A62', '#C48C56', '#DAA870'); st = ('#B8A890', '#A89880', '#C6B69C', '#9E8E7A')
    with put(b, c1.x, c1.y, 0): fl_rings(b, R, [(x-c1.x, y-c1.y) for x, y in B1], ((.0, .95, .50, clay, S_PAINT), (.95, 1.42, .55, clay, S_PAINT), (1.42, 1.62, .20, st, S_PAINT), (1.62, 2.14, .60, clay, S_PAINT), (2.14, 2.30, .18, st, S_PAINT), (2.30, r1+.1, .55, clay, S_PAINT)))
    with put(b, c2.x, c2.y, 0): fl_rings(b, R, [(x-c2.x, y-c2.y) for x, y in B2], ((0, .62, .45, clay, S_PAINT), (.62, 1.10, .48, clay, S_PAINT), (1.10, 1.26, .18, st, S_PAINT), (1.26, r2+.1, .5, clay, S_PAINT)))
    rim(rm, R, B1+B2, '#E2D2AE', '#9A9288', .24)
    for i in range(5): t = lerp(-half*.86, half*.86, (i+.5)/5); p = M_+n_*t; tile(b, R, [(p.x+u.x*a+n_.x*c, p.y+u.y*a+n_.y*c) for a, c in ((-.14, -half*.17), (.14, -half*.17), (.14, half*.17), (-.14, half*.17))], R.choice(st), S_PAINT, .016, bev=.015, h=.03)
    curved_wall(rm, r1, r1, h+.22, white, ((ax+A1, ax+360-A1),), c1.x, c1.y, skirt=None); curved_wall(rm, r2, r2, h+.24, white, ((ax+180+A2, ax+540-A2),), c2.x, c2.y, front=(180, 240))
    pr1 = lambda a: (lambda q: x1/math.cos(math.radians(q)) if abs(q) < A1+4 else 99.)((a-ax+180) % 360-180); pr2 = lambda a: (lambda q: x2/math.cos(math.radians(q)) if abs(q) < A2+4 else 99.)((a-ax) % 360-180)
    half_cone_roof(rm, R, c1.x, c1.y, r1, h, 4.35, pr1, wood, n=18); half_cone_roof(rm, R, c2.x, c2.y, r2, h, 3.75, pr2, wood, (0, 0), n=14)
    g = rm.g['Ceiling']; z0 = 2.02                                                                     # architrave e diaframma fra le due torri
    for s_ in (-1, 1): N = u*s_; p, q = M_+n_*half*1.02+N*.05, M_-n_*half*1.02+N*.05; tn = tint(g, white); tn.__enter__(); V = [p+Vector((0, 0, z0)), q+Vector((0, 0, z0)), q+Vector((0, 0, 3.6)), p+Vector((0, 0, 3.6))]; quad(g, V[::-1] if s_ > 0 else V, PLASTER, .92); tn.__exit__(None, None, None)
    seg(g, R, M_+n_*half*1.04+Vector((0, 0, z0)), M_-n_*half*1.04+Vector((0, 0, z0)), (.22, .24), wood, .03)
    for s_ in (-1, 1): p = M_+n_*s_*(half-.02); gg = rm.g['WallBack' if s_ > 0 else 'WallFront']; box(gg, R, (p.x, p.y, z0/2), (.20, .20, z0), wood, 2, Matrix.Rotation(math.radians(ax), 4, 'Z'), .03); curve_seg(gg, R, p+Vector((0, 0, z0-.55)), p-n_*s_*.06+Vector((0, 0, z0-.10)), p-n_*s_*.55+Vector((0, 0, z0-.06)), (.12, .13), '#8A5A36')
    a1, p1 = oval_at(rm, r1, r1, c1.x, c1.y); a2, p2 = oval_at(rm, r2, r2, c2.x, c2.y)
    for at_, pt_, s0, s1, n in ((a1, p1, ax+A1, ax+360-A1, 44), (a2, p2, ax+180+A2, ax+540-A2, 32)):  # fregio di spighe e fiordalisi
        for i in range(n):
            a = lerp(s0, s1, (i+.5)/n); p, r_ = pt_(a, .035); N = Vector((-math.cos(math.radians(a)), -math.sin(math.radians(a)), 0)); sprig(rm.g[side(a)], R, p+Vector((0, 0, 1.93)), Vector((0, 0, 1)), N, 1.15)
        for z in (1.90, 2.17): [seg(rm.g[side(a)], R, pt_(a, .03)[0]+Vector((0, 0, z)), pt_(a+(s1-s0)/60, .03)[0]+Vector((0, 0, z)), (.012, .018), '#C9973E', .002) for a in (lerp(s0, s1, i/60) for i in range(60))]
    # torre grande: focolare, telaio, soppalco
    rm.put(p_round_hearth(R), c1.x, c1.y, 0); m = p_hanging_hood(R, 4.2); rm.put(m, c1.x, c1.y, 0, 0, 'WallBack', False); rm.put(p_rug_oval(R, .98, .98, ('#A8763E', '#C49A5E', '#B98A4E')) if False else p_rug_round(R, 1.02, ('#B08348', '#C9A05E', '#A87A40', '#BE9252')), c1.x, c1.y, 0, .006, solid=False)
    k = MB(); kettle(k, R, 0, 0, 0, '#4A4644'); rm.put(k, c1.x-.44, c1.y-.28, 30, .345, solid=False)
    a1(p_upright_loom(R), 178, .16); q, r_ = p1(150, .06); gg = rm.g['WallLeft']
    with put(gg, q.x, q.y, 0, r_): round_window_in(gg, R, 1.42, .33, '#6E86A0')
    m = p_shelf(R, .8, 1, .20, .3, '#8A5A36', None); [bowl(m, x, -.10, .024, .07, c) for x, c in ((-.24, '#8E5A3A'), (-.06, '#C98A4A'))]; plant(m, R, .26, -.10, .024, .42); a1(m, 131, .08, 1.32, 'WallBack', False)
    m = p_bench(R, .95, .28, .42, '#9A6A40'); q, r_ = p1(182, 1.05); rm.put(m, q.x, q.y, r_); a1(yarn_basket(R, .26), 152, .36); a1(yarn_basket(R, .24, ('#A8432F', '#E6D8B8', '#D9A23A', '#C9683E', '#3E5E86')), 208, .32)
    q, _ = p1(226, .66); rm.put(p_spinning_wheel(R), q.x, q.y, 40); q, _ = p1(238, .98); m = p_stool(R, .17, .42, '#8A5A36'); rm.put(m, q.x, q.y, 0); q, _ = p1(243, .28); rm.put(yarn_basket(R, .20, ('#8E8E92', '#B8A890', '#E6D8B8', '#6E8A9A', '#D9CDB4')), q.x, q.y)
    zt = 1.62; wb = rm.g['WallBack']; s0, s1 = 42, 112; L_ = [p1(lerp(s0, s1, i/16), .03)[0] for i in range(17)]; chord = [L_[0].lerp(L_[-1], t)-(L_[8]-c1).normalized()*(.10+.30*math.sin(math.pi*t)) for t in (i/12 for i in range(13))][::-1]    # soppalco a mezza luna
    for t0, t1 in ((i/7, (i+1)/7) for i in range(7)):
        a_, b_ = L_[0], L_[-1]; dr = (b_-a_).normalized(); pp = [(v.x, v.y) for v in L_+chord]; o_ = a_+dr*((b_-a_).length*t0); o2 = a_+dr*((b_-a_).length*t1); nn = Vector((-dr.y, dr.x, 0)); box_ = [o_-nn*2, o2-nn*2, o2+nn*2, o_+nn*2]; poly = clip([(v.x, v.y) for v in box_], pp)
        if len(poly) > 2: tile(wb, R, poly, R.choice(('#A8764A', '#9A6A40', '#B58252')), W_PAINT, zt, bev=.010, h=.06, gap=.003, wood=True)
    [seg(wb, R, chord[i]+Vector((0, 0, zt-.08)), chord[i+1]+Vector((0, 0, zt-.08)), (.10, .15), wood, .02) for i in range(12)]
    for t in (.28, .72): p = L_[0].lerp(L_[-1], 1-t)-(L_[8]-c1).normalized()*.32; box(wb, R, (p.x, p.y, zt/2-.08), (.11, .11, zt-.16), wood, 2, bev=.02); rm.box((p.x-.08, p.y-.08, 0), (p.x+.08, p.y+.08, 1.6))
    m = MB(); bed(m, R, .84, 1.62, '#8A5A36', ('#C9B48A', '#3E5E86', '#E2D2A8', '#A8553A'), '#EFE4CC', head=.72, foot=.44); q, r_ = p1(76, .56); rm.put(m, q.x+.62, q.y-.18, r_-78, zt, 'WallBack', False); lt = MB(); lamp(lt, R, 0, 0, .44, 1.0); q, _ = p1(104, .30); rm.put(lt, q.x, q.y, 0, zt, 'WallBack', False); m = MB(); plant(m, R, 0, 0, 0, .45); q, _ = p1(46, .22); rm.put(m, q.x, q.y, 0, zt, 'WallBack', False)
    q, r_ = p1(121, .42); m = p_ladder(R, zt+.10, .42, .62, '#8A5A36'); rm.put(m, q.x, q.y+.05, r_-12)
    a1(p_trunk(R, .72, .44, .48, '#6E4A34', IRONC, BRASS), 50, .40); a1(yarn_basket(R, .20), 94, .40); m = p_store_rack(R, .95, 1.15, 3, 3); a1(m, 76, .14)
    m = p_curved_bench(R, 1.72, -36, 28, '#A8553A'); rm.put(m, c1.x+.0, c1.y+.0, 56, 0, 'Base', False); [rm.box((c1.x+1.45*math.cos(math.radians(a))-.2, c1.y+1.45*math.sin(math.radians(a))-.2, 0), (c1.x+1.45*math.cos(math.radians(a))+.2, c1.y+1.45*math.sin(math.radians(a))+.2, .8)) for a in range(24, 86, 12)]
    m = p_side_table(R, .24, .46, '#9A6A40'); lamp(m, R, 0, 0, .46+.42, 1.0); rm.put(m, c1.x+1.50, c1.y-1.42, 0)
    # torre piccola: cucina, culla, dondolo
    aa = 100; m = p_curved_counter(R, r2-.03, -10, 118, .84, .46, '#B98A58', '#DCC8A2', ('#8A5A36', '#8A5A36')); rm.put(m, c2.x, c2.y, 0, 0, 'Base', False); [rm.box((c2.x+(r2-.26)*math.cos(math.radians(a))-.19, c2.y+(r2-.26)*math.sin(math.radians(a))-.19, 0), (c2.x+(r2-.26)*math.cos(math.radians(a))+.19, c2.y+(r2-.26)*math.sin(math.radians(a))+.19, .86)) for a in range(-6, 118, 11)]
    a2(p_clay_oven(R, .40), 96, .44, .85, 'WallBack', False); m = MB(); q = r2-.28; [loaf(m, R, q*math.cos(math.radians(a)), q*math.sin(math.radians(a)), .85, .20, a) for a in (66, 72)]; jug(m, R, q*math.cos(.7), q*math.sin(.7), .85, '#8A4E34', .28, 20); jug(m, R, q*math.cos(.08), q*math.sin(.08), .85, '#A8553A', .24, 200); bowl(m, q*math.cos(.32), q*math.sin(.32), .85, .12, '#8E5A3A', '#E0C48E'); rm.put(m, c2.x, c2.y, 0, 0, 'Base', False)
    q, r_ = p2(18, .06); gg = rm.g['WallRight']
    with put(gg, q.x, q.y, 0, r_): round_window_in(gg, R, 1.42, .30, '#6E86A0')
    a2(p_provisions_rack(R, .95), 56, .14, 1.72, 'WallBack', False); a2(p_pan_rack(R, .75), 128, .14, 1.62, 'WallBack', False) if False else a2(p_hanging_food(R, .8, ('herb', 'herb', 'onion')), 126, .16, 1.75, 'WallBack', False)
    rm.put(p_cradle(R, '#5E7F96', '#A8764A'), c2.x-.62, c2.y-.72, 24); rm.put(p_rocking_chair(R, '#6E94A0'), c2.x+.92, c2.y-.42, 118-180); rm.put(p_bucket(R, .24, .34, '#C9DCE0'), c2.x+.35, c2.y+.52); m = p_side_table(R, .23, .46, '#9A6A40'); lamp(m, R, .02, .02, .46+.42, 1.0); rm.put(m, c2.x+.42, c2.y-1.12, 0); rm.put(p_rug_round(R, .72, ('#B08348', '#C9A05E', '#A8553A')), c2.x+.05, c2.y-.28, 0, .006, solid=False)
    q, r_ = p1(270, .05); ff = rm.g['WallFront']
    with put(ff, q.x, q.y, 0, r_): door_in(ff, R, 0, 1.0, 1.95, '#3E5E86', True, wood)
    for i, (x, y, z) in enumerate(((c1.x-1.1, c1.y+1.2, 2.45), (c1.x-.3, c1.y+1.75, 2.35), (c1.x+.5, c1.y+1.5, 2.55), (c1.x-1.6, c1.y+.3, 2.45))): m = MB(); (bunch(m, R, 0, 0, 0, ('#8A9A4A', '#A8894A')[i % 2], .42, .13) if i != 1 else braid(m, R, 0, 0, 0, '#E6D8C0', .55, .075)); rm.put(m, x, y, 0, z, 'WallBack', False)
    a1(p_wall_lantern(R), 196, .06, 1.60, None, False); a1(p_wall_lantern(R), 300, .06, 1.60, None, False); a2(p_wall_lantern(R), 268, .06, 1.60, None, False)
    rm.light('omni', (c1.x, c1.y-.62, .85), '#FF8A3A', 1.5, 4.6, True); rm.light('omni', (c1.x+.62, c1.y+.2, .85), '#FF8A3A', .9, 4.2, True); q, _ = p2(96, 1.05); rm.light('omni', (q.x, q.y, 1.15), '#FF8A3A', 1.2, 3.0, True)
    for q, z, e, rg in ((p1(104, .42)[0], 2.15, .8, 3.2), (p1(196, .42)[0], 1.55, .42, 3.0), (p1(300, .42)[0], 1.55, .42, 3.0), (p2(268, .42)[0], 1.55, .65, 3.0), (Vector((c1.x+1.50, c1.y-1.42, 0)), .95, .6, 2.4)): rm.light('omni', (q.x, q.y, z), '#FFB45E', e, rg)
    q = p1(270, .30)[0]; rm.exits += [dict(to='outside', at=[q.x, 0, -q.y])]; q = p1(270, 1.0)[0]; W, D = c2.x+r2-(c1.x-r1), 2*r1
    rm.info = dict(size=[W, D, 4.3], spawn=[q.x, .05, -q.y], cam='corner', sky=2.); return rm
# ---------- casa a capanna
def wood_bird(mb, R, c, s=1., rz=0, col='#C08A50', wing=.35):
    """Uccello intagliato appeso al filo: corpo, coda a ventaglio, ali aperte."""
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4); soft(mb, (0, 0, -.045), (.26, .095, .095), col, 2.1, .02, 16, 9, W_PAINT[1]); soft(mb, (.13, 0, -.005), (.085, .070, .070), col, 2, 0, 12, 8, W_PAINT[1]); rod(mb, (.165, 0, .028), (.215, 0, .020), .013, '#7A4A2E', .003, 7)
    for sy in (-1, 1): [seg(mb, R, (.04-.045*i, sy*.03, .012), (-.03-.080*i, sy*(.27-.050*i), .012+.17*wing), (.045, .010), R.choice((col, '#B07C46', '#CC9860')), .003) for i in range(4)]; soft(mb, (.155, sy*.030, .034), (.012, .008, .012), '#2B1D14', 2, 0, 6, 4)
    [seg(mb, R, (-.10, .012*q, .0), (-.27, .060*q, .01), (.040, .010), '#B07C46', .003) for q in (-1, 0, 1)]; mb.M = o
def p_mask(R, col='#C98A46', kind=0, s=.30):
    """Maschera di legno intagliata: fronte bombata, occhi cavi, naso, bocca."""
    mb = MB(); f = lambda u, v: (lambda x, z: Vector((x*s*.40*(1-.20*max(0, -z)**2), -s*.24*math.sqrt(max(0, 1-.86*(x*x+z*z)))+s*.05, s*.52*z)))(*(lambda a, q: (q*math.cos(a), q*math.sin(a)))(6.2832*u, v))
    with tint(mb, col): sheet(mb, f, 30, 9, W_PAINT[1], lambda u, v: lerp(1, .74, v**3), lambda u, v: (.5+.4*v*math.cos(6.2832*u), .5+.4*v*math.sin(6.2832*u)), flip=True)
    for sx in (-1, 1): soft(mb, (sx*s*.16, -s*.17, s*.06), (s*.15, s*.06, s*(.10 if kind else .07)), '#2E1C12', 2, 0, 12, 7); tube(mb, [(sx*s*.05, -s*.21, s*.17), (sx*s*.17, -s*.20, s*(.24 if kind == 1 else .20)), (sx*s*.28, -s*.12, s*.15)], s*.022, col='#8A5630', n=7, reg=W_PAINT[1])
    tube(mb, [(0, -s*.20, s*.14), (0, -s*.27, -s*.02), (0, -s*.31, -s*.09), (0, -s*.20, -s*.12)], s*.030, s*.045, '#B87A3C', 8, W_PAINT[1]); tube(mb, [(-s*.13, -s*.165, -s*(.22 if kind != 2 else .30)), (0, -s*.20, -s*(.29 if kind != 2 else .23)), (s*.13, -s*.165, -s*(.22 if kind != 2 else .30))], s*.022, col='#4A2C1C', n=7, reg=PLASTER); return mb
def p_carver_bench(R):
    """Banco dell'intagliatore: tre maschere, sgorbie su un panno, trucioli dappertutto."""
    mb = p_table(R, 1.30, .66, .72, '#94603A'); h = .72; box(mb, R, (0, 0, .20), (1.1, .5, .04), '#7A4A2E', bev=.01)
    for i, x in enumerate((-.40, -.06, .28)): o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, .12, h+.150)) @ Matrix.Rotation(math.radians(-24), 4, 'X') @ Matrix.Rotation(math.radians((-10, 4, 12)[i]), 4, 'Z'); merge(mb, p_mask(R, ('#C98A46', '#B8743A', '#D9A050')[i], i), 0, 0, 0); mb.M = o
    with put(mb, .22, -.332, h+.012): drape(mb, .62, .22, '#D9CBA8', .26, 0, 3, .014)
    [chisel(mb, R, -.02+.085*i, -.17+R.uniform(-.02, .02), h+.018, 80+R.uniform(-10, 10)) for i in range(6)]; mallet(mb, R, -.45, -.18, h, 25); curls(mb, R, -.2, -.05, h, .5, 26); return mb
def p_spoon_rack(R, w=.85, h=1.45):
    """Cavalletto con tre file di cucchiai di legno appesi."""
    mb = MB(); c = '#8A5A36'; [seg(mb, R, (s_*w/2, -.30, 0), (s_*w/2, -.04, h), (.055, .055), c, .010) for s_ in (-1, 1)]; [seg(mb, R, (s_*w/2, .02, 0), (s_*w/2, -.05, h*.96), (.045, .045), '#7A4A2E', .010) for s_ in (-1, 1)]
    for j in range(3):
        z = h-.08-.42*j; y = -.30+.26*z/h; rod(mb, (-w/2-.04, y, z), (w/2+.04, y, z), .016, '#A8764A', reg=W_PAINT[1])
        for i in range(8): x = -w/2+.08+(w-.16)*i/7; L = R.uniform(.24, .30); q = R.choice(('#C99A5E', '#B07C46', '#D6AC72')); rod(mb, (x, y-.025, z-.01), (x, y-.035, z-L*.70), .009, q, n=7, reg=W_PAINT[1]); soft(mb, (x, y-.036, z-L), (.056, .022, .085), q, 2, 0, 11, 7, W_PAINT[1])
    return mb
def p_sofa(R, w=1.65, col='#A83A2A', throw='#5E7F96'):
    """Divano imbottito a capitonne' con coperta di lana."""
    mb = MB(); d = .74; c = '#7A4A2E'; box(mb, R, (0, 0, .17), (w, d, .12), c, bev=.02); [turn(mb, [(.03, 0, .7), (.045, .05, 1), (.03, .11, .9)], c, (sx*(w/2-.08), sy*(d/2-.08), 0), W_PAINT[1], 10) for sx in (-1, 1) for sy in (-1, 1)]
    n = 3; [soft(mb, (-w/2+.13+(w-.26)*(i+.5)/n, -.05, .22), ((w-.26)/n-.006, d-.14, .22), col, 5, .02, 20, 9) for i in range(n)]
    for i in range(5):
        for j in range(2): soft(mb, (-w/2+.16+(w-.32)*(i+.5)/5, d/2-.10, .40+.235*j), ((w-.32)/5+.012, .19, .255), R.choice((col, '#B04430', '#C05234')), 3.2, .03, 16, 9)
    for i in range(6): soft(mb, (-w/2+.16+(w-.32)*i/5, d/2-.185, .625), (.028, .022, .028), '#7E2E20', 2, 0, 8, 5)
    for s_ in (-1, 1): soft(mb, (s_*(w/2-.06), -.02, .20), (.19, d-.04, .42), col, 4, .02, 18, 10)
    with put(mb, w*.12, -d/2+.02, .455): drape(mb, .62, .34, throw, .50, 0, 3, .016)
    cushion(mb, (-w*.28, .12, .45), .36, '#D9A23A', -18, 10); return mb
def house_aframe(R):
    rm = Room('house_aframe'); X, Y, zr, wood = 2.85, 3.05, 6.7, '#7A4A2C'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); K = lambda z: X*(1-z/zr); plum = ('#5E3448', '#6A3C50', '#542E40', '#643A4C'); blue = ('#3E6A96', '#4674A0', '#38608A'); rm.box((-X-.3, -Y-.3, -.3), (X+.3, Y+.3, 0))
    for a, c in (((-X-.3, -Y-.3), (-X+.72, Y+.3)), ((X-.72, -Y-.3), (X+.3, Y+.3)), ((-X, -Y-.3), (X, -Y)), ((-X, Y), (X, Y+.3))): rm.box((*a, 0), (*c, 3.))
    fl_herring(b, R, B, .155, ('#8A5630', '#7E4C2A', '#96623A', '#744526')); rim(rm, R, B, wood, '#9A9084', .24); an = math.atan2(zr, X); Ls = math.hypot(X, zr)
    for sg, g in ((-1, 'WallLeft'), (1, 'WallRight')):
        m = rm.g[g]; n = 26
        for i in range(n): q = (i+.5)/n; box(m, R, (sg*X*(1-q)+sg*.055, 0, zr*q), (.045, 2*Y+.1, Ls/n-.004), R.choice(plum), 1, Matrix.Rotation(-sg*(math.pi/2-an), 4, 'Y'), .008)
        for y in (-Y+.08, -1.55, 0, 1.55, Y-.08): seg(m, R, (sg*(X-.03), y, 0), (sg*.05, y, zr-.10), (.17, .17), wood, .03)
        for z in (1.45, 2.92, 4.35): seg(m, R, (sg*(K(z)-.03), -Y, z), (sg*(K(z)-.03), Y, z), (.11, .13), '#8A5636', .02)
    box(rm.g['WallLeft'], R, (0, 0, zr-.10), (.20, 2*Y+.1, .26), wood, 1, bev=.03)
    for y, g, a in ((Y, 'WallBack', -1), (-Y, 'WallFront', 1)):
        m = rm.g[g]
        with put(m, 0, 0, 0, 90): gable_boards(m, R, y, a, -X, X, lambda v: zr*(1-abs(v)/X), blue, 0, 22)
        [box(m, R, (0, y+a*.06, z), (2*K(z)-.05, .13, .15), wood, 0, bev=.025) for z in (.09, 2.62, 4.55)]
    m = rm.g['WallBack']
    with put(m, 0, Y-.04, 0): 
        with put(m, .25, 0, 3.55): arch_view(m, R, .56, .98, 1.3, -.02, 2, '#7A4A2C', .30); arch_ring(m, R, .56, .98, 1.3, 0, ('#8A5636', '#7A4A2C'), .10, -.07, dep=.12)
        window_in(m, R, 1.05, 1.02, .62, .78, '#8A5636', sill='#A8764A', muntins=(1, 2))
    with put(rm.g['WallFront'], X, -Y, 0, 180): door_in(rm.g['WallFront'], R, X, 1.0, 2.05, '#3E6A96', False, wood)
    zt, y0 = 2.62, .72; wb = rm.g['WallBack']; W = K(zt)                                              # soppalco e balaustra intagliata
    [box(wb, R, (0, lerp(y0, Y, (i+.5)/9), zt), (2*W-.02, (Y-y0)/9-.005, .055), R.choice(('#96623A', '#8A5630', '#A46E42')), 0, bev=.008) for i in range(9)]; [box(wb, R, (x, (y0+Y)/2, zt-.11), (.13, Y-y0, .17), wood, 1, bev=.025) for x in (-1.25, -.42, .42, 1.25)]; box(wb, R, (0, y0, zt-.09), (2*W, .17, .24), wood, 0, bev=.03)
    x0, x1 = -W+.05, .78; box(wb, R, ((x0+x1)/2, y0, zt+.10), (x1-x0, .07, .07), '#8A5636'); box(wb, R, ((x0+x1)/2, y0, zt+.62), (x1-x0, .10, .08), '#9A6A40', bev=.02); n = 7
    for i in range(n):
        xa, xb = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n); xm = (xa+xb)/2; box(wb, R, (xa, y0, zt+.35), (.055, .07, .62), '#7A4A2C', 2, bev=.012); zc = zt+.36
        [curve_seg(wb, R, (xm+s_*.02, y0, zc-.21), (xm+s_*.19, y0, zc-.02), (xm+s_*.03, y0, zc+.07), (.035, .035), '#B07C46', 6) for s_ in (-1, 1)]; [curve_seg(wb, R, (xm, y0, zc+.02), (xm+s_*.10, y0, zc+.17), (xm+s_*.13, y0, zc+.20), (.030, .035), '#C08A50', 5) for s_ in (-1, 1)]; soft(wb, (xm, y0-.02, zc-.09), (.075, .06, .075), '#C9973E', 2, 0, 10, 7)
    for x in (x0, x1): turn(wb, [(.055, 0, .7), (.06, .60, 1), (.045, .66, .8), (.075, .74, 1), (0, .82, 1)], '#7A4A2C', (x, y0, zt+.02), W_PAINT[1], 14)
    for x in (-1.52, 1.52): box(b, R, (x, y0, zt/2-.1), (.15, .15, zt-.2), wood, 2, bev=.025); rm.box((x-.1, y0-.1, 0), (x+.1, y0+.1, 2.5)); [curve_seg(wb, R, (x, y0, zt-.75), (x-math.copysign(.05, x), y0, zt-.28), (x-math.copysign(.55, x), y0, zt-.20), (.11, .12), '#8A5636')]
    m = MB(); bed(m, R, 1.02, 1.85, '#8A5636', ('#2E4E86', '#34568E'), '#E6DCC6', head=.86, foot=.50, cover2='#D9CDB4'); rm.put(m, -.22, Y-.16, 0, zt+.03, 'WallBack', False); m = MB(); box(m, R, (0, 0, .20), (.34, .34, .40), '#8A5636', bev=.012); lamp(m, R, 0, 0, .40+.40, .95); rm.put(m, -1.02, Y-.42, 0, zt+.03, 'WallBack', False); m = MB(); star(m, (0, 0, 0), .05, '#E6D8A8') if False else None
    m = p_trunk(R, .52, .36, .34, '#5E3E2A', IRONC, BRASS); rm.put(m, .92, Y-.40, 0, zt+.03, 'WallBack', False)
    sx0, sw = 1.55, .66; p0, p1_ = Vector((sx0, -1.62, 0)), Vector((1.10, y0-.02, zt)); n = 11           # scala ripida a destra
    for s_ in (-1, 1): seg(b, R, p0+Vector((s_*sw/2, 0, .02)), p1_+Vector((s_*sw/2, 0, .02)), (.055, .17), '#7A4A2C', .014)
    [box(b, R, tuple(p0.lerp(p1_, (i+.8)/n)), (sw-.04, .23, .045), R.choice(('#A46E42', '#96623A', '#B07C4C')), 0, bev=.010) for i in range(n)]; seg(b, R, p0+Vector((-sw/2, .05, .88)), p1_+Vector((-sw/2, -.10, .82)), (.05, .06), '#8A5636', .014); [seg(b, R, p0.lerp(p1_, t)+Vector((-sw/2, 0, 0)), p0.lerp(p1_, t)+Vector((-sw/2, 0, .88)), (.045, .045), '#8A5636', .010) for t in (.06, .5, .92)]; rm.box((1.0, -1.70, 0), (2.0, y0, 2.))
    # stufa, divano, tavolo, banco
    [stone_box(b, R, (-1.62+.32*i, .02+.32*j, .025), (.31, .31, .07), R.choice(('#6E7884', '#7E8894', '#626C78')), .02) for i in range(3) for j in range(3)]; rm.put(p_iron_stove(R, 3.0), -1.30, .36, 64); k = MB(); kettle(k, R, 0, 0, .945, '#4A4644'); rm.put(k, -1.24, .27, 20, solid=False); turn(rm.g['WallLeft'], [(.085, 2.9, .8), (.085, 4.5, 1)], '#5A5654', (-1.30, .36, 0), PLASTER, 12) if False else None
    rm.put(p_sofa(R), -.55, Y-.55, 0); m = p_side_table(R, .21, .48, '#9A6A40'); lamp(m, R, 0, 0, .48+.42, 1.0); rm.put(m, .58, Y-.48); m = p_side_table(R, .20, .44, '#8A5636'); lamp(m, R, 0, 0, .44+.42, 1.0); rm.put(m, -1.62, 1.55)
    m = MB(); o = getattr(m, 'cls', None); m.cls = CLOTH_
    with tint(m, '#D9CCAE'): sheet(m, lambda u, v: (lambda a, q: Vector((.62*q*math.cos(a)*(1+.11*math.sin(5*a+.6)+.05*math.sin(11*a)), .45*q*math.sin(a)*(1+.10*math.sin(3*a)), .016+.030*math.sqrt(max(0, 1-q**4))+.016*n3((q*9*math.cos(a), q*9*math.sin(a), 0), 1.)-.012*q**6)))(6.2832*u, v), 60, 16, PLASTER, lambda u, v: .80+.28*n3((v*11*math.cos(6.283*u), v*11*math.sin(6.283*u), 3), 1.), lambda u, v: (.5+.4*v*math.cos(6.283*u), .5+.4*v*math.sin(6.283*u)), flip=True)
    m.cls = o; rm.put(m, -.50, 1.38, 8, 0, 'Base', False); rm.put(p_rug(R, 2.2, 1.55, ('#34568E', '#C9A860', '#3E6A96', '#D9C48A', '#2E4E86')), .10, -.42, 0, .006, solid=False)
    m = p_table(R, 1.35, .66, .74, '#8A5630'); jug(m, R, .10, .08, .74, '#E6DCC6', .26, 30); lamp(m, R, .46, .06, .74+.42, .95); bowl(m, -.22, .02, .74, .13, '#A8764A', '#C9A05A'); [cup(m, x, y, .74, '#8E5A3A') for x, y in ((-.45, -.12), (.25, -.16))]; tn = put(m, -.42, -.336, .752); tn.__enter__(); drape(m, .30, .24, '#EFE4CC', .24, 0, 2, .012); tn.__exit__(None, None, None); rm.put(m, .08, -.42, 0); rm.put(p_bench(R, 1.2, .28, .43, '#7A4A2C'), .08, -1.02); rm.put(p_bench(R, 1.2, .28, .43, '#7A4A2C'), .08, .18)
    rm.put(p_carver_bench(R), -1.12, -1.92, 8); shavings(b, R, -1.1, -1.8, .006, 1.9, 1.5, 260, '#DDB077'); shavings(b, R, -.2, -1.6, .006, 2.2, 1.4, 90, '#E6C08A'); rm.put(p_spoon_rack(R), -1.90, -.78, 90); rm.put(p_basket(R, .22, .26), -.18, -2.55); m = MB(); [rod(m, (.05*math.cos(i), .05*math.sin(i), .05), (.12*math.cos(i*1.7), .12*math.sin(i*1.7), R.uniform(.40, .56)), .012, R.choice(('#8A5630', '#A8432F', '#5E3E2A'))) for i in range(12)]; rm.put(m, -.18, -2.55, solid=False)
    rm.put(p_crate(R, .48, .32, None), 1.45, -2.45, 12); m = MB(); jar(m, 0, 0, 0, '#A8432F', .24, .10); rm.put(m, .95, -2.62, solid=False)
    g = rm.g['WallLeft']; [box(g, R, (-K(z)+.24, .10, z), (.24, 1.3, .035), '#8A5636', 1, bev=.010) for z in (1.62,)]; [jar(g, -K(1.62)+.24, -.45+.22*i, 1.64, R.choice(('#8E5A3A', '#5E7F86', '#C98A4A')), R.uniform(.12, .20), .06) for i in range(6)]
    for i, (x, y, z, L) in enumerate(((-.75, -.35, 4.05, 1.9), (-.10, -.75, 4.35, 2.1), (.55, -.20, 3.95, 1.95), (-.35, .15, 3.45, 2.6), (.25, .30, 3.70, 2.5), (.80, -.60, 4.45, 1.2), (-.95, -.95, 3.55, 1.8), (.10, -1.35, 3.80, 2.4), (-.55, -1.55, 4.40, 1.5))): m = MB(); wood_bird(m, R, (0, 0, 0), R.uniform(1.1, 1.45), 40*i-60, ('#C08A50', '#B07C46', '#CC9860')[i % 3], R.uniform(.25, .7)); rod(m, (0, 0, .02), (0, 0, min(L, (zr-.25)-z)), .004, '#CDB78A', n=4); rm.put(m, x, y, 0, z, 'WallBack', False)
    for i, (x, y) in enumerate(((-.95, 1.0), (-.25, 1.05), (.35, 1.0), (.95, 1.1))): m = MB(); wood_bird(m, R, (0, 0, 0), .85, 50*i, '#C08A50', .5); rod(m, (0, 0, .02), (0, 0, zt-.05-1.95), .004, '#CDB78A', n=4); rm.put(m, x, y, 0, 1.95, 'WallBack', False)
    m = p_hanging_lantern(R, 1.5); m.hung = True; rm.put(m, -.15, -2.05, 0, zr-.25-1.6, 'WallLeft', False); rod(rm.g['WallLeft'], (-.15, -2.05, zr-.2), (-.15, -2.05, zr-1.9), .006)
    rm.light('omni', (-.72, -.22, .62), '#FF8A3A', .95, 3.8, True); rm.light('omni', (.58, Y-.95, 1.0), '#FFB45E', .6, 3.2); rm.light('omni', (-1.35, 1.35, .95), '#FFB45E', .6, 2.8); rm.light('omni', (.46, -.36, 1.40), '#FFB45E', 1.2, 3.8); rm.light('omni', (-.95, Y-.60, zt+.85), '#FFB45E', 1.3, 4.0); rm.light('omni', (-.15, -2.05, 2.75), '#FFB45E', 2.2, 6.0)
    rm.exits += [dict(to='outside', at=[0, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.35, .05, Y-.62], cam='corner', sky=2.2); return rm
# ---------- casa a gradoni
def p_beehive(R, r=.56, h=1.45):
    """Camino ad alveare di terra cruda: anelli modellati a mano, bocca ad arco, fuoco basso."""
    mb = MB(); c = '#C48A56'; n = 9; prof = []
    for i in range(n): t = i/n; q = r*math.cos(t*1.38)**.8; z = h*(i/n); dz = h/n; prof += [(q*.985, z+.004, .80), (q*1.02, z+dz*.35, 1), (q*1.005, z+dz*.8, .96)]
    turn(mb, prof+[(.13, h+.02, .9), (.115, h+.10, 1), (.06, h+.10, .4), (0, h+.02, .3)], c, reg=PLASTER, n=40, wob=.015)
    with put(mb, 0, -r+.02, .14):
        q = .23; k = 12; [box(mb, R, ((q+.05)*math.cos(a), -.05, .10+(q+.05)*math.sin(a)), (.10, .16, 3.1416*(q+.05)/k), R.choice(('#B87A48', '#A86C3E')), 2, Matrix.Rotation(-a, 4, 'Y'), .016) for a in (math.pi*(i+.5)/k for i in range(k))]; [box(mb, R, (s_*(q+.05), -.05, .03), (.10, .16, .15), '#B07444', 2, bev=.016) for s_ in (-1, 1)]
        m = 14; V = [(0, -.10, .08)]+[(q, -.10, -.04)]+[(q*math.cos(math.pi*i/m), -.10, .10+q*math.sin(math.pi*i/m)) for i in range(m+1)]+[(-q, -.10, -.04)]
        with tint(mb, '#3E2A20'): mb.add(V, [(0, 1+i, 2+i) for i in range(m+2)], [uv(PLASTER, .4+x, .3+z) for x, _, z in V], [.35]+[.7]*(m+3), smooth=False)
        soft(mb, (0, -.16, -.15), (.86, .46, .15), '#B87E4C', 5, .03, 24, 8)
        with put(mb, 0, -.17, .0): [log(mb, R, (-.15, .03*g, .02), (.15, -.03*g, .05), .030, wob=.15, seg=1) for g in (-1, 1)]; embers(mb, R, .40, .16, 24, .05, .9); flame(mb, R, .32, .30, 5)
    return mb
def p_ground_loom(R, w=1.25, L=1.15):
    """Telaio basso da terra con ordito fitto e tessuto a righe rosse e blu."""
    mb = MB(); c = '#A8764A'; [turn(mb, [(.045, 0, .7), (.05, .05, 1), (.038, .30, 1), (.055, .36, 1), (0, .40, .9)], c, (sx*w/2, sy*L/2, 0), W_PAINT[1], 12) for sx in (-1, 1) for sy in (-1, 1)]
    for s_ in (-1, 1): rod(mb, (-w/2-.10, s_*L/2, .29), (w/2+.10, s_*L/2, .29), .036, c, reg=W_PAINT[1]); rod(mb, (s_*w/2, -L/2-.06, .22), (s_*w/2, L/2+.06, .22), .028, '#96683E', reg=W_PAINT[1]); seg(mb, R, (s_*w/2, .16, .24), (s_*w/2, .22, 1.02), (.05, .05), c, .010)
    [rod(mb, (-w/2-.06, y, z), (w/2+.06, y, z), .018, '#C09A66', reg=W_PAINT[1]) for y, z in ((.22, 1.0), (.10, .36), (.20, .72))]; n = 50
    for i in range(n): x = -w/2+.10+(w-.20)*i/(n-1); rod(mb, (x, -L/2, .325), (x, L/2, .325), .0032, '#EFE4C8', n=4); i % 2 or rod(mb, (x, .10, .33), (x, .22, 1.0), .0028, '#EFE4C8', n=3)
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; cs = ('#A8342A', '#3E5E86', '#A8342A', '#E2CC9A', '#B8482E', '#2E4E76', '#A8342A', '#D9A23A', '#A8342A')
    for i, cc in enumerate(cs):
        with tint(mb, cc): [sheet(mb, lambda u, v: Vector(((w-.20)*(u-.5), lerp(-L/2+.03, .06, (i+v)/9), .335)), 8, 2, PLASTER, 1., lambda u, v: (u*.9, .1+.08*v), flip=fl) for fl in (False, True)]
    mb.cls = o; return mb
def zig_jar(R, h=.72, r=.26, a='#A8503A', deco='#EFE0BC'):
    """Orcio dipinto con fascia a zig zag."""
    mb = MB(); turn(mb, [(r*.55, 0, .6), (r*.9, h*.18, .9), (r, h*.42, 1), (r*.86, h*.70, 1), (r*.50, h*.86, .9), (r*.48, h*.93, .9), (r*.62, h, 1), (r*.46, h, .6), (r*.36, h*.9, .3), (0, h*.88, .2)], a, reg=PLASTER, n=30, sm=2)
    rr = lambda z: r*(1.012 if z < .46 else lerp(1.012, .885, (z-.42)/.28)); n = 24
    for z0, dz in ((.34, .10), (.52, .10)):
        for i in range(n): a0, a1 = 6.2832*i/n, 6.2832*(i+1)/n; q0, q1 = (z0, z0+dz) if i % 2 else (z0+dz, z0); tube(mb, [(rr(q0)*math.cos(a0), rr(q0)*math.sin(a0), h*q0), (rr(q1)*math.cos(a1), rr(q1)*math.sin(a1), h*q1)], .012, col=deco, n=5, reg=PLASTER, k=2, caps=False)
    return mb
def spice_basket(R, r=.27, col='#B8281E'):
    mb = p_basket(R, r, r*.8); n = 18
    with tint(mb, col): sheet(mb, lambda u, v: Vector((r*.96*v*math.cos(6.2832*u), r*.96*v*math.sin(6.2832*u), r*.62+r*.62*(1-v)**1.2+.008*n3((v*9*math.cos(6.2832*u), v*9*math.sin(6.2832*u), 2), 1.))), n*2, 8, PLASTER, lambda u, v: .84+.22*n3((v*14*math.cos(6.2832*u), v*14*math.sin(6.2832*u), 0), 1.), lambda u, v: (.5+.4*v*math.cos(6.283*u), .5+.4*v*math.sin(6.283*u)), flip=True)
    return mb
def chili_rista(R, L=.62):
    mb = MB(); rod(mb, (0, 0, 0), (0, 0, -L), .008, '#C9A46A'); 
    for i in range(46): t = i/46; a = i*2.4; z = -.04-L*.94*t; q = .055+.035*math.sin(math.pi*t); tube(mb, [(.012*math.cos(a), .012*math.sin(a), z+.02), (q*math.cos(a), q*math.sin(a), z-.005), (q*1.15*math.cos(a), q*1.15*math.sin(a), z-.075)], .013, .004, R.choice(('#B8241C', '#A81C18', '#C8382A')), 6, PLASTER, 3)
    return mb
def pillow_carpets(R, k=6):
    """Tappeti piegati in pila."""
    mb = MB(); z = 0
    for i in range(k): t = R.uniform(.055, .080); c = R.choice(('#A8342A', '#8E2E2E', '#3E5E86', '#C9832E', '#6E3A4E')); soft(mb, (R.uniform(-.02, .02), R.uniform(-.02, .02), z), (.72, .52, t+.012), c, 7, .02, 22, 7); [soft(mb, (0, R.uniform(-.01, .01)-.252, z+.012+q*.018), (.70, .03, .012), '#E2CC9A', 5, 0, 12, 5) for q in (0, 1)]; z += t
    return mb
def carpet_roll(R, L=1.1, r=.10, col='#A8342A'):
    mb = MB(); turn(mb, [(r*.2, 0, .5), (r, 0, .8), (r*1.02, L*.5, 1), (r, L, 1), (r*.75, L+.004, .7), (r*.6, L-.01, .5), (r*.3, L+.004, .8), (0, L, .5)], col, reg=PLASTER, n=20, wob=.03); [turn(mb, [(r*1.01, z, .9), (r*1.035, z+.02, 1), (r*1.01, z+.04, .9)], '#E2CC9A', reg=PLASTER, n=20) for z in (L*.12, L*.30, L*.66, L*.84)]; return mb
def house_stepped(R):
    rm = Room('house_stepped'); X, Y, h, zp = 3.1, 2.6, 4.05, 1.32; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); och, wood = '#D09A62', '#9A6A40'; F = wall_frames(-X, X, -Y, Y); yp, xs = .62, -.55
    fl_earth(b, R, -X-.05, X+.05, -Y-.05, Y+.05, '#CC965E', '#B47C48'); rim(rm, R, B, '#C08A56', '#B8845A', .26)
    niches = {'WallLeft': ((.62, .92, .42, .30), (.62, 1.42, .42, .30), (1.15, 2.55, .38, .32)), 'WallBack': ((5.55, 1.02, .5, .34),), 'WallRight': ((3.7, .95, .52, .34), (2.6, 1.55, .40, .34)), 'WallFront': ()}
    for g, (x, y, rz, W) in F.items():                                                                # muri di terra cruda con nicchie vere
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            H_ = niches[g]; nu, nv = round(W/.10), round(h/.10); ho = lambda u, v: any(abs(u-t) < w_/2-.02 and z+.01 < v < z+hh-.02 for t, z, w_, hh in H_)
            with tint(mb, och):
                S_ = [(W*i/nu, h*j/nv) for j in range(nv+1) for i in range(nu+1)]; V = [(u, -.030*n3((u*1.7, v*1.7, x+y), 1.)-.05*(max(0, 1-v/.35)**2)-.04*max(0, (v-h+.35)/.35)**2, v) for u, v in S_]; cs = [(.74+.26*min(1, v/.7))*(.94+.14*n3((u*1.1, v*1.1, 7), 1.)) for u, v in S_]
                mb.add(V, [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu) if not ho(W*(i+.5)/nu, h*(j+.5)/nv)], [uv(PLASTER, tri_wave(u/3.1), tri_wave(v/2.6)) for u, v in S_], cs)
            for t, z, w_, hh in H_:
                with put(mb, t, 0, z): recess(mb, R, w_, hh, .20, .9, 0., '#A8744A', .6, ('#C48E5A', '#B8824E'), .07, .74, -.05); [jar(mb, -w_/2+.09+.11*i, .10, .01, R.choice(('#8E5A3A', '#5E7F86', '#B8693E', '#3E3A38')), R.uniform(.12, .19), .045) for i in range(round((w_-.10)/.11))]
    for g_, x, y in (('WallLeft', -X, Y), ('WallLeft', -X, -Y), ('WallRight', X, Y), ('WallRight', X, -Y)): turn(rm.g[g_], [(.20, 0, .72), (.13, .5, .95), (.10, h*.5, 1), (.13, h-.3, 1), (.18, h, .9)], och, (x, y, 0), PLASTER, 16)   # spigoli tondi
    def slab(m, x0, x1, y0, y1, z0, z1, c=och, open_top=True):                                        # massi di terra con spigoli tondi
        with tint(m, c):
            n = lambda a: max(2, round(a/.22)); r_ = .05
            sheet(m, lambda u, v: Vector((lerp(x0, x1, u), y0-.018*n3((u*5, v*4, 1), 1.), lerp(z0, z1-r_, v))), n(x1-x0), n(z1-z0), PLASTER, lambda u, v: lerp(.72, 1, min(1, v*1.6)), lambda u, v: (tri_wave(u*(x1-x0)/2), v*.6)); sheet(m, lambda u, v: Vector((x1+.018*n3((u*5, v*4, 2), 1.), lerp(y0, y1, u), lerp(z0, z1-r_, v))), n(y1-y0), n(z1-z0), PLASTER, lambda u, v: lerp(.72, 1, min(1, v*1.6)), lambda u, v: (tri_wave(u*(y1-y0)/2), v*.6)); sheet(m, lambda u, v: Vector((x0-.018*n3((u*5, v*4, 3), 1.), lerp(y1, y0, u), lerp(z0, z1-r_, v))), n(y1-y0), n(z1-z0), PLASTER, lambda u, v: lerp(.72, 1, min(1, v*1.6)), lambda u, v: (tri_wave(u*(y1-y0)/2), v*.6))
            sheet(m, lambda u, v: Vector((lerp(x0+r_, x1-r_, u), lerp(y0+r_, y1, v), z1+.010*n3((u*4, v*4, 5), 1.))), n(x1-x0), n(y1-y0), PLASTER, lambda u, v: .97+.08*n3((u*5, v*5, 6), 1.), lambda u, v: (tri_wave(u*(x1-x0)/2), v*.8))
            for a, c_ in ((lambda u: Vector((lerp(x0, x1, u), y0, z1-r_)), lambda u: Vector((lerp(x0+r_, x1-r_, u), y0+r_, z1))), (lambda u: Vector((x1, lerp(y0, y1, u), z1-r_)), lambda u: Vector((x1-r_, lerp(y0+r_, y1, u), z1))), (lambda u: Vector((x0, lerp(y1, y0, u), z1-r_)), lambda u: Vector((x0+r_, lerp(y1, y0+r_, u), z1)))): sheet(m, lambda u, v: a(u).lerp(c_(u), v), 10, 1, PLASTER, 1.04, lambda u, v: (tri_wave(u*1.5), .6+.04*v))
        rm.box((x0, y0, z0), (x1, y1, z1))
    slab(b, -X, .95, yp, Y, 0, zp); slab(b, .95, X, 1.05, Y, 1.62, zp+.55, och) if False else slab(b, .95, X, 1.15, Y, zp-.16, zp+.10)     # palco del letto e mensola alta
    slab(b, .95, 1.10, 1.15, Y, zp+.10, h-.35, '#C48E58'); m = 7; hs = zp/m; d = .245                    # scala dipinta
    for i in range(m-1):
        ya = yp-d*(m-1-i); slab(b, xs-.46, xs+.46, ya, yp+.02, hs*i, hs*(i+1), och)
        for k in range(8): x0 = xs-.42+.105*k; seg(b, R, (x0, ya-.022, hs*i+(.035 if k % 2 else hs-.055)), (x0+.105, ya-.022, hs*i+(hs-.055 if k % 2 else .035)), (.022, .016), ('#2E5E96', '#E6D2A0')[i % 2] if False else '#2E5E96', .003); 
        seg(b, R, (xs-.44, ya-.020, hs*(i+1)-.040), (xs+.44, ya-.020, hs*(i+1)-.040), (.016, .014), '#E6D2A0', .003)
    rm.box((xs-.5, yp-d*(m-1), 0), (xs+.5, yp, zp))
    m = p_beehive(R); rm.put(m, -X+.70, .02, 62); [slab(b, -X, -X+.55, -1.28, -.62, 0, .34), slab(b, -1.92, -1.04, yp-.62, yp, 0, .32)]
    m = MB(); soft(m, (0, 0, 0), (.44, .58, .10), '#A82E4E', 5, .03, 20, 8); rm.put(m, -X+.30, -.95, 0, .335, solid=False); m = MB(); soft(m, (0, 0, 0), (.74, .46, .10), '#C9832E', 5, .03, 20, 8); [soft(m, (x, 0, .092), (.05, .45, .014), '#A82E2E', 5, 0, 10, 5) for x in (-.22, 0, .22)]; rm.put(m, -1.48, yp-.32, 0, .315, solid=False)
    # palco: letto col baldacchino
    m = MB(); bed(m, R, 1.15, 1.55, '#9A6A40', ('#A82E3E', '#E2CC9A', '#2E4E86', '#C9832E', '#8E2E3E', '#3E6A96'), '#D9A23A', head=.60, foot=.30); [cushion(m, (x, -.26, .52), .34, c, -32, r_, .13) for x, c, r_ in ((-.38, '#2E4E86', 8), (.02, '#C9832E', 0), (.40, '#A82E3E', -8))]; rm.put(m, -1.55, Y-.10, 0, zp, 'Base', False)
    px = ((-2.32, .92), (-.72, .92), (-2.32, 2.42), (-.72, 2.42)); [rod(b, (x, y, zp), (x, y, zp+(1.42 if y < 2 else 1.62)), .026, '#B08048', reg=W_PAINT[1]) for x, y in px]; o = getattr(b, 'cls', None); b.cls = CLOTH_; t0 = getattr(b, 't', None); b.t = None; A_, C_ = hx('#B8382E'), hx('#EFE0C0')
    for fl in (False, True): sheet(b, lambda u, v: Vector((lerp(-2.40, -.64, u), lerp(.84, 2.48, v), zp+lerp(1.42, 1.62, v)-.20*math.sin(math.pi*u)*(.6+.4*math.sin(math.pi*v))-.05*math.sin(math.pi*v)+.015*math.sin(u*31))), 54, 14, PLASTER, lambda u, v: tuple(k*(.90+.10*math.sin(u*31)) for k in (A_ if int(u*18) % 2 else C_)), lambda u, v: (tri_wave(u*2), v*.9), flip=fl)
    b.cls = o; b.t = t0; m = MB(); box(m, R, (0, 0, .18), (.36, .34, .36), '#A8764A', bev=.014); lamp(m, R, 0, 0, .36+.42, 1.0); rm.put(m, -2.78, 1.05, 0, zp, 'Base', False); m = MB(); jar(m, 0, 0, 0, '#3E3A38', .26, .12, .5); rm.put(m, -2.75, .80, 0, zp, solid=False)
    m = p_ladder(R, h-zp-.15, .40, .50, '#A8764A'); rm.put(m, .48, 2.30, 0, zp, 'Base', False)
    # mensola alta: ripiani e porta turchese
    zq = zp+.10
    with put(rm.g['WallBack'], -X, Y, zq, 0): door_in(rm.g['WallBack'], R, 5.35, .82, 1.72, '#3E8E96', True, None, '#D09A62')
    for x_, w_, n_ in ((1.35+X, .42, 3), (X+2.82, .40, 3)): on_wall(rm, F, 'WallBack', p_shelf(R, w_, n_, .22, .40, '#A8764A', fill_pots(('#5E7F96', '#B8593A', '#C98A4A', '#3E5E86'))), x_, zq+.75, out=.05, solid=False)
    for x_, y_, a_, h_ in ((1.38, 2.25, '#3E5E86', .50), (1.42, 1.72, '#B8593A', .42)): rm.put(zig_jar(R, h_, .17, a_), x_, y_, 0, zq, solid=False)
    m = MB(); plant(m, R, 0, 0, 0, .8); rm.put(m, 2.80, 2.25, 0, zq, solid=False)
    # sotto: telaio, tappeti, tavola bassa
    rm.put(p_ground_loom(R), 2.05, .52, 0); rm.put(pillow_carpets(R), 2.62, -.62, 90); [rm.put(carpet_roll(R, L_, .095, c), x, y, 0, 0) for x, y, L_, c in ((.62, .42, 1.05, '#A8342A'), (.36, .46, .92, '#3E5E86'))]; m = MB(); drape(m, .52, .78, '#B8482E', .02, 0, 1, .006); [mb_quad(m, [(-.12, -.030, -.16-.20*i), (0, -.030, -.25-.20*i), (.12, -.030, -.16-.20*i), (0, -.030, -.07-.20*i)], '#E2CC9A') for i in range(3)]; rm.put(m, .30, yp-.02, 0, zp-.10, 'Base', False)
    rm.put(yarn_basket(R, .22, ('#A82E3E', '#B8482E', '#A8342A', '#C9832E', '#8E2E3E')), 1.42, -.18); rm.put(p_rug(R, 2.7, 1.9, ('#A8342A', '#E2CC9A', '#2E4E86', '#C9832E', '#8E2E3E')), .35, -1.42, 0, .012, solid=False)
    m = p_round_table(R, .50, .32, '#8A5630'); h_ = .32
    for i, c in enumerate(('#B8281E', '#C9A03E', '#6E4A2E', '#7E8A3E', '#D9832E', '#3E2A20')): a = 6.2832*i/6; bowl(m, .30*math.cos(a), .30*math.sin(a), h_, .085, R.choice(('#A8553A', '#C98A4A', '#8E5A3A')), c)
    mortar(m, R, .04, .06, h_); kettle(m, R, -.02, -.10, h_, BRASS); rm.put(m, .35, -1.40)
    for i, (a, c, d_) in enumerate(((20, '#C9832E', '#A82E2E'), (100, '#3E5E86', '#E2CC9A'), (185, '#A82E4E', '#E2B04A'), (262, '#D9A23A', '#A82E2E'), (320, '#2E4E76', '#EFE0C0'))): t = math.radians(a); rm.put(p_floor_cushion(R, .56, c, d_), .35+.92*math.cos(t), -1.40+.74*math.sin(t), a+12, .014, solid=False)
    rm.put(zig_jar(R, .82, .27, '#3E5E8E'), -2.72, -1.62); rm.put(zig_jar(R, .66, .25, '#B8503A'), -2.70, -2.18); rm.put(spice_basket(R, .26, '#B8281E'), -2.05, -1.82); rm.put(spice_basket(R, .24, '#D9A62E'), -2.00, -2.32); m = MB(); mortar(m, R, 0, 0, 0); rm.put(m, -1.20, yp-.28, 0, .325, solid=False)
    for g, t, z, L in (('WallLeft', 4.15, 3.05, .75), ('WallLeft', 2.05, 2.05, .55), ('WallRight', 1.9, 2.55, .60)): m = chili_rista(R, L); box(m, R, (0, .06, .02), (.42, .05, .05), wood); on_wall(rm, F, g, m, t, z, out=.16, solid=False)
    # solaio di pali e canne con la luce aperta
    mc = rm.g['Ceiling']; hx0, hx1, hy0, hy1 = .05, .95, 1.35, 2.25; n = 13; [log(mc, R, (-X-.1, y, h-.10), (X+.1, y, h-.10), .062, wob=.08, seg=6) for y in (lerp(-Y+.15, Y-.15, i/(n-1)) for i in range(n)) if not hy0 < y < hy1]
    for y in (lerp(-Y+.15, Y-.15, i/(n-1)) for i in range(n)):
        if hy0 < y < hy1: log(mc, R, (-X-.1, y, h-.10), (hx0-.04, y, h-.10), .062, wob=.08, seg=4); log(mc, R, (hx1+.04, y, h-.10), (X+.1, y, h-.10), .062, wob=.08, seg=3)
    k = 0; x = -X
    while x < X:
        w_ = R.uniform(.045, .065)
        for a, c in ([(-Y-.05, Y+.05)] if not hx0 < x < hx1 else [(-Y-.05, hy0), (hy1, Y+.05)]): seg(mc, R, (x+w_/2, a, h-.01+R.uniform(-.008, .008)), (x+w_/2, c, h-.01+R.uniform(-.008, .008)), (w_*.96, .035), R.choice(('#D2A860', '#C4984E', '#DEB870', '#B88A44')), .010)
        x += w_
    with glow(mc, '#D8E8F4'): quad(mc, [(hx0, hy0, h+.18), (hx1, hy0, h+.18), (hx1, hy1, h+.18), (hx0, hy1, h+.18)][::-1], PLASTER, 1.)
    WINDOWS.append((Matrix.Translation(((hx0+hx1)/2, (hy0+hy1)/2-.45, h+.05)) @ Matrix.Rotation(math.radians(90), 4, 'X'), .9, .9)); [seg(mc, R, a, c, (.09, .16), wood, .02) for a, c in (((hx0, hy0, h), (hx1, hy0, h)), ((hx1, hy0, h), (hx1, hy1, h)), ((hx1, hy1, h), (hx0, hy1, h)), ((hx0, hy1, h), (hx0, hy0, h)))]
    with put(rm.g['WallFront'], X, -Y, 0, 180): door_in(rm.g['WallFront'], R, 4.95, 1.0, 2.0, '#B8663A', True, None, '#C48E58')
    on_wall(rm, F, 'WallRight', p_wall_lantern(R), 4.35, 1.75, out=.08, solid=False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.6, 1.75, out=.08, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 4.42, zq+1.35, out=.08, solid=False)
    rm.light('omni', (-X+1.55, -.45, .62), '#FF8A3A', 2.0, 3.8, True); rm.light('omni', (-2.45, .85, zp+.75), '#FFB45E', 1.3, 3.4); rm.light('omni', (X-.45, -1.75, 1.7), '#FFB45E', 1.2, 3.4); rm.light('omni', (.5, -Y+.45, 1.7), '#FFB45E', 1.2, 3.6); rm.light('omni', (1.55, Y-.50, zq+1.3), '#FFB45E', 1.0, 2.8)
    rm.exits += [dict(to='outside', at=[-1.85, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-1.45, .05, Y-.75], cam='corner', sky=2.0, stair=[[xs, yp-1.6, 0], [xs, yp, zp], 1.0]); return rm
ROOMS.update(house_hill=house_hill, house_twin=house_twin, house_aframe=house_aframe, house_stepped=house_stepped)
THEME_OF.update(house_hill='bed', house_twin='inn', house_aframe='wood', house_stepped='herbs')
