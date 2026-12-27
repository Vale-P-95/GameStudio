# ---------- Scrivenhold, cortile del Grande Archivio (tavola 205): facciate in calcare chiaro e torre dell'Archivio con contrafforti.
# Il calcare e' la superficie condivisa stone_city (PR 587): qui le facce prendono il quinto materiale e UV in metri / 8;
# nel gioco KitSurface.limestone() mette albedo e normale condivise e il colore vertice fa solo luce e ombra. La copia da gioco, schiarita, sta in environments/scrivenhold/limestone.
LIME = 4
TILE = 8.

def lface(mb, pts, k=1., axis='xz'):
    """Una faccia di calcare, punti in senso antiorario visti da fuori; UV in metri secondo il piano della faccia."""
    iu, iv = {'xz': (0, 2), 'yz': (1, 2), 'xy': (0, 1)}[axis]
    ks = k if isinstance(k, (list, tuple)) else [k]*len(pts)
    mb.add(pts, [tuple(range(len(pts)))], [(p[iu]/TILE, p[iv]/TILE) for p in pts], list(ks), LIME, smooth=False)

def lbox(mb, x0, x1, y0, y1, z0, z1, k=1.):
    lface(mb, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], k)
    lface(mb, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], k*.9)
    lface(mb, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], k*.93, 'yz')
    lface(mb, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], k*.93, 'yz')
    lface(mb, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], k*1.08, 'xy')
    lface(mb, [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], k*.7, 'xy')

def arc(cx, hw, zs, n):
    return [(cx-hw*math.cos(math.pi*i/n), zs+hw*math.sin(math.pi*i/n)) for i in range(n+1)]

def lwall(mb, x0, x1, z0, z1, cols=(), k=1.):
    """Muro sul piano y = 0 verso -Y. cols = [(cx, mezza luce, [(davanzale, imposta), ...])]: vani ad arco a tutto sesto."""
    q = lambda a, b, c, d: lface(mb, [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], k) if b-a > .001 and d-c > .001 else None
    at = x0
    for cx, hw, ops in sorted(cols):
        q(at, cx-hw, z0, z1); at = cx+hw; low = z0; n = L3(12, 8, 4)
        for sill, zs in sorted(ops):
            q(cx-hw, cx+hw, low, sill); a = arc(cx, hw, zs, n); low = zs+hw
            for (xa, za), (xb, zb) in zip(a, a[1:]): lface(mb, [(xa, 0, za), (xb, 0, zb), (xb, 0, low), (xa, 0, low)], k)
        q(cx-hw, cx+hw, low, z1)
    q(at, x1, z0, z1)

def hall_glow(mb, out, cx, cz, y):
    """Fondo di un vano senza stanza (androne, nicchia, torretta): sfuma dal lume in (cx, cz) al buio dei bordi."""
    o, TOWN_WARM[0], c, m = Vector((cx, 0, cz)), .5, len(out), L3(5, 3, 2); at = lambda i, j: (o.x+(out[i % c][0]-o.x)*j/m, y, o.z+(out[i % c][1]-o.z)*j/m)
    g = lambda p: .08+.48*math.exp(-((Vector((p[0], 0, p[2]))-o).length/1.25)**2)
    for i in range(c):
        for j in range(m): q = [at(i, j), at(i, j+1), at(i+1, j+1), at(i+1, j)]; q = q[1:] if j == 0 else q; town_glow(mb, q[::-1], [g(p) for p in q[::-1]], True)

def lopening(mb, R, cx, hw, sill, zs, lit=True, depth=.34, ring=.22, bars=True, door=False, hood=True, glow=None, room=False):
    """Vano ad arco: spallette in ombra, vetro (acceso o spento) sul fondo, piombature, ghiera di conci di calcare, davanzale.
    room = al posto del vetro piatto il telaio con la stanza vera delle finestre dei palazzi (town_windows.py); 'hall' = androne aperto,
    la parete di fondo sfuma dalla lampada in alto al buio dei bordi."""
    n = L3(12, 8, 4); out = [(cx-hw, sill)]+arc(cx, hw, zs, n)+[(cx+hw, sill)]
    for (xa, za), (xb, zb) in zip(out, out[1:]+out[:1]): lface(mb, [(xa, depth, za), (xb, depth, zb), (xb, 0, zb), (xa, 0, za)], .62, 'yz' if abs(xa-xb) < abs(za-zb) else 'xy')
    if room == 'hall': hall_glow(mb, out, cx, zs+hw*.25, depth-.02)
    elif room:
        with put(mb, cx, depth-.10, sill): town_win(mb, R, 0, 0, 2*hw-.02, zs+hw-sill-.01, lit, None, 'flat', arch=True, wall=.0, box=False, bare=True)
    else:
        glass = [(x, depth-.02, z) for x, z in out[::-1]][::-1]
        top = zs+hw
        with tint(mb, glow or ('#FFC45C' if lit else '#27304E')), fired(lit):
            mb.add(glass, [tuple(range(len(glass)))], [uv(LITC if lit else PLASTER, .3+.4*(x-cx+hw)/(2*hw), .3+.4*(z-sill)/max(.1, top-sill)) for x, _, z in glass], [1.1 if z > zs-.2 else .92 for _, _, z in glass], smooth=False)
        if bars and C.lod < 2:
            with tint(mb, '#4A3528' if door else '#3A3A44'):
                for t in ((-.36, 0, .36) if hw > .8 else (0,)): cut_box(mb, cx+t*hw-.04, cx+t*hw+.04, depth-.09, depth-.03, zs+hw*math.sqrt(1-t*t), zs+hw*math.sqrt(1-t*t)-sill, 1.)
                z = sill+(.85 if door else .7)
                while z < zs+.1: cut_box(mb, cx-hw, cx+hw, depth-.085, depth-.035, z, .075, 1.); z += .95 if door else .66
        if bars and C.lod < 2:                                                                        # telaio di legno lungo l'arco e lunetta a raggi
            cord(mb, [Vector((x, depth-.07, z)) for x, z in out+[out[0]]], .055 if hw > .8 else .04, '#4A3528')
            cord(mb, [Vector((cx-hw, depth-.07, zs)), Vector((cx+hw, depth-.07, zs))], .045, '#4A3528')
            for a in (.25, .5, .75) if C.lod == 0 else (): cord(mb, [Vector((cx, depth-.07, zs)), Vector((cx-hw*math.cos(math.pi*a), depth-.07, zs+hw*math.sin(math.pi*a)))], .022, '#4A3528')
    if door:                                                                                       # ante di legno aperte contro le spallette
        with tint(mb, HWD):
            for sg in (-1, 1): [plank(mb, R, (cx+sg*(hw-.14-.11*i), depth-.12-.015*i, (sill+zs)/2), (.11, .07, zs-sill-.05), long=2) for i in range(L3(4, 4, 2))]; [plank(mb, R, (cx+sg*(hw-.30), depth-.19, z), (.55, .05, .13), long=0) for z in (sill+.55, zs-.45)]
    m = L3(11, 7, 5) if hw < 1 else L3(17, 11, 7)
    for i in range(m):
        a = math.pi*(i+.5)/m; r = hw; w = 2*(r+ring*.5)*math.tan(math.pi/2/m)
        with put(mb, cx-r*math.cos(a), 0, zs+r*math.sin(a), 0, 0, math.degrees(a)-90): lbox(mb, -w/2+.006, w/2-.006, -.10-(.05 if i == m//2 else 0), .02, 0, ring+(.08 if i == m//2 else 0), 1.06+.08*(i % 2))
    for sg in (-1, 1): lbox(mb, cx+sg*(hw+ring/2)-ring/2-.03, cx+sg*(hw+ring/2)+ring/2+.03, -.13, .02, zs-.20, zs, 1.12)
    if not door: lbox(mb, cx-hw-ring, cx+hw+ring, -.20, .03, sill-.16, sill, 1.12)

def lcourse(mb, x0, x1, z, steps=((.14, .10), (.14, .22))):
    """Marcapiano o cornicione: fasce (altezza, sporgenza) a conci, dal basso."""
    n = max(1, round((x1-x0)/1.6))
    for h, d in steps:
        for i in range(n): lbox(mb, lerp(x0, x1, i/n)+.004, lerp(x0, x1, (i+1)/n)-.004, -d, .03, z, z+h, 1.04+.07*(i % 2))
        z += h

def pinnacle(mb, x, y, z, s=1.):
    """Guglia di pietra: fusto quadrato, cappello e cuspide."""
    with put(mb, x, y, z, s=s):
        lbox(mb, -.22, .22, -.22, .22, 0, .75, 1.05); lbox(mb, -.30, .30, -.30, .30, .75, .90, 1.15)
        p = [(-.22, -.22, .90), (.22, -.22, .90), (.22, .22, .90), (-.22, .22, .90)]
        for i in range(4): lface(mb, [p[i], p[(i+1) % 4], (0, 0, 1.85)], 1.1-.08*(i % 2), 'xz' if i % 2 == 0 else 'yz')
        lbox(mb, -.07, .07, -.07, .07, 1.80, 1.95, 1.2)

def buttress(mb, x, y, w, stages):
    """Contrafforte a gradoni contro il muro a quota y: stages = [(da, a, sporgenza)], con scivolo su ogni gradone e guglia in cima."""
    for z0, z1, d in stages:
        lbox(mb, x-w/2, x+w/2, y-d, y+.05, z0, z1-.3, 1.); lbox(mb, x-w/2-.07, x+w/2+.07, y-d-.07, y+.05, z1-.3, z1-.16, 1.14)
        a, b = x-w/2, x+w/2
        lface(mb, [(a, y-d, z1-.16), (b, y-d, z1-.16), (b, y, z1+.25), (a, y, z1+.25)], 1.12)
        lface(mb, [(a, y-d, z1-.16), (a, y, z1+.25), (a, y, z1-.16)], .9, 'yz'); lface(mb, [(b, y, z1-.16), (b, y, z1+.25), (b, y-d, z1-.16)], .9, 'yz')
    pinnacle(mb, x, y-stages[-1][2]*.45, stages[-1][1]+.05, w*1.5)

def archive_front(kind):
    def go(R):
        """Facciata del cortile, passo 8 m, profonda 5,2 m, in calcare: portale ad arco, lesene, due ordini di finestre alte, cornicione e coronamento. a = parapetto (13 m), b = terzo ordine e tetto blu (15,6 m), c = balcone e frontone (12,4 m)."""
        TOWN_SALT[0] = 40+ord(kind); mb = MB(); X, Y = 4., 2.6; top = {'a': 13.0, 'b': 15.6, 'c': 12.4}[kind]; bays = (-2.55, 0., 2.55)
        floors = [(5.0, 7.0), (9.0, 10.7 if kind != 'c' else 10.3)]+([(12.6, 13.9)] if kind == 'b' else [])
        door = {'a': 0., 'b': -2.55, 'c': 2.55}[kind]
        with put(mb, 0, -Y, 0):
            cols = [(x, .56, list(floors)) for x in bays]
            for i, x in enumerate(bays): cols[i][2].insert(0, (-.3, 2.3) if x == door else (1.2, 2.5))
            cols = [(x, 1.0 if x == door else hw, ops) if x == door else (x, hw, ops) for x, hw, ops in cols]
            # il portale e' piu' largo delle finestre: la sua campata si divide in due colonne alla quota del primo marcapiano
            lwall(mb, -X, X, -.3, 4.2, [(x, 1.0 if x == door else .56, ops[:1]) for x, _, ops in cols])
            lwall(mb, -X, X, 4.2, top, [(x, .56, ops[1:]) for x, _, ops in cols])
            for x, _, ops in cols:
                if x == door:
                    lopening(mb, R, x, 1.0, -.3, 2.3, False, .45, .34, False, True); hold_gate(mb, R, x, 1.0, 2.3, .34, '#5E4030')
                else: lopening(mb, R, x, .56, *ops[0], R.random() < .7, room=True)
                for j, (sill, zs) in enumerate(ops[1:]):
                    lopening(mb, R, x, .56, sill, zs, R.random() < (.85 if j == 0 else .55), room=True)
            for px in (-3.72, -1.28, 1.28, 3.72):
                lbox(mb, px-.30, px+.30, -.24, .02, -.3, .75, 1.02); lbox(mb, px-.21, px+.21, -.15, .02, .75, top-.45, 1.07)
                for z in (4.2, 8.35, top-.75): lbox(mb, px-.30, px+.30, -.26, .02, z, z+.30, 1.15)
            lcourse(mb, -X, X, 4.2); lcourse(mb, -X, X, 8.3, ((.10, .08), (.12, .18))); lcourse(mb, -X, X, top-.45, ((.16, .16), (.16, .34), (.18, .50)))
            for i in range(L3(16, 16, 8)): lbox(mb, -X+i*(2*X/L3(16, 16, 8))+.12, -X+i*(2*X/L3(16, 16, 8))+.30, -.38, 0, top-.66, top-.45, .96)
            if kind in 'ac':
                lbox(mb, -X, X, -.18, .22, top+.05, top+.75, 1.0); lcourse(mb, -X, X, top+.75, ((.14, .28),))
                for px in (-3.72, -1.28, 1.28, 3.72): lbox(mb, px-.28, px+.28, -.26, .26, top+.05, top+1.15, 1.08); pinnacle(mb, px, 0, top+1.1, .55)
            if kind == 'c':
                lbox(mb, -1.5, 1.5, -.95, .02, 8.35, 8.62, 1.1); [lbox(mb, q-.11, q+.11, -.7, .02, 7.95, 8.35, .98) for q in (-1.25, 0, 1.25)]
                iron_rail(mb, R, (-1.45, -.88, 8.62), (1.45, -.88, 8.62))
                lface(mb, [(-1.5, -.12, top+.9), (1.5, -.12, top+.9), (0, -.12, top+2.5)], 1.05)
                for sg in (-1, 1):
                    an = math.degrees(math.atan2(1.6, 1.5))
                    with put(mb, sg*1.6, 0, top+.9, 0, 0, an if sg > 0 else -an): lbox(mb, -2.2 if sg > 0 else 0, 0 if sg > 0 else 2.2, -.26, .10, 0, .18, 1.15)
                pinnacle(mb, 0, -.05, top+2.45, .6)
            wall_lamp(mb, R, door+(1.55 if door <= 0 else -1.55), 2.5)
            if kind != 'c': wall_banner(mb, R, 1.28 if kind == 'a' else -1.28, 8.2, 3.6, .95, -.50)
        for x, y, rz, wl in face_sides(-X, X, -Y, Y)[1:]:
            with put(mb, x, y, 0, rz):
                lwall(mb, 0, wl, -.3, top+(.75 if kind in 'ac' else 0), [(wl*(i+.5)/(2 if wl < 6 else 3), .45, [(sill, zs) for sill, zs in floors]) for i in range(2 if wl < 6 else 3)], .9)
                for i in range(2 if wl < 6 else 3):
                    for sill, zs in floors: lopening(mb, R, wl*(i+.5)/(2 if wl < 6 else 3), .45, sill, zs, R.random() < .4, .24, .18, C.lod == 0, room=True)
                lcourse(mb, 0, wl, 4.2, ((.12, .12),)); lcourse(mb, 0, wl, top-.45, ((.16, .16), (.18, .34)))
        lface(mb, [(-X, -Y, top+.04), (X, -Y, top+.04), (X, Y, top+.04), (-X, Y, top+.04)], .7, 'xy')
        if kind == 'b':
            with put(mb, 0, 0, 0): swept_hip(mb, R, X-.1, Y-.1, .35, top-.15, 2.6, 2.4, .06, AROOF, .14, su=.42, sv=.36)
            [pinnacle(mb, sx*(X-.35), -Y+.15, top+.05, .8) for sx in (-1, 1)]
        stack(mb, R, {'a': -2.6, 'b': 2.2, 'c': 2.9}[kind], .9, top, top+1.9, .36, 3)
        hidden_tuft(mb, R, 0, 1.0); TOWN_SALT[0] = 0
        return mb, [((-X, -Y, -.3), (X, Y, top+1.0))]
    return go

def archive_tower(R):
    """Torre del Grande Archivio (tavola 205): corpo di 14 m, due ordini che si restringono tra contrafforti e guglie, portale acceso con medaglione
    rosso, due stendardi, finestre alte e cuspide blu. Fronte a y = -3,5, alta circa 29 m."""
    mb = MB(); X, Y = 7., 3.5
    # ordine 1: portale e finestre
    with put(mb, 0, -Y, 0):
        lwall(mb, -X, X, -.3, 9.0, [(0, 1.55, [(-.3, 3.3)]), (-4.6, .55, [(1.3, 2.9)]), (4.6, .55, [(1.3, 2.9)])])
        lopening(mb, R, 0, 1.55, -.3, 3.3, True, 1.25, .26, False, False, glow='#8A5426')     # androne profondo, luce calda in fondo
        with tint(mb, '#2E2018'):                                                               # scaffali d'archivio in controluce
            for x_ in (-1.45, -.50, .45, 1.40): cut_box(mb, x_-.04, x_+.04, 1.08, 1.20, 3.15, 3.15, 1.)
            for z_ in (.12, .88, 1.64, 2.40, 3.15): cut_box(mb, -1.5, 1.5, 1.05, 1.20, z_, .08, 1.)
        for row, z_ in enumerate((.12, .88, 1.64, 2.40)):
            x_, n_ = -1.38, 0
            while x_ < 1.34 and C.lod < 2:                                                      # faldoni di altezze e colori diversi
                w_ = .10+.05*((n_*7+row*3) % 4)/3
                if (n_+row*2) % 7 != 5:
                    with tint(mb, ('#5A2620', '#3E3424', '#6A4A2A', '#2C3040', '#7A6038')[(n_*3+row) % 5]): cut_box(mb, x_, x_+w_, 1.07, 1.19, z_+.42+.05*((n_*5+row) % 4), .42+.05*((n_*5+row) % 4), 1.)
                x_ += w_+.015; n_ += 1
        for sg in (-1, 1):                                                                      # due ante di quercia semiaperte, con bandelle e borchie
            with put(mb, sg*1.52, .12, -.3, 0 if sg < 0 else 180, 0, 0):
                with put(mb, 0, 0, 0, 38 if sg < 0 else -38):
                    w = 1.30
                    with tint(mb, '#7A5236'):
                        for i in range(5): cut_box(mb, i*w/5+.008, (i+1)*w/5-.008, -.06, .05, 3.55, 3.55, .9+.09*(i % 2))
                    for face in (-.085, .065):
                        with tint(mb, KIRON):
                            for z_ in (.45, 1.75, 3.0): cut_box(mb, .02, w-.06, face, face+.025, z_+.12, .12, 1.)
                        with tint(mb, KGOLD):
                            for z_ in (.51, 1.81, 3.06):
                                for i in range(L3(5, 3, 0)): cut_box(mb, .12+i*.24, .17+i*.24, face-.012, face+.037, z_+.03, .06, 1.1)
                            cut_box(mb, w-.22, w-.14, face-.03, face+.055, 1.45, .10, 1.15)
        lbox(mb, -1.55, 1.55, .02, .30, 3.25, 3.52, 1.05)                                        # architrave e lunetta a raggi di ferro
        with tint(mb, KIRON):
            for r_ in (.55, 1.05, 1.5): cord(mb, [Vector((-r_*math.cos(math.pi*i/14), .24, 3.5+r_*.86*math.sin(math.pi*i/14))) for i in range(15)], .03, KIRON)
            for i in range(1, 6): rod(mb, R, (0, .24, 3.52), (-1.5*math.cos(math.pi*i/6), .24, 3.5+1.3*math.sin(math.pi*i/6)), .025)
        for i, (r, d, k) in enumerate(((1.82, .26, 1.10), (2.10, .16, 1.0))):                     # ghiere sovrapposte del portale
            m = L3(19, 13, 9)
            for j in range(m):
                a = math.pi*(j+.5)/m
                with put(mb, -r*math.cos(a), 0, 3.3+r*math.sin(a), 0, 0, math.degrees(a)-90): lbox(mb, -(r+.13)*math.tan(math.pi/2/m)+.006, (r+.13)*math.tan(math.pi/2/m)-.006, -d, .02, 0, .26, k+.06*(j % 2))
            for sg in (-1, 1): lbox(mb, sg*(r+.13)-.13, sg*(r+.13)+.13, -d, .02, -.3, 3.3, k)
        for sg in (-1, 1): lopening(mb, R, sg*4.6, .55, 1.3, 2.9, True)
        for sg in (-1, 1):                                                                        # frontone sopra il portale
            an = math.degrees(math.atan2(2.6, 2.75))
            with put(mb, sg*2.75, 0, 5.4, 0, 0, an if sg > 0 else -an): lbox(mb, -3.8 if sg > 0 else 0, 0 if sg > 0 else 3.8, -.36, .05, 0, .28, 1.16)
        pinnacle(mb, 0, -.15, 8.0, .8)
        with put(mb, 0, -.10, 6.55, 0, 90):
            with tint(mb, AWAX): lathe(mb, [(1.02, 0, .7), (1.0, .12, 1.05), (.82, .14, .8), (.78, .10, .9), (0, .11, 1)], PLASTER, n=L3(48, 24, 12))
            with tint(mb, KGOLD): lathe(mb, [(1.06, .06, .8), (1.02, .17, 1.1), (.94, .10, .8)], PLASTER, n=L3(48, 24, 12)); lathe(mb, [(.82, .10, .8), (.78, .16, 1.1), (.74, .09, .8)], PLASTER, n=L3(48, 24, 12))
        with put(mb, 0, -.10, 0): open_book(mb, R, 6.55, -.15, .55)
        for sg in (-1, 1):
            wall_banner(mb, R, sg*4.55, 8.3, 4.6, 1.6, -.55); wall_lamp(mb, R, sg*2.35, 2.5)
        lcourse(mb, -X, X, 4.3, ((.12, .08),)); lcourse(mb, -X, X, 8.55, ((.14, .12), (.16, .30), (.18, .46)))
        lbox(mb, -X, X, -.15, .2, 9.03, 9.55, 1.0); lcourse(mb, -X, X, 9.55, ((.14, .26),))
        for sg in (-1, 1):
            buttress(mb, sg*2.75, 0, .72, ((-.3, 4.3, 1.05), (4.3, 8.0, .75), (8.0, 10.6, .45)))
            buttress(mb, sg*6.65, 0, .80, ((-.3, 4.3, .95), (4.3, 9.3, .55)))
        for i in range(L3(6, 4, 2)):                                                              # gradini del portale
            if i < 2: lbox(mb, -2.6+i*.35, 2.6-i*.35, -1.45+i*.45, 0, -.1, .15+.15*i, 1.0)
    for x, y, rz, wl in face_sides(-X, X, -Y, Y)[1:]:
        with put(mb, x, y, 0, rz):
            cs = [wl*(i+.5)/(2 if wl < 9 else 4) for i in range(2 if wl < 9 else 4)]
            lwall(mb, 0, wl, -.3, 9.55, [(c, .5, [(1.3, 2.9), (5.0, 7.0)]) for c in cs], .9)
            for c in cs: lopening(mb, R, c, .5, 1.3, 2.9, False, .26, .2, False); lopening(mb, R, c, .5, 5.0, 7.0, R.random() < .5, .26, .2, C.lod == 0)
            lcourse(mb, 0, wl, 8.55, ((.16, .16), (.18, .36)))
    lface(mb, [(-X, -Y, 9.05), (X, -Y, 9.05), (X, Y, 9.05), (-X, Y, 9.05)], .7, 'xy')
    # ordini 2 e 3
    for (hx, hy, z0, z1, wins, rb) in ((3.9, 3.0, 9.0, 15.6, ((-1.95, .55, 10.6, 13.2), (0, .65, 10.6, 13.8), (1.95, .55, 10.6, 13.2)), .62), (2.85, 2.45, 15.6, 20.6, ((-1.55, .34, 16.9, 18.3), (0, .80, 16.6, 18.6), (1.55, .34, 16.9, 18.3)), .50)):
        for q, (x, y, rz, wl) in enumerate(face_sides(-hx, hx, -hy, hy)):
            with put(mb, x, y, 0, rz):
                ops = [(wl/2+cx, hw, s_, zs) for cx, hw, s_, zs in wins]
                lwall(mb, 0, wl, z0, z1, [(c, hw, [(s_, zs)]) for c, hw, s_, zs in ops], 1. if q == 0 else .92)
                for c, hw, s_, zs in ops: lopening(mb, R, c, hw, s_, zs, q == 0 or R.random() < .6, .30, .20, C.lod == 0 or q == 0)
                lcourse(mb, 0, wl, z0+.7, ((.10, .07), (.10, .15))); lcourse(mb, 0, wl, z1-.5, ((.16, .14), (.16, .30), (.20, .44)))
        for sg in (-1, 1):
            with put(mb, 0, -hy, 0): buttress(mb, sg*(hx-.08), 0, rb, ((z0, z0+3.2, rb), (z0+3.2, z1+.5, rb*.55)))
            pinnacle(mb, sg*hx, hy, z1, 1.2)
        lface(mb, [(-hx, -hy, z1+.02), (hx, -hy, z1+.02), (hx, hy, z1+.02), (-hx, hy, z1+.02)], .7, 'xy')
    # frontoncino, cuspide blu e banderuola
    with put(mb, 0, -2.5, 0):
        lface(mb, [(-1.3, -.1, 20.6), (1.3, -.1, 20.6), (0, -.1, 22.6)], 1.08)
        for sg in (-1, 1):
            an = math.degrees(math.atan2(2.0, 1.3))
            with put(mb, sg*1.42, 0, 20.6, 0, 0, an if sg > 0 else -an): lbox(mb, -2.45 if sg > 0 else 0, 0 if sg > 0 else 2.45, -.22, .12, 0, .16, 1.18)
        pinnacle(mb, 0, -.02, 22.5, .55)
    swept_hip(mb, R, 2.75, 2.35, .42, 20.5, 6.4, .05, .05, AROOF, .34, su=.36, sv=.30)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with put(mb, sx*2.6, sy*2.2, 20.6): lbox(mb, -.38, .38, -.38, .38, 0, 1.2, 1.05); swept_hip(mb, R, .38, .38, .12, 1.1, 1.9, .03, .03, AROOF, .10, su=.3, sv=.26)
    with tint(mb, '#3A3C46'): rod(mb, R, (0, 0, 26.9), (0, 0, 29.4), .05)
    with put(mb, 0, 0, 27.9), tint(mb, KGOLD): lathe(mb, [(0, -.22, .8), (.20, 0, 1.15), (0, .22, 1)], PLASTER, n=L3(12, 8, 4))
    with tint(mb, KGOLD): rod(mb, R, (-.45, 0, 28.8), (.45, 0, 28.8), .025); rod(mb, R, (0, 0, 29.3), (0, 0, 29.9), .02)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, [((-X, -Y, -.3), (X, Y, 9.5)), ((-3.9, -3.0, 9.4), (3.9, 3.0, 15.6)), ((-2.85, -2.45, 15.5), (2.85, 2.45, 20.6)), ((-2.6, -Y-1.45, -.3), (2.6, -Y, .15)), ((-2.25, -Y-1.0, .1), (2.25, -Y, .30))]+[((sg*x-.45, -Y-1.05, -.3), (sg*x+.45, -Y, 4.3)) for sg in (-1, 1) for x in (2.75, 6.65)]

ARCHIVE = {"hold_archive_front_a": archive_front('a'), "hold_archive_front_b": archive_front('b'), "hold_archive_front_c": archive_front('c'), "hold_chancellery": archive_tower}
