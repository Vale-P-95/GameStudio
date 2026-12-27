# ---------- Scrivenhold, distretto ovest degli archivi (tavola estensione 6): sala di copia a grandi vetrate e tre case degli studiosi in calcare,
# col tetto a terrazza, per il percorso sui tetti. Calcare chiaro, rame verde, ferro, legno scuro, finestre a losanghe.
# Case: passo 8 m lungo X, corpo largo 6,8; a x = +-4 mezza passerella a quota SCH_Z, fascia y in [0; 1,4]: due case vicine fanno il ponte, in qualsiasi ordine.
SCH_Z, SCH_X, SCH_Y, SCH_BY0, SCH_BY1 = 6.4, 3.4, 2.8, 0.0, 1.4
SCH_COPPER = ('#4F8C7E', '#5C9A88', '#437B70', '#6BA692')
SCH_IRON, SCH_WOOD, SCH_WOOD2, SCH_GOLD, SCH_CLAY, SCH_PL = '#3A3A44', '#7A5236', '#5A3C2A', '#C9A050', '#B4643F', '#C98E55'
SCH_BOOKS = ('#7A2E28', '#3E5A40', '#6A4A2A', '#2C3A5A', '#9A7A3A', '#D8C9A0')

# ----- primitive del modulo
def sch_bar(mb, a, b, r=.018, col=SCH_IRON):
    with tint(mb, col): lst_bar(mb, a, b, r)

def sch_poly(mb, pts, r=.028, col=SCH_IRON):
    """Spezzata a quattro facce: come cord, molto piu' leggera."""
    with tint(mb, col):
        for a, b in zip(pts, pts[1:]): lst_bar(mb, a, b, r)

def sch_bloom(mb, x, y, z, r=.05):
    """Corolla a otto facce (il colore e' la tinta corrente)."""
    v = [(x+r, y, z), (x, y+r, z), (x-r, y, z), (x, y-r, z), (x, y, z+r*.8), (x, y, z-r*.8)]
    mb.add(v, [(i, (i+1) % 4, 4) for i in range(4)]+[((i+1) % 4, i, 5) for i in range(4)], [uv(PLASTER, .3+.1*i, .5) for i in range(6)], [1.1, 1., .9, 1., 1.2, .7], smooth=False)

def sch_pane(mb, pts, lit=True, col=None, k=1.):
    """Lastra (piana) di vetro, punti antiorari visti da fuori."""
    with tint(mb, col or ('#FFC45C' if lit else '#5570A0')):
        r = LITC if lit else GLASS
        mb.add(pts, [tuple(range(len(pts)))], [uv(r, .3+.4*((i % 3)/2), .3+.4*((i % 2))) for i in range(len(pts))], [k*(1.1 if i > len(pts)//2 else .92) for i in range(len(pts))], smooth=False)

def sch_lattice(mb, cx, hw, z0, z1, y, step=.34):
    """Piombature a losanghe su un rettangolo, piano y."""
    if C.lod == 2: return
    step *= L3(1, 1.6, 1)
    for s in (-1, 1):
        c = z0-2*hw
        while c < z1+2*hw:
            c += step
            # retta z = c + s*(x-cx): tratto dentro il rettangolo
            a, b = -hw, hw; t0, t1 = sorted(((z0-c)*s, (z1-c)*s)); a, b = max(a, t0), min(b, t1)
            if b-a > .08: lst_bar(mb, (cx+a, y, c+s*a), (cx+b, y, c+s*b), .009)

def sch_win(mb, R, cx, hw, sill, zs, lit=True, depth=.26, ring=.17, shut=False, inside='room'):
    """Vano ad arco in un muro di calcare (piano y = 0): spallette, ghiera, vetri a losanghe con la stanza vera dietro, davanzale. shut = ante di legno aperte.
    inside: 'room' = stanza; 'bay' = bovindo, fondo vicino e tenda tirata; 'lantern' = torretta stretta o sala gia' modellata dietro il muro, chiarore che sfuma."""
    lst_reveal(mb, cx, hw, sill, zs, depth, .62, ring)
    def lead(x, z0, z1, y):
        with tint(mb, '#4A3528'): sch_lattice(mb, x, hw-.03, z0, z1, y, .30 if hw < .7 else .38)
    if inside == 'lantern' and lit:
        n = L3(10, 7, 4); hall_glow(mb, [(cx-hw, sill)]+arc(cx, hw, zs, n)+[(cx+hw, sill)], cx, sill+.3, depth-.02)
        with tint(mb, '#4A3528'):
            for x in (-hw+.03, 0, hw-.03): cut_box(mb, cx+x-.028, cx+x+.028, depth-.11, depth-.05, zs, zs-sill, 1.)
            cut_box(mb, cx-hw, cx+hw, depth-.11, depth-.05, zs+.03, .07, 1.)
        lead(cx, sill, zs, depth-.045)
    else:
        deep, TOWN_DEEP[0] = TOWN_DEEP[0], .42 if inside == 'bay' else TOWN_DEEP[0]
        try:
            with put(mb, cx, depth-.10, sill): town_win(mb, R, 0, 0, 2*hw-.02, zs+hw-sill-.01, lit, None, 'flat', arch=True, wall=.0, box=False, bare=True, bars=lambda: lead(0, 0, zs-sill, .055), mood='drawn' if inside == 'bay' else None)
        finally: TOWN_DEEP[0] = deep
    lbox(mb, cx-hw-ring-.03, cx+hw+ring+.03, -.20, .03, sill-.15, sill, 1.14)
    if shut:
        with tint(mb, '#46695E'):
            for sg in (-1, 1):
                for q in range(2): plank(mb, R, (cx+sg*(hw+ring+.10+.16*q), -.07, (sill+zs)/2), (.15, .05, zs-sill), long=2)
        with tint(mb, SCH_IRON):
            for sg in (-1, 1):
                for z in (sill+.2, zs-.2): cut_box(mb, cx+sg*(hw+ring+.18)-.15, cx+sg*(hw+ring+.18)+.15, -.11, -.095, z, .06, 1.)

def sch_door(mb, R, cx, hw, zs, col='#46695E', depth=.30, z0=-.3):
    """Portone ad arco: ghiera, ante di assi, bandelle, anello; gradino di pietra."""
    lst_reveal(mb, cx, hw, z0, zs, depth, .6, .24)
    with put(mb, cx-hw, depth-.04, 0): plank_wall(mb, R, 2*hw, 0, 0, col, top=lambda x: zs+math.sqrt(max(0, hw*hw-(x-hw)**2))-.01, step=.18)
    y = depth-.12
    with tint(mb, SCH_IRON):
        for z in (.35, 1.05, zs-.1):
            for sg in (-1, 1): cut_box(mb, cx+sg*hw*.52-hw*.44, cx+sg*hw*.52+hw*.44, y, y+.03, z, .08, 1.)
        sch_bar(mb, (cx, y, .05), (cx, y, zs+hw-.05), .014)
    with tint(mb, SCH_GOLD): sch_poly(mb, [Vector((cx+.14+.07*math.cos(a), y-.03, 1.0+.07*math.sin(a))) for a in (6.2832*i/10 for i in range(11))], .012, SCH_GOLD)
    lbox(mb, cx-hw-.35, cx+hw+.35, -.45, depth, -.3, .07, .98)

def sch_quoins(mb, R, x, y, z0, z1, sx, sy):
    """Cantonali a conci alternati sullo spigolo (x, y); sx, sy = verso esterno."""
    z, r = z0, 0; h = L3(.36, .36, .9)
    while z < z1-.05:
        z2 = min(z1, z+h); a, b = (.55, .30) if r % 2 else (.30, .55)
        lbox(mb, *sorted((x+sx*.06, x-sx*a)), *sorted((y+sy*.06, y-sy*b)), z+.012, z2-.012, 1.06+.08*R.random()); z = z2; r += 1

def sch_blocks(mb, R, w, z0, z1, k, holes=()):
    """Conci sporgenti sparsi sul muro (piano y = 0): danno rilievo al calcare. holes = (x0, x1, z0, z1) da evitare."""
    if C.lod == 2: return
    for _ in range(L3(k, k//2, 0)):
        x, z = R.uniform(.5, w-1.1), R.uniform(z0, z1-.2); L_ = R.uniform(.35, .65)
        if any(x+L_ > a and x < b and z+.2 > c and z < d for a, b, c, d in holes): continue
        lbox(mb, x, x+L_, -.035-R.random()*.012, .02, z, z+.19, R.uniform(.86, 1.1))

def sch_floor(mb, R, x0, x1, y0, y1, z, t=.14):
    """Lastre di calcare della terrazza."""
    nx, ny = max(1, round((x1-x0)/L3(.75, 1.1, 3.5))), max(1, round((y1-y0)/L3(.7, 1.1, 3.5)))
    lface(mb, [(x0, y0, z-.02), (x1, y0, z-.02), (x1, y1, z-.02), (x0, y1, z-.02)], .55, 'xy')
    for j in range(ny):
        off = (j % 2)*.5; cut = [x0]+[x0+(x1-x0)*(i+off)/nx for i in range(0 if off else 1, nx)]+[x1]
        for a, b in zip(cut, cut[1:]):
            if b-a > .1: lbox(mb, a+.008, b-.008, lerp(y0, y1, j/ny)+.008, lerp(y0, y1, (j+1)/ny)-.008, z-t, z-R.uniform(0, .008), R.uniform(.72, .95))

def sch_parapet(mb, R, a, b, z, h=.95, posts=True):
    """Parapetto di calcare tra due punti allineati agli assi: muretto traforato da feritoie, copertina e pilastrini. Ritorna la scatola."""
    (xa, ya), (xb, yb) = a, b; alongx = abs(xb-xa) > abs(yb-ya); L = max(abs(xb-xa), abs(yb-ya)); T = .11
    def box(s0, s1, t, z0, z1, k):
        if alongx: lbox(mb, xa+s0, xa+s1, ya-t, ya+t, z0, z1, k)
        else: lbox(mb, xa-t, xa+t, ya+s0, ya+s1, z0, z1, k)
    box(0, L, T+.02, z, z+.22, .96)
    n = max(1, round(L/L3(.42, .6, 2.)))
    for i in range(n): box(L*i/n+.07, L*(i+1)/n-.07, T*.8, z+.22, z+h-.14, 1.+.06*(i % 2))
    m = max(1, round(L/L3(1.1, 1.6, 4.)))
    for i in range(m): box(L*i/m+.004, L*(i+1)/m-.004, T+.07, z+h-.14, z+h, 1.1+.05*(i % 2))
    if posts:
        done = mb.__dict__.setdefault('sch_posts', [])                                            # agli angoli un solo pilastrino
        for s in (0, L):
            at = Vector((xa+s if alongx else xa, ya if alongx else ya+s, z))
            if any((at-q_).length < .3 for q_ in done): continue
            done.append(at)
            box(s-.16, s+.16, .17, z, z+h+.08, 1.04); box(s-.20, s+.20, .21, z+h+.08, z+h+.17, 1.16)
    return ((min(xa, xb)-(0 if alongx else .18), min(ya, yb)-(.18 if alongx else 0), z), (max(xa, xb)+(0 if alongx else .18), max(ya, yb)+(.18 if alongx else 0), z+h))

def sch_bridges(mb, R):
    """Le due mezze passerelle di legno e ferro verso le case vicine (x = +-4). Ritorna le scatole."""
    B = []; y0, y1, z = SCH_BY0, SCH_BY1, SCH_Z
    for sg in (-1, 1):
        a, b = sg*SCH_X, sg*4.0
        with tint(mb, SCH_WOOD):
            for i in range(3): plank(mb, R, (a+sg*(.10+.20*i), (y0+y1)/2, z-.035), (.19, y1-y0+.16, .07), long=1)
            for y in (y0+.02, y1-.02):
                plank(mb, R, ((a+b)/2, y, z-.14), (.62, .13, .15))
                rod(mb, R, (a, y, z-.85), (b-sg*.08, y, z-.20), .05)
                for x in (a+sg*.08, b-sg*.04): plank(mb, R, (x, y+(-.04 if y < .5 else .04), z+.45), (.07, .08, .98), long=2)
                plank(mb, R, ((a+b)/2, y+(-.04 if y < .5 else .04), z+.95), (.62, .10, .09))
        with tint(mb, SCH_IRON):
            for y in (y0-.02, y1+.02):
                lst_bar(mb, (a, y, z+.45), (b, y, z+.45), .016)
                lst_bar(mb, (a+sg*.08, y, z+.08), (b, y, z+.9), .012)
        lbox(mb, *sorted((a-sg*.05, a+sg*.14)), y0-.12, y1+.12, z-1.02, z-.78, 1.12)
        xa, xb = sorted((a, b))
        B += [((xa, y0, z-.2), (xb, y1, z)), ((xa, y0-.12, z), (xb, y0, z+1.0)), ((xa, y1, z), (xb, y1+.12, z+1.0))]
    return B

def sch_side_parapets(mb, R, y0, y1, z=SCH_Z):
    B = []
    for x in (-SCH_X+.12, SCH_X-.12):
        B.append(sch_parapet(mb, R, (x, y0), (x, SCH_BY0-.16), z))
        B.append(sch_parapet(mb, R, (x, SCH_BY1+.16), (x, y1), z))
    return B

def sch_planter(mb, R, x, y, z, w=.9, d=.34, h=.34, fl=None, bush=.3):
    lbox(mb, x-w/2, x+w/2, y-d/2, y+d/2, z, z+h, .94); lbox(mb, x-w/2-.04, x+w/2+.04, y-d/2-.04, y+d/2+.04, z+h-.07, z+h+.02, 1.14)
    leaves(mb, R, Vector((x, y, z+h+bush*.5)), Vector((w*.48, d*.55, bush)), L3(46, 20, 7), s=L3(.09, .14, .26))
    if fl and C.lod < 2:
        with tint(mb, fl):
            for _ in range(L3(9, 4, 0)): sch_bloom(mb, x+R.uniform(-.4, .4)*w, y-d*.52+R.uniform(-.04, .04), z+h+R.uniform(.06, bush), .055)

def sch_ivy(mb, R, x, z0, z1, w=.55, y=-.06):
    """Rampicante sul muro (piano y = 0)."""
    with tint(mb, '#5E4A36'): sch_poly(mb, [Vector((x+.10*math.sin(i*1.7), y+.02, lerp(z0, z1, i/8))) for i in range(9)], .022, '#5E4A36')
    for i in range(6):
        z = lerp(z0+.3, z1, i/5); leaves(mb, R, Vector((x+.16*math.sin(i*2.3), y, z)), Vector((w*.5*(1-.06*i), .10, .34)), L3(30, 12, 4), s=L3(.10, .15, .26))

def sch_book(mb, R, x, y, z, rz=0, w=.30, d=.22, t=.06, col=None):
    with put(mb, x, y, z, rz), tint(mb, col or R.choice(SCH_BOOKS[:5])):
        cut_box(mb, -w/2, w/2, -d/2, d/2, t, t, 1., .006)
        with tint(mb, '#E6D9B8'): cut_box(mb, -w/2+.012, w/2+.004, -d/2+.012, d/2-.012, t-.012, t-.024, 1., .002)

def sch_candle(mb, R, x, y, z, h=.16):
    with tint(mb, '#E8DCB8'): lathe(mb, [(.026, 0, .8), (.022, h, 1.1), (0, h+.005, 1.)], PLASTER, c=(x, y, z), n=L3(8, 5, 4))
    with tint(mb, '#FFD27A'): lathe(mb, [(.004, h, 1.), (.030, h+.035, 1.2), (.0, h+.11, 1.)], FIRE, c=(x, y, z), n=L3(7, 5, 4))

def sch_shelves(mb, R, x0, x1, z0, z1, D=.34, rows=4, y=0):
    """Scaffale di quercia con libri e rotoli; dorso a y, sporge verso -Y."""
    with tint(mb, SCH_WOOD2):
        n = max(1, round((x1-x0)/1.0))
        for i in range(n+1): plank(mb, R, (lerp(x0, x1, i/n), y-D/2, (z0+z1)/2), (.07, D, z1-z0), long=2)
        for j in range(rows+1): plank(mb, R, ((x0+x1)/2, y-D/2, lerp(z0, z1, j/rows)), (x1-x0+.1, D+.02, .06))
        plank(mb, R, ((x0+x1)/2, y-.02, (z0+z1)/2), (x1-x0, .03, z1-z0), long=2)
    if C.lod == 2: return
    for j in range(rows):
        z = lerp(z0, z1, j/rows)+.03; hmax = (z1-z0)/rows-.09
        for i in range(n):
            a, b = lerp(x0, x1, i/n)+.06, lerp(x0, x1, (i+1)/n)-.06; x = a
            while x < b-.06:
                if R.random() < .12:
                    for q in range(3):
                        with put(mb, x+.09, y-D*.62, z+.055+.085*(q % 2)+0, 0, 90), tint(mb, '#E2D2A8'): lathe(mb, [(.05, -.12, .7), (.052, .14, 1.)], PLASTER, n=6)
                        x += .09
                    x += .06; continue
                w = R.uniform(.13, .24)*L3(1, 1.5, 1); h = hmax*R.uniform(.62, 1.)
                with tint(mb, R.choice(SCH_BOOKS)): cut_box(mb, x, min(b, x+w), y-D*.9, y-D*.35, z+h, h, 1., .006)
                x += w+.012

def sch_hung(mb, R, x, y, z, drop=.3, s=1.): lst_hung(mb, R, x, y, z, drop, s)

def sch_dome(mb, R, r, h, n=12, z=0):
    """Cupola di rame verde a spicchi con costoloni, lanternino e banderuola. Base a z, centro nell'origine."""
    m = L3(7, 5, 3); k = n if C.lod < 2 else 8
    def p(a, v, q=1.): rr = r*math.cos(v*math.pi/2*.93)**.85*q; return Vector((rr*math.cos(a), rr*math.sin(a), z+h*math.sin(v*math.pi/2*.93)))
    for i in range(k):
        a0, a1 = 6.2832*i/k, 6.2832*(i+1)/k; am = (a0+a1)/2
        for j in range(m):
            v0, v1 = j/m, (j+1)/m
            with tint(mb, SCH_COPPER[(i*3+j*(i % 2)+j//2) % 4]):
                pts = [p(a0, v0), p(am, v0, 1.025), p(a1, v0), p(a1, v1), p(am, v1, 1.025), p(a0, v1)]
                mb.add(pts, [(0, 1, 4, 5), (1, 2, 3, 4)], [uv(PLASTER, .2+.6*u, .2+.6*w) for u, w in ((0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1))], [.82, 1., .9, 1., 1.12, .92], smooth=False)
        sch_poly(mb, [p(a0, j/m, 1.02) for j in range(m+1)], .030, '#39665C')
    with tint(mb, '#39665C'): lathe(mb, [(r*1.10, -.05, .7), (r*1.14, .03, 1.1), (r*1.02, .10, .9)], PLASTER, c=(0, 0, z), n=L3(24, 16, 8))
    top = z+h*math.sin(math.pi/2*.93); rr = r*math.cos(math.pi/2*.93)**.85
    with tint(mb, SCH_COPPER[2]): lathe(mb, [(rr*1.15, -.04, .8), (rr*1.2, .08, 1.1), (.10, .10, .8), (.10, .30, 1.), (.22, .34, 1.1), (.0, .60, 1.)], PLASTER, c=(0, 0, top), n=L3(14, 10, 6))
    with tint(mb, SCH_GOLD):
        lst_bar(mb, (0, 0, top+.55), (0, 0, top+1.15), .018); lathe(mb, [(0, -.07, .8), (.07, 0, 1.2), (0, .07, 1.)], PLASTER, c=(0, 0, top+.80), n=L3(10, 7, 4))
        sch_poly(mb, [Vector((.11*math.cos(a), 0, top+1.22+.11*math.sin(a))) for a in (.6+5.0*i/10 for i in range(11))], .018, SCH_GOLD)

def sch_telescope(mb, R, x, y, z):
    with put(mb, x, y, z):
        with tint(mb, SCH_WOOD):
            for i in range(3): a = 2.09*i+.5; rod(mb, R, (.42*math.cos(a), .42*math.sin(a), 0), (.02*math.cos(a), .02*math.sin(a), 1.05), .030)
        with put(mb, 0, 0, 1.12, 35, 0, -48):
            with put(mb, 0, 0, 0, 0, 0, 90):
                with tint(mb, '#C08A3A'): lathe(mb, [(.0, -.52, .6), (.04, -.55, .9), (.055, -.40, 1.), (.075, -.36, 1.1), (.085, .45, 1.), (.11, .52, 1.15), (.11, .70, 1.), (.09, .70, .5), (.0, .62, .3)], PLASTER, n=L3(14, 10, 6))
                with tint(mb, SCH_IRON):
                    for t in (-.36, .05, .45): lathe(mb, [(.096 if t > -.3 else .082, t-.025, .8), (.100 if t > -.3 else .086, t+.025, 1.1)], IRON, n=L3(14, 10, 6))

def sch_armillary(mb, R, x, y, z):
    with put(mb, x, y, z):
        lbox(mb, -.22, .22, -.22, .22, 0, .12, 1.0); lbox(mb, -.13, .13, -.13, .13, .12, .68, 1.06); lbox(mb, -.19, .19, -.19, .19, .68, .78, 1.15)
        with tint(mb, SCH_GOLD):
            lst_bar(mb, (0, 0, .78), (0, 0, .92), .03)
            for rz, rx, r in ((0, 90, .36), (90, 90, .36), (0, 0, .36), (20, 55, .32), (110, 35, .32)):
                with put(mb, 0, 0, 1.28, rz, rx): sch_poly(mb, [Vector((r*math.cos(a), r*math.sin(a), 0)) for a in (6.2832*i/L3(18, 12, 8) for i in range(L3(18, 12, 8)+1))], .016, SCH_GOLD)
            lathe(mb, [(0, -.09, .8), (.09, 0, 1.2), (0, .09, 1.)], PLASTER, c=(0, 0, 1.28), n=L3(10, 8, 5))
            lst_bar(mb, (-.2, 0, .90), (.2, 0, 1.66), .012)

def sch_globe(mb, R, x, y, z, r=.3):
    with put(mb, x, y, z):
        with tint(mb, SCH_WOOD):
            for i in range(3): a = 2.09*i; rod(mb, R, (.3*math.cos(a), .3*math.sin(a), 0), (.08*math.cos(a), .08*math.sin(a), .55), .028)
            lathe(mb, [(0, .52, .8), (.11, .53, 1.), (.06, .60, 1.1), (0, .62, 1.)], PLASTER, n=L3(10, 7, 5))
        n = L3(8, 6, 4)
        with tint(mb, '#C9B682'): lathe(mb, [(max(.004, r*math.sin(math.pi*i/n)), .62+r-r*math.cos(math.pi*i/n), .85+.2*((i // 2) % 2)) for i in range(n+1)], PLASTER, n=L3(16, 10, 6), wob=.02)
        sch_poly(mb, [Vector(((r+.04)*math.sin(a), 0, .62+r+(r+.04)*math.cos(a))) for a in (6.2832*i/16 for i in range(17))], .014, SCH_GOLD)

def sch_table(mb, R, x, y, z, w=1.1, d=.65):
    with tint(mb, SCH_WOOD):
        for i in range(3): plank(mb, R, (x, y-d/3+i*d/3, z+.78), (w, d/3-.01, .06))
        for sx in (-1, 1):
            for sy in (-1, 1): plank(mb, R, (x+sx*(w/2-.08), y+sy*(d/2-.08), z+.38), (.08, .08, .76), long=2)
        plank(mb, R, (x, y+d/2-.08, z+.24), (w-.16, .06, .06))   # traversa fra le due gambe dietro
    for i in range(3): sch_book(mb, R, x-w*.28+R.uniform(-.03, .03), y, z+.81+.062*i, R.uniform(-20, 20))
    for sg in (-1, 1):
        with put(mb, x+w*.18, y, z+.815, -6, 0, -sg*7), tint(mb, '#EBDFC0'): cut_box(mb, sg*.005-.0 if sg > 0 else -.20, .20 if sg > 0 else -.005, -.13, .13, .02, .015, 1., .002)
    sch_candle(mb, R, x+w*.40, y-.12, z+.81)

def sch_seat(mb, R, x, y, z, r=.19, h=.46):
    with tint(mb, SCH_WOOD):
        lathe(mb, [(0, h-.06, .8), (r, h-.06, .8), (r, h, 1.1), (0, h+.01, 1.)], PLASTER, c=(x, y, z), n=L3(12, 8, 5))
        for i in range(3): a = 2.09*i; rod(mb, R, (x+r*.9*math.cos(a), y+r*.9*math.sin(a), z), (x+r*.5*math.cos(a), y+r*.5*math.sin(a), z+h-.04), .028)

def sch_shell(mb, R, x0, x1, y0, y1, z1, front, sides=True, back_wins=((1.9, 1.0, 2.2), (4.9, 1.0, 2.2), (1.9, 4.0, 5.1), (4.9, 4.0, 5.1))):
    """Fianchi e retro in calcare con finestre, marcapiani, cornicione e cantonali. front = funzione che disegna il fronte nelle coordinate del muro."""
    with put(mb, 0, y0, 0): front()
    fs = face_sides(x0, x1, y0, y1)
    for q, (x, y, rz, w) in enumerate(fs[1:]):
        with put(mb, x, y, 0, rz):
            if q == 1: wins = [(c, a, b) for c, a, b in back_wins]
            else: wins = [(w*.5, 4.0, 5.1), (w*.5, 1.1, 2.3)] if w < 4.5 else [(w*.30, 4.0, 5.1), (w*.73, 4.0, 5.1), (w*.73, 1.1, 2.3)]
            cols = {}
            for c, a, b in wins: cols.setdefault(c, []).append((a, b))
            lwall(mb, 0, w, -.3, z1, [(c, .40, ops) for c, ops in cols.items()], .92)
            for i, (c, a, b) in enumerate(wins): sch_win(mb, R, c, .40, a, b, (i+q) % 3 != 1, .22, .13)
            sch_blocks(mb, R, w, .5, z1-.7, 12, [(c-.7, c+.7, a-.3, b+.7) for c, a, b in wins])
            lcourse(mb, 0, w, 3.05, ((.10, .07), (.09, .13)))
            lcourse(mb, 0, w, z1-.30, ((.14, .12), (.18, .24)))
            lbox(mb, 0, w, -.09, .02, -.3, .30, .9)
    for x, sx in ((x0, -1), (x1, 1)):
        for y, sy in ((y0, -1), (y1, 1)): sch_quoins(mb, R, x, y, .30, z1-.30, sx, sy)
    for x, sx in ((x0, -1), (x1, 1)):                                                             # angoli del cornicione, dove le due fasce si incontrano
        for y, sy in ((y0, -1), (y1, 1)):
            for d, za, zc in ((.14, z1-.32, z1-.18), (.29, z1-.18, z1+.01)): lbox(mb, *sorted((x-sx*.02, x+sx*d)), *sorted((y-sy*.02, y+sy*d)), za, zc, 1.08)

# ----- casa A: l'astronomo (torretta d'osservazione a cupola di rame)
def arch_scholar_a(R):
    """Casa dell'astronomo, 8 m di passo: facciata di calcare con portale e finestre alte, bovindo su mensole, terrazza con torretta a cupola di rame,
    cannocchiale, sfera armillare e terrazzino posteriore rialzato."""
    mb = MB(); X, Y, Z = SCH_X, SCH_Y, SCH_Z
    def front():
        lwall(mb, -X, X, -.3, Z, [(-2.2, .50, [(1.0, 2.1), (3.75, 5.15)]), (-.55, .62, [(-.3, 1.95), (3.75, 5.15)]), (1.85, .85, [(1.0, 1.9)])])
        sch_door(mb, R, -.55, .62, 1.95)
        sch_win(mb, R, -2.2, .50, 1.0, 2.1, True, shut=False); sch_win(mb, R, 1.85, .85, 1.0, 1.9, True)
        for c in (-2.2, -.55): sch_win(mb, R, c, .50 if c < -1 else .62, 3.75, 5.15, c < -1, shut=c < -1)
        with put(mb, -X, 0, 0): sch_blocks(mb, R, 2*X, .4, 5.8, 22, [(.3, 6.5, .7, 2.9), (.3, 3.9, 3.4, 5.9), (3.9, 6.6, 3.0, 6.0)])
        lcourse(mb, -X, X, 3.05, ((.10, .08), (.11, .17))); lcourse(mb, -X, X, Z-.32, ((.14, .14), (.20, .30)))
        for i in range(L3(14, 10, 6)): c = lerp(-X+.2, X-.2, i/(L3(14, 10, 6)-1)); lbox(mb, c-.08, c+.08, -.22, 0, Z-.48, Z-.32, .96)
        lbox(mb, -X, X, -.09, .02, -.3, .30, .9)
        # bovindo di calcare a tre facce, col cappello di rame
        bx, hwb, d, za, zb = 1.85, 1.12, .62, 3.35, 5.55
        for i, (dy, hz) in enumerate(((.22, .22), (.42, .22), (d+.04, .20))): lbox(mb, bx-hwb*(.45+.22*i), bx+hwb*(.45+.22*i), -dy, .02, za-.64+i*.21, za-.43+i*.21, 1.0+.06*i)
        for (p, q_) in (((bx-hwb, 0), (bx-.62, -d)), ((bx-.62, -d), (bx+.62, -d)), ((bx+.62, -d), (bx+hwb, 0))):
            L_ = math.hypot(q_[0]-p[0], q_[1]-p[1]); an = math.degrees(math.atan2(q_[1]-p[1], q_[0]-p[0])); hw_ = min(.45, L_/2-.14)
            with put(mb, p[0], p[1], 0, an):
                lwall(mb, 0, L_, za, zb, [(L_/2, hw_, [(za+.42, zb-.30-hw_)])], 1.02)
                sch_win(mb, R, L_/2, hw_, za+.42, zb-.30-hw_, True, .14, .09, inside='bay')
                lbox(mb, -.06, .06, -.07, .06, za, zb, 1.14)
                lcourse(mb, -.04, L_+.04, za-.02, ((.14, .09),)); lcourse(mb, -.06, L_+.06, zb-.12, ((.12, .10), (.10, .17)))
        top = [(bx-hwb-.14, .02), (bx-.68, -d-.20), (bx+.68, -d-.20), (bx+hwb+.14, .02)]
        for i, (p, q_) in enumerate(zip(top, top[1:])):
            with tint(mb, SCH_COPPER[i]):
                mb.add([(p[0], p[1], zb+.08), (q_[0], q_[1], zb+.08), (bx+(q_[0]-bx)*.25, -.02, zb+.62), (bx+(p[0]-bx)*.25, -.02, zb+.62)], [(0, 1, 2, 3)], [uv(PLASTER, *t) for t in ((0, 0), (1, 0), (.7, 1), (.3, 1))], [.85, .85, 1.12, 1.12], smooth=False)
            sch_poly(mb, [Vector((p[0], p[1], zb+.09)), Vector((bx+(p[0]-bx)*.25, -.03, zb+.64))], .028, '#39665C')
        sch_poly(mb, [Vector((x, y, zb+.08)) for x, y in top], .032, '#39665C')
        with put(mb, .42, 0, 2.45): lst_wall_lantern(mb, R)
        with put(mb, -1.45, 0, 2.45): lst_wall_lantern(mb, R)
        sch_ivy(mb, R, -3.0, 0, 3.6)
        sch_planter(mb, R, -2.2, -.30, .0, 1.1, .34, .36, '#8A6ACB', .22)
        with put(mb, -2.2, -.2, 3.52): sch_planter(mb, R, 0, 0, 0, 1.15, .24, .16, '#D8D0E8', .14)
    sch_shell(mb, R, -X, X, -Y, Y, Z, front)
    sch_floor(mb, R, -X, X, -Y, Y, Z)
    B = [((-X, -Y, -.3), (X, Y, Z)), ((.75, -Y-.66, 2.75), (2.95, -Y, 5.6))]
    B += sch_side_parapets(mb, R, -Y+.12, Y-.12)
    B.append(sch_parapet(mb, R, (-X+.12, -Y+.12), (X-.12, -Y+.12), Z))
    B += sch_bridges(mb, R)
    # torretta d'osservazione ottagona
    cx, cy, r, zt = -1.75, -1.33, 1.22, 8.85
    for i in range(8):
        a = math.pi*(2*i+1)/8; a2 = math.pi*(2*i+3)/8; p = (cx+r*math.cos(a), cy+r*math.sin(a)); q_ = (cx+r*math.cos(a2), cy+r*math.sin(a2)); L_ = math.dist(p, q_)
        with put(mb, p[0], p[1], 0, math.degrees(math.atan2(q_[1]-p[1], q_[0]-p[0]))):
            lwall(mb, 0, L_, Z, zt, [(L_/2, .28, [(Z+.85, Z+1.65)])], .98 if i % 2 else 1.06)
            sch_win(mb, R, L_/2, .28, Z+.85, Z+1.65, i not in (2, 3), .16, .10, inside='lantern')
            lbox(mb, -.09, .09, -.10, .05, Z, zt-.1, 1.12)
            lcourse(mb, -.05, L_+.05, Z, ((.24, .09),)); lcourse(mb, -.05, L_+.05, zt-.22, ((.12, .10), (.14, .20)))
    with put(mb, cx, cy, 0): sch_dome(mb, R, r*1.02, 1.55, 16, zt+.04)
    B.append(((cx-r+.1, cy-r+.1, Z), (cx+r-.1, cy+r-.1, zt+1.2)))
    # terrazzino posteriore rialzato con quattro gradini di pietra
    ph = .8
    for i in range(4): lbox(mb, -.55+.32*i, -.55+.32*(i+1)+.01, SCH_BY1+.20, Y-.28, Z, Z+ph*(i+1)/4, .88+.06*(i % 2))
    lbox(mb, .73, X-.30, SCH_BY1+.20, Y-.28, Z, Z+ph-.10, .92); sch_floor(mb, R, .73, X-.28, SCH_BY1+.18, Y-.26, Z+ph, .1)
    lcourse(mb, .73, X-.30, Z+ph-.22, ((.12, .0),))
    B += [((-.55, SCH_BY1+.2, Z), (.73, Y-.28, Z), Z, Z+ph, 0), ((.73, SCH_BY1+.2, Z), (X-.28, Y-.28, Z+ph))]
    with tint(mb, SCH_IRON):
        iron_rail(mb, R, (.76, SCH_BY1+.24, Z+ph), (X-.34, SCH_BY1+.24, Z+ph), .85, .18)
        iron_rail(mb, R, (.76, Y-.34, Z+ph), (X-.34, Y-.34, Z+ph), .85, .18)
    sch_telescope(mb, R, 2.1, 2.05, Z+ph)
    sch_armillary(mb, R, 2.2, -1.65, Z); B.append(((1.98, -1.87, Z), (2.42, -1.43, Z+1.1)))
    sch_table(mb, R, .55, -1.55, Z, 1.0, .6); sch_seat(mb, R, .55, -2.15, Z); B.append(((.05, -1.85, Z), (1.05, -1.25, Z+.82)))
    sch_planter(mb, R, -2.2, 2.3, Z, 1.6, .42, .4, '#E8D070', .34); B.append(((-3.0, 2.08, Z), (-1.4, 2.5, Z+.45)))
    with put(mb, cx, cy-r*.93, Z+2.0): sch_hung(mb, R, .75, -.25, .15, .12, .8)
    stack(mb, R, 2.75, 2.35, Z, Z+2.3, .26, 2)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, B

# ----- casa B: il filologo (torre-studio e pergola)
def arch_scholar_b(R):
    """Casa del filologo: piano terra con bottega di libri ad arco, piano alto a lesene, torre-studio a sinistra con terrazza a quota 9, scala di pietra
    dal tetto, pergola col glicine dietro la passerella."""
    mb = MB(); X, Y, Z = SCH_X, SCH_Y, SCH_Z; tx, ZT = -1.15, 9.0
    def front():
        lwall(mb, -X, X, -.3, Z, [(-2.1, .62, [(1.05, 2.0), (3.6, 4.9)]), (.35, 1.0, [(.85, 1.65)]), (2.45, .55, [(-.3, 2.0)])])
        sch_win(mb, R, -2.1, .62, 1.05, 2.0, True); sch_win(mb, R, -2.1, .62, 3.6, 4.9, True, shut=True)
        sch_door(mb, R, 2.45, .55, 2.0, '#7A3A2E')
        # vetrina dei libri: vano profondo con scaffali
        lst_reveal(mb, .35, 1.0, .85, 1.65, .55, .7, .22)
        with tint(mb, '#A8733E'): quad(mb, [(-.7, .54, .85), (1.4, .54, .85), (1.4, .54, 2.7), (-.7, .54, 2.7)], PLASTER, .75)
        sch_shelves(mb, R, -.55, 1.25, .9, 2.15, .24, 3, .53)
        sch_hung(mb, R, .35, .2, 2.62, .12, .8)
        lbox(mb, -.85, 1.55, -.34, .10, .70, .85, 1.16)
        for i, x in enumerate((-.45, .05, 1.0)):
            for j in range(2+i % 2): sch_book(mb, R, x, -.14, .85+.062*j, R.uniform(-15, 15))
        with tint(mb, SCH_IRON):
            for x in (-.3, .35, 1.0): sch_bar(mb, (x, .04, .85), (x, .04, 1.65+math.sqrt(1-(x-.35)**2)), .014)
            sch_bar(mb, (-.65, .04, 1.65), (1.35, .04, 1.65), .014)
        # piano alto: tre finestre strette tra lesene
        lwin = (-.2, .75, 1.70, 2.65)
        for c in lwin[2:]:
            lbox(mb, c-.30, c+.30, -.09, .02, 3.55, 5.35, 1.0); lbox(mb, c-.36, c+.36, -.18, .02, 3.42, 3.56, 1.14); lbox(mb, c-.36, c+.36, -.18, .02, 5.30, 5.46, 1.14)
        for x in (-.75, .25, 1.25, 2.22, 3.15):
            lbox(mb, x-.11, x+.11, -.20, .02, 3.3, Z-.45, 1.08); lbox(mb, x-.16, x+.16, -.25, .02, 3.20, 3.38, 1.14); lbox(mb, x-.17, x+.17, -.27, .02, Z-.55, Z-.38, 1.16)
        for c in (-.25, .75, 1.73, 2.69):
            with put(mb, 0, -.10, 0):
                n = 8; hw = .27; zs = 4.75; out = [(c-hw, 3.85), (c+hw, 3.85)]+arc(c, hw, zs, n)[::-1]
                if c == 1.73: sch_pane(mb, [(x, -.01, z) for x, z in out], False)
                else: hall_glow(mb, [out[0]]+out[2:][::-1]+[out[1]], c, 4.2+.35*math.sin(c*5), -.01)
                with tint(mb, '#4A3528'):
                    sch_lattice(mb, c, hw-.02, 3.85, zs, -.04, .24); sch_poly(mb, [Vector((x, -.05, z)) for x, z in out+[out[0]]], .045, '#4A3528')
                with tint(mb, SCH_GOLD): lathe(mb, [(0, -.06, .8), (.06, 0, 1.2), (0, .06, 1.)], PLASTER, c=(c, .05, zs+hw+.17), n=8)
            lbox(mb, c-.36, c+.36, -.26, .02, 3.70, 3.84, 1.14)
        lcourse(mb, -X, X, 3.05, ((.10, .08), (.11, .17))); lcourse(mb, -X, X, Z-.32, ((.14, .14), (.20, .30)))
        roof_face(mb, R, lambda u, v: Vector((lerp(-.85, 3.35, u), lerp(-.82, -.04, v), 2.90+.48*v-.05*math.sin(math.pi*v))), 'slate', AROOF, su=.32, sv=.26, T=.08, curved=1)
        with tint(mb, SCH_WOOD):
            for x in (-.72, 1.62, 3.22): rod(mb, R, (x, -.02, 2.45), (x, -.68, 2.86), .045)
        with put(mb, -X, 0, 0): sch_blocks(mb, R, 2*X, .4, 5.8, 16, [(.2, 2.6, .7, 5.7), (2.5, 6.8, .5, 5.7)])
        lbox(mb, -X, X, -.09, .02, -.3, .30, .9)
        wall_banner(mb, R, -.95, 5.55, 2.0, .62, -.50)
        with put(mb, 1.62, 0, 2.45): lst_wall_lantern(mb, R)
        sch_ivy(mb, R, 3.15, 0, 3.0, .45)
        for x, col in ((-3.0, '#D86A50'), (3.1, '#E8D070')): sch_planter(mb, R, x, -.26, .0, .5, .34, .42, col, .24)
    sch_shell(mb, R, -X, X, -Y, Y, Z, front)
    sch_floor(mb, R, -X, X, -Y, Y, Z)
    B = [((-X, -Y, -.3), (X, Y, Z))]
    B += [sch_parapet(mb, R, (tx+.2, -Y+.12), (X-.12, -Y+.12), Z), sch_parapet(mb, R, (X-.12, -Y+.12), (X-.12, SCH_BY0-.16), Z),
          sch_parapet(mb, R, (X-.12, SCH_BY1+.16), (X-.12, Y-.12), Z), sch_parapet(mb, R, (-X+.12, SCH_BY1+.16), (-X+.12, Y-.12), Z),
          sch_parapet(mb, R, (-X+.12, Y-.12), (X-.12, Y-.12), Z, posts=False)]
    B += sch_bridges(mb, R)
    # torre-studio
    w = tx+X; d = Y+SCH_BY0-.02
    for k, (x, y, rz, wl) in enumerate(face_sides(-X, tx, -Y, -Y+d)):
        with put(mb, x, y, 0, rz):
            if k == 1: lwall(mb, 0, wl, Z, ZT, (), .95); sch_blocks(mb, R, wl, Z+.2, ZT-.4, 6)
            else:
                lwall(mb, 0, wl, Z, ZT, [(wl/2, .42, [(Z+.85, Z+1.6)])], 1.02 if k == 0 else .94)
                sch_win(mb, R, wl/2, .42, Z+.85, Z+1.6, k != 3, .22, .14, inside='lantern')
            lcourse(mb, 0, wl, ZT-.34, ((.14, .12), (.20, .26))); lcourse(mb, 0, wl, Z, ((.20, .08),))
    for x, sx in ((-X, -1), (tx, 1)):
        for y, sy in ((-Y, -1), (-Y+d, 1)): sch_quoins(mb, R, x, y, Z+.2, ZT-.34, sx, sy)
    sch_floor(mb, R, -X, tx, -Y, -Y+d, ZT)
    B.append(((-X, -Y, Z), (tx, -Y+d, ZT)))
    B += [sch_parapet(mb, R, (-X+.12, -Y+.12), (tx-.12, -Y+.12), ZT, .85), sch_parapet(mb, R, (-X+.12, -Y+.12), (-X+.12, -.14), ZT, .85, False),
          sch_parapet(mb, R, (-X+.12, -.14), (tx-.12, -.14), ZT, .85, False), sch_parapet(mb, R, (tx-.12, -Y+.12), (tx-.12, -1.35), ZT, .85)]
    # scala di pietra dalla terrazza alla torre: sale verso -X, lungo y in [-1,2; -0,15]
    x0, ya, yb, n = 2.35, -1.22, -.18, 13; run = (x0-tx)/n; rise = (ZT-Z)/n
    for i in range(n):
        a, b = x0-run*(i+1), x0-run*i; z = Z+rise*(i+1)
        lbox(mb, a, b-.012, ya+.02, yb, max(Z, z-.55), z-.055, .72); lbox(mb, a-.004, b+.035, ya, yb, z-.055, z, .9+.07*(i % 2))
    for y in (ya+.07, yb-.03):
        with tint(mb, SCH_IRON):
            iron_rail(mb, R, (x0-.05, y, Z+rise), (tx+.05, y, ZT), .85, .24)
    # arco di sostegno sotto la scala
    for i in range(L3(9, 7, 5)):
        a = math.pi/2*(i+.5)/L3(9, 7, 5)
        with put(mb, tx+1.55*math.sin(a), ya+.02, Z+1.55*math.cos(a)-.05, 0, 0, math.degrees(a)): lbox(mb, -.14, .14, -.07, .05, -.10, .08, 1.12)
    B.append(((tx, ya, Z-.1), (x0, yb, Z), ZT, Z, 0))
    # sopra la torre: leggio, globo, stendino di bandiera
    sch_globe(mb, R, -2.55, -2.0, ZT, .32); sch_seat(mb, R, -1.75, -2.1, ZT); sch_planter(mb, R, -2.9, -.55, ZT, .5, .4, .36, '#D8D0E8', .34)
    B.append(((-2.85, -2.3, ZT), (-2.25, -1.7, ZT+1.3)))
    with tint(mb, SCH_IRON):
        lst_bar(mb, (-3.15, -2.55, ZT), (-3.15, -2.55, ZT+2.5), .03); lst_bar(mb, (-3.15, -2.55, ZT+2.45), (-2.55, -2.55, ZT+2.45), .016)
    sch_hung(mb, R, -2.55, -2.55, ZT+2.45, .2, 1.0)
    # pergola dietro la passerella
    pz = Z+2.25
    with tint(mb, SCH_WOOD):
        for x in (-2.95, -.9, 1.15, 3.0):
            for y in (SCH_BY1+.25, Y-.38): plank(mb, R, (x, y, (Z+pz)/2), (.13, .13, pz-Z), long=2)
            plank(mb, R, (x, (SCH_BY1+Y)/2-.06, pz+.05), (.11, Y-SCH_BY1+.1, .13), long=1)
        for y in (SCH_BY1+.25, Y-.38): plank(mb, R, (0, y, pz-.09), (6.3, .10, .13))
        for i in range(L3(14, 9, 4)): plank(mb, R, (lerp(-3.0, 3.05, i/(L3(14, 9, 4)-1)), (SCH_BY1+Y)/2-.06, pz), (.07, Y-SCH_BY1+.25, .06), long=1)
    for x, y, rx in ((-2.3, 2.3, .8), (-.6, 1.9, .65), (1.5, 2.35, .9), (2.7, 1.85, .55)):
        leaves(mb, R, Vector((x, y, pz+.22)), Vector((rx, .45, .16)), L3(60, 24, 8), s=L3(.12, .18, .32))
        if C.lod < 2:
            with tint(mb, '#9A7AD0'):
                for _ in range(L3(5, 2, 0)):
                    px, py = x+R.uniform(-rx, rx)*.8, y+R.uniform(-.35, .35)
                    for j in range(4): sch_bloom(mb, px, py, pz-.02-.09*j, .07-.011*j)
    sch_table(mb, R, .2, 2.05, Z, 1.5, .55); sch_seat(mb, R, -.95, 2.05, Z); sch_seat(mb, R, 1.35, 2.05, Z)
    B.append(((-.55, 1.77, Z), (.95, 2.33, Z+.82)))
    sch_hung(mb, R, -1.9, 2.0, pz-.1, .2, .85); sch_hung(mb, R, 2.1, 2.0, pz-.1, .25, .85)
    sch_planter(mb, R, 2.3, -2.3, Z, 1.2, .4, .38, '#D86A50', .3); B.append(((1.7, -2.5, Z), (2.9, -2.1, Z+.42)))
    stack(mb, R, -2.7, 2.35, Z, Z+3.0, .28, 2)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, B

# ----- casa C: i cartografi (scala esterna a due rampe, lucernaio e altana di rame)
def arch_scholar_c(R):
    """Casa dei cartografi, arretrata: davanti la scala di pietra a due rampe dalla strada al tetto; sulla terrazza lucernaio di vetro, altana col
    tetto di rame, banco delle mappe e fogli stesi."""
    mb = MB(); X, Y, Z = SCH_X, SCH_Y, SCH_Z; yf = -1.0
    def front():
        lwall(mb, -X, X, -.3, Z, [(-2.72, .48, [(-.3, 1.75)]), (-.9, .72, [(.9, 1.6), (4.0, 4.9)]), (1.0, .72, [(.9, 1.6), (4.0, 4.9)]), (2.75, .42, [(4.0, 5.1)])])
        sch_door(mb, R, -2.72, .48, 1.75, '#2F5A78', .28)
        for c in (-.9, 1.0): sch_win(mb, R, c, .72, .9, 1.6, True); sch_win(mb, R, c, .72, 4.0, 4.9, c < 0)
        sch_win(mb, R, 2.75, .42, 4.0, 5.1, True)
        lcourse(mb, -X, X, Z-.32, ((.14, .14), (.20, .28)))
        for c in (-X+.14, .05, X-.14): lbox(mb, c-.14, c+.14, -.14, .02, -.3, Z-.32, 1.1)
        with put(mb, -X, 0, 0): sch_blocks(mb, R, 2*X, .4, 5.8, 14, [(.1, 6.6, .6, 2.5), (1.5, 6.6, 3.7, 5.8)])
        with put(mb, -1.85, 0, 2.55): lst_wall_lantern(mb, R)
    sch_shell(mb, R, -X, X, yf, Y, Z, front, back_wins=((1.9, 1.0, 2.2), (4.9, 1.0, 2.2), (1.9, 4.0, 5.1), (4.9, 4.0, 5.1)))
    sch_floor(mb, R, -X, X, yf, Y, Z)
    B = [((-X, yf, -.3), (X, Y, Z))]
    # corte e scala: rampa esterna (y -3..-2) da ovest a est fino a 3,2; pianerottolo; rampa interna (y -2..-1) da est a ovest fino a 6,4
    n = 16; xa, xb, mid = -2.2, 2.2, 3.2; run = (xb-xa)/n; rise = mid/n
    for i in range(n):
        a, b = xa+run*i, xa+run*(i+1); z = rise*(i+1)
        lbox(mb, a+.006, b+.01, -2.94, -2.02, -.3, z-.06, .74+.08*((i//2) % 2)); lbox(mb, a-.035, b+.004, -3.0, -2.0, z-.06, z, .9+.07*(i % 2))
        a, b = xb-run*(i+1), xb-run*i; z = mid+rise*(i+1)
        lbox(mb, a, b-.006, -1.97, -1.02, z-.46, z-.06, .76); lbox(mb, a-.004, b+.035, -2.0, -1.0, z-.06, z, .9+.07*(i % 2))
    for x0, x1, y0, z in ((xb, X, -3.0, mid), (-X, xa, -2.0, Z)):
        sch_floor(mb, R, x0, x1, y0, yf, z, .1); lbox(mb, x0, x1, y0, yf, z-.30, z-.09, .92)
        with put(mb, 0, y0, 0): lcourse(mb, x0, x1, z-.22, ((.14, .08),))
    # pilastri dei pianerottoli, con arco
    for x in (xb+.16, X-.16): lbox(mb, x-.16, x+.16, -3.0, -2.68, -.3, mid-.3, 1.06); lbox(mb, x-.21, x+.21, -3.04, -2.64, mid-.46, mid-.3, 1.16)
    lbox(mb, -X, -X+.34, -2.0, -1.66, -.3, Z-.3, 1.06); lbox(mb, -X-.04, -X+.40, -2.05, -1.60, Z-.5, Z-.3, 1.16)
    with tint(mb, SCH_WOOD):
        rod(mb, R, (-X+.2, -1.8, Z-1.3), (xa-.1, -1.8, Z-.25), .06)
    for y, a, b in ((-2.94, (xa+.05, 0+rise), (xb, mid)), (-1.95, (xb, mid+rise), (xa, Z))):
        with tint(mb, SCH_IRON): iron_rail(mb, R, (a[0], y, a[1]), (b[0], y, b[1]), .88, .22)
    with tint(mb, SCH_IRON):
        iron_rail(mb, R, (xb, -2.94, mid), (X-.06, -2.94, mid), .9, .2); iron_rail(mb, R, (X-.06, -2.94, mid), (X-.06, -1.05, mid), .9, .2)
        iron_rail(mb, R, (-X+.06, -1.95, Z), (xa, -1.95, Z), .9, .2); iron_rail(mb, R, (-X+.06, -1.95, Z), (-X+.06, -1.0, Z), .9, .2)
    B += [((xa, -3.0, -.3), (xb, -2.0, -.3), 0., mid, 0), ((xb, -3.0, -.3), (X, yf, mid)), ((xa, -2.0, mid-.4), (xb, yf, mid-.4), Z, mid, 0), ((-X, -2.0, Z-.3), (xa, yf, Z)),
          ((xa, -3.02, -.3), (xb, -2.96, -.3), .95, mid+.95, 0), ((xb, -3.02, mid), (X, -2.92, mid+.95)), ((X-.1, -3.0, mid), (X, -1.0, mid+.95)),
          ((-X, -2.0, Z), (xa, -1.92, Z+.95)), ((-X, -2.0, Z), (-X+.1, -1.0, Z+.95)),
          ((xa, -2.02, mid-.4), (xb, -1.97, mid-.4), Z+.95, mid+.95, 0), ((-X, -2.0, -.3), (-X+.34, -1.66, Z-.3))]
    sch_planter(mb, R, 2.75, -2.45, .0, .7, .4, .4, '#D86A50', .3); sch_planter(mb, R, -3.0, -2.6, .0, .55, .4, .4, '#D8D0E8', .34)
    B += sch_side_parapets(mb, R, yf+.12, Y-.12)
    B.append(sch_parapet(mb, R, (xa+.1, yf+.12), (X-.12, yf+.12), Z))
    B.append(sch_parapet(mb, R, (-X+.12, Y-.12), (X-.12, Y-.12), Z, posts=False))
    B += sch_bridges(mb, R)
    # lucernaio a due falde di vetro sul fondo
    lx0, lx1, ly0, ly1, zb, zr = -2.9, -.3, 1.62, 2.55, Z+.45, Z+1.15; ym = (ly0+ly1)/2
    lbox(mb, lx0, lx1, ly0, ly1, Z, zb, .98); lbox(mb, lx0-.06, lx1+.06, ly0-.06, ly1+.06, zb-.08, zb+.03, 1.14)
    k = 5
    for i in range(k):
        a, b = lerp(lx0, lx1, i/k), lerp(lx0, lx1, (i+1)/k)
        sch_pane(mb, [(a, ly0, zb), (b, ly0, zb), (b, ym, zr), (a, ym, zr)], i % 2 == 0, '#D89A48' if i % 2 == 0 else None)
        sch_pane(mb, [(b, ly1, zb), (a, ly1, zb), (a, ym, zr), (b, ym, zr)], i % 2 == 1, '#D89A48' if i % 2 == 1 else None)
    for i in range(k+1):
        x = lerp(lx0, lx1, i/k); sch_poly(mb, [Vector((x, ly0, zb+.02)), Vector((x, ym, zr+.02)), Vector((x, ly1, zb+.02))], .028, '#39665C')
    sch_poly(mb, [Vector((lx0-.05, ym, zr+.04)), Vector((lx1+.05, ym, zr+.04))], .05, '#4F8C7E')
    for x in (lx0, lx1):
        tri = [(x, ly0, zb), (x, ly1, zb), (x, ym, zr)]; sch_pane(mb, tri, True, '#B8803C'); sch_pane(mb, tri[::-1], True, '#B8803C')
    B.append(((lx0, ly0, Z), (lx1, ly1, zr)))
    # altana ottagonale di rame nell'angolo est
    cx, cy, r, ph = 2.2, 2.0, .72, 2.3
    with tint(mb, SCH_WOOD):
        for sx in (-1, 1):
            for sy in (-1, 1):
                plank(mb, R, (cx+sx*.55, cy+sy*.48, Z+ph/2), (.12, .12, ph), long=2)
                rod(mb, R, (cx+sx*.55, cy+sy*.48, Z+ph-.45), (cx+sx*.20, cy+sy*.48, Z+ph-.04), .04)
        for sy in (-1, 1): plank(mb, R, (cx, cy+sy*.48, Z+ph), (1.35, .13, .15)); plank(mb, R, (cx+sy*.55, cy, Z+ph), (.13, 1.1, .15), long=1)
    with put(mb, cx, cy, 0): sch_dome(mb, R, .86, .85, 8, Z+ph+.14)
    sch_hung(mb, R, cx, cy, Z+ph-.05, .2, 1.0); sch_seat(mb, R, cx+.1, cy, Z)
    for sx in (-1, 1):
        for sy in (-1, 1): B.append(((cx+sx*.55-.07, cy+sy*.48-.07, Z), (cx+sx*.55+.07, cy+sy*.48+.07, Z+ph)))
    # banco delle mappe, rotoli, mappe stese su un filo
    sch_table(mb, R, -1.25, -.52, Z, 1.25, .55); B.append(((-1.88, -.8, Z), (-.62, -.25, Z+.82)))
    for i in range(5):
        with put(mb, -.28+R.uniform(-.05, .05), -.55+.07*(i % 3), Z+.07+.11*(i//3), 90+R.uniform(-8, 8), 90), tint(mb, '#E2D2A8'): lathe(mb, [(.055, -.32, .7), (.058, .32, 1.1), (.02, .34, .6)], PLASTER, n=L3(9, 6, 4))
    sch_globe(mb, R, 1.0, -.45, Z, .28); B.append(((.75, -.7, Z), (1.25, -.2, Z+1.2)))
    with tint(mb, SCH_WOOD):
        for x in (-.05, 1.3): rod(mb, R, (x, 2.45, Z), (x, 2.45, Z+2.0), .04)
    cord(mb, [Vector((-.05, 2.45, Z+1.95)), Vector((.6, 2.45, Z+1.82)), Vector((1.3, 2.45, Z+1.95))], .012, ROPE)
    for i, x in enumerate((.28, .92)):
        with put(mb, x, 2.44, Z+1.84):
            cloth(mb, R, .52, .72+.12*i, '#E6D6AC', .04)
    sch_planter(mb, R, 2.55, -.48, Z, .9, .36, .36, '#E8D070', .28); B.append(((2.1, -.68, Z), (3.0, -.28, Z+.4)))
    stack(mb, R, .55, 2.3, Z, Z+1.5, .24, 2)
    with put(mb, 0, yf, 0): sch_ivy(mb, R, 3.05, mid, 5.9, .45)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, B

# ----- sala di copia
def sch_desk(mb, R, x, y, z, k=0):
    """Scrivania da copista vista di fianco: piano inclinato, pergamena, calamaio, penna d'oca, candela e sgabello."""
    with put(mb, x, y, z):
        with tint(mb, SCH_WOOD if k % 3 else '#8A6040'):
            for sg in (-1, 1):
                cut_box(mb, -.385, -.295, sg*.34-.035, sg*.34+.035, .84, .84, .9); cut_box(mb, .295, .385, sg*.34-.035, sg*.34+.035, 1.0, 1.0, .9)
                cut_box(mb, -.34, .34, sg*.34-.03, sg*.34+.03, .175, .07, .85)
            plank(mb, R, (0, 0, .46), (.66, .70, .05), long=1)
        with put(mb, 0, 0, .99, 0, 0, -17):
            with tint(mb, SCH_WOOD): plank(mb, R, (0, 0, 0), (.86, .82, .07), long=1); plank(mb, R, (-.42, 0, .06), (.05, .82, .05), long=1)
            with tint(mb, '#F0E4C4'): cut_box(mb, -.30, .18, -.28, .14, .052, .012, 1.1, .002)
            if C.lod == 0:
                with tint(mb, '#6A5038'):
                    for i in range(6): cut_box(mb, -.24+.07*i, -.22+.07*i, -.23, .08-.04*(i % 3 == 2), .056, .003, 1., .0005)
            with tint(mb, '#EBDFC0'): cut_box(mb, -.20, .22, .20, .34, .075, .035, 1., .004)
        with tint(mb, '#27324E'): lathe(mb, [(.04, 0, .8), (.055, .05, 1.1), (.025, .10, .9), (.035, .12, 1.)], PLASTER, c=(.36, -.30, 1.14), n=L3(8, 6, 4))
        with tint(mb, '#F2ECDA'):
            rod(mb, R, (.36, -.30, 1.24), (.46, -.34, 1.50), .008)
            mb.add([(.39, -.31, 1.32), (.50, -.36, 1.50), (.47, -.35, 1.57), (.41, -.32, 1.44)], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)
        sch_candle(mb, R, .36, .30, 1.14, .18-.04*(k % 3))
        sch_seat(mb, R, -.72, .02*(k % 3-1), 0, .20, .52)
        for i in range(k % 3): sch_book(mb, R, .05, .0, .49+.062*i, R.uniform(-25, 25))

def sch_vault_pt(x, a, ry, v, z): return Vector((x, -ry*math.cos(a), z+v*math.sin(a)))

def arch_copy_hall(R):
    """Sala di copia, 16,6 x 8 m: cinque grandi arcate vetrate sul fronte con le scrivanie in vista, contrafforti con guglie, volta a botte di vetro e
    ferro con lanternino di rame, testate con la grande lunetta."""
    mb = MB(); X, Y, H = 7.9, 3.6, 4.6; T = .42
    bays = (-6.0, -3.0, 0.0, 3.0, 6.0); hw, zs = 1.18, 2.85
    def facade(sill, door, k=1.):
        lwall(mb, -X, X, -.3, H, [(c, hw, [(-.3 if c == door else sill, zs)]) for c in bays], k)
    with put(mb, 0, -Y, 0):
        facade(.55, 0.0)
        with put(mb, 0, T, 0, 180): facade(.55, 0.0, .8)
        for c in bays:
            sill = -.3 if c == 0 else .55
            lst_reveal(mb, c, hw, sill, zs, T, .66, .27, L3(14, 9, 5))
            y = .22
            with tint(mb, '#4A3528'):                                                             # telaio: montanti sottili, traverse, raggiera
                sch_poly(mb, [Vector((x, y, z)) for x, z in [(c-hw+.05, sill)]+arc(c, hw-.05, zs, L3(14, 9, 5))+[(c+hw-.05, sill)]], .065, '#4A3528')
                for t in ((-.39, .39) if c else (-.62, .62)): cut_box(mb, c+t-.03, c+t+.03, y-.03, y+.03, zs+math.sqrt(hw*hw-t*t), zs+math.sqrt(hw*hw-t*t)-max(0, sill), 1.)
                cut_box(mb, c-hw, c+hw, y-.04, y+.04, zs+.04, .09, 1.)
                if c: cut_box(mb, c-hw, c+hw, y-.03, y+.03, 1.55, .05, 1.)
            with tint(mb, SCH_IRON):
                for a in (1, 2, 3, 4, 5): lst_bar(mb, (c, y, zs+.04), (c-(hw-.06)*math.cos(math.pi*a/6), y, zs+(hw-.06)*math.sin(math.pi*a/6)), .016)
                sch_poly(mb, [Vector((x, y, z)) for x, z in arc(c, hw*.55, zs+.04, L3(10, 7, 4))], .018, SCH_IRON)
            if c:
                lbox(mb, c-hw-.12, c+hw+.12, -.24, T, sill-.20, sill, 1.14)
        lbox(mb, -1.5, 1.5, -.85, 0, -.3, .09, .95); lbox(mb, -1.8, 1.8, -1.15, -.85, -.3, .04, .9)
        for i, c in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):                                 # contrafforti con guglie
            buttress(mb, c, 0, .46, ((-.3, 2.2, .62), (2.2, H-.15, .38)))
            lbox(mb, c-.30, c+.30, -.20, .02, H, H+.85, 1.04); pinnacle(mb, c, -.06, H+.82, .62)
        lcourse(mb, -X, X, H-.28, ((.14, .12), (.14, .26), (.16, .40)))
        for i in range(L3(36, 24, 10)): c = lerp(-X+.2, X-.2, i/(L3(36, 24, 10)-1)); lbox(mb, c-.07, c+.07, -.20, 0, H-.46, H-.29, .96)
        for c in (-4.5, 4.5): wall_banner(mb, R, c, H-.45, 2.3, .66, -.92)
        for c in (-1.5, 1.5):
            with put(mb, c, -.62, 2.75): lst_wall_lantern(mb, R)
        for c in (-6.0, -3.0, 3.0, 6.0): sch_planter(mb, R, c, -.34, .0, 1.5, .34, .30, ('#D8D0E8', '#8A6ACB', '#E8D070', '#D86A50')[int(c+6)//3 % 4], .2)
    # parapetto sopra il cornicione
    for y in (-Y+.14, Y-.14):
        for a, b in zip((-7.5, -4.5, -1.5, 1.5, 4.5), (-4.5, -1.5, 1.5, 4.5, 7.5)): sch_parapet(mb, R, (a+.34, y), (b-.34, y), H+.04, .6, False)
    # retro: muro cieco con monofore alte
    with put(mb, X, Y, 0, 180):
        lwall(mb, 0, 2*X, -.3, H, [(X+c, .55, [(2.7, 3.45)]) for c in bays], .9)
        for c in bays: sch_win(mb, R, X+c, .55, 2.7, 3.45, True, .26, .18, inside='lantern')
        for i in range(6): buttress(mb, X-7.5+3*i, 0, .46, ((-.3, 2.2, .55), (2.2, H-.15, .32)))
        lcourse(mb, 0, 2*X, H-.28, ((.14, .12), (.14, .26), (.16, .40)))
        sch_blocks(mb, R, 2*X, .4, 2.4, 30)
    # interno: pavimento, pareti calde, scaffali, pedana, scrivanie
    lface(mb, [(-X, -Y, .02), (X, -Y, .02), (X, Y, .02), (-X, Y, .02)], .55, 'xy')
    with tint(mb, '#8A6444'):
        for i in range(L3(16, 10, 4)):
            m = L3(16, 10, 4); plank(mb, R, (0, lerp(-Y+T, Y-T, (i+.5)/m), .05), (2*X-.6, (2*Y-2*T)/m-.012, .06))
    yb = Y-.30
    with tint(mb, SCH_PL):
        quad(mb, [(-X+.3, yb, 0), (X-.3, yb, 0), (X-.3, yb, H), (-X+.3, yb, H)], PLASTER, 1.)
        quad(mb, [(-X+.3, -Y+T, 0), (-X+.3, yb, 0), (-X+.3, yb, H), (-X+.3, -Y+T, H)], PLASTER, .8)
        quad(mb, [(X-.3, yb, 0), (X-.3, -Y+T, 0), (X-.3, -Y+T, H), (X-.3, yb, H)], PLASTER, .8)
    stacks = ((-7.4, -6.55), (-5.45, -3.55), (-2.45, -.55), (.55, 2.45), (3.55, 5.45), (6.55, 7.4))   # fra l'uno e l'altro le finestre calde, in asse con le arcate
    for a, b in stacks: sch_shelves(mb, R, a, b, .5, 2.55, .34, 4, yb)
    with tint(mb, SCH_WOOD):                                                                        # ballatoio con ringhiera e secondo ordine di scaffali
        for i in range(2): plank(mb, R, (0, yb-.22-.36*i, 2.72), (2*X-.6, .34, .10))
        for c in (-7.3, -4.5, -1.5, 1.5, 4.5, 7.3):
            plank(mb, R, (c, yb-.78, 1.40), (.16, .16, 2.66), long=2); rod(mb, R, (c, yb-.78, 2.1), (c, yb-.2, 2.66), .05)
        plank(mb, R, (0, yb-.82, 3.62), (2*X-.6, .09, .09))
        for i in range(L3(40, 24, 8)): x_ = lerp(-X+.4, X-.4, i/(L3(40, 24, 8)-1)); lst_bar(mb, (x_, yb-.82, 2.76), (x_, yb-.82, 3.60), .035)
    for a, b in stacks: sch_shelves(mb, R, a, b, 2.8, 4.35, .26, 3, yb)
    for c in (-6.0, -3.0, 0.0, 3.0, 6.0):
        for sill, zs in ((.75, 2.0), (3.0, 3.75)):
            top = arc(c, .40, zs, L3(8, 6, 4))
            sch_pane(mb, [(x, yb-.03, z) for x, z in [(c-.40, sill), (c+.40, sill)]+top[::-1]], False, '#8FB0CC')   # da dentro si vede il cielo, non un lume
            sch_poly(mb, [Vector((x, yb-.06, z)) for x, z in [(c-.42, sill)]+arc(c, .42, zs, L3(8, 6, 4))+[(c+.42, sill), (c-.42, sill)]], .045, SCH_WOOD2)
            sch_bar(mb, (c, yb-.07, sill), (c, yb-.07, zs+.40), .025, SCH_WOOD2); sch_bar(mb, (c-.40, yb-.07, zs), (c+.40, yb-.07, zs), .025, SCH_WOOD2)
    with put(mb, -2.2, yb-.5, 0): ladder_run(mb, R, (0, -.55, 0), (0, .08, 2.6))
    lbox(mb, -X+.35, -1.2, .75, 2.35, .0, .42, .8); lbox(mb, 1.2, X-.35, .75, 2.35, .0, .42, .8)
    for i, x in enumerate((-6.5, -4.3, -2.3, 2.6, 4.7, 6.6)): sch_desk(mb, R, x, 1.45, .42, i+1)
    for i, x in enumerate((-6.6, -5.0, -3.2, 2.4, 4.0, 5.9)): sch_desk(mb, R, x, -1.55+.25*(i % 2), .08, i)
    # leggio del maestro in fondo al passaggio centrale
    lbox(mb, -.9, .9, 1.35, 2.3, .0, .30, .85); lbox(mb, -.7, .7, 1.6, 2.3, .30, .55, .9)
    sch_desk(mb, R, .25, 1.95, .55, 2)
    with tint(mb, '#8A3E36'): cut_box(mb, -.5, .5, -Y+.5, 1.3, .09, .012, 1., .002)
    for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
        sch_hung(mb, R, x, -.45, H+.1, 1.75+(.15 if x else 0), 1.35)
        with tint(mb, SCH_IRON): lst_bar(mb, (x+1.5, -Y+.2, H+.06), (x+1.5, Y-.2, H+.06), .03); lst_bar(mb, (x, -.45, H+.08), (x+1.5, -.45, H+.08), .02)
    for x in (-4.5, -1.5, 1.5, 4.5): sch_hung(mb, R, x, 1.0, H, 1.5, 1.0)
    for c in (-7.3, -4.5, -1.5, 1.5, 4.5, 7.3):                                                   # lanterne sui montanti del ballatoio
        with put(mb, c, yb-.98, 1.85): lantern_box(mb, R, .09, .13, .28)
    # volta a botte di vetro
    ry, V, z0 = Y-.34, 2.75, H+.06; nx, na = L3(16, 16, 8), L3(10, 8, 4); xe = X-.28
    for i in range(nx):
        xa, xb = -xe+2*xe*i/nx, -xe+2*xe*(i+1)/nx
        for j in range(na):
            a0, a1 = math.pi*j/na, math.pi*(j+1)/na; q = [sch_vault_pt(xa, a0, ry, V, z0), sch_vault_pt(xb, a0, ry, V, z0), sch_vault_pt(xb, a1, ry, V, z0), sch_vault_pt(xa, a1, ry, V, z0)]
            lit = i % 4 in (1, 2) and (j in (0, na-1) or j in (1, na-2) and i % 8 in (1, 6))
            sch_pane(mb, q, lit, ('#E0A048' if (i+j) % 2 else '#C08438') if lit else ('#8FB0CC' if (i+j) % 2 else '#A6C4D8'))
            with tint(mb, '#8A6A48'): mb.add([sch_vault_pt(x_, a_, ry-.035, V-.035, z0) for x_, a_ in ((xa, a1), (xb, a1), (xb, a0), (xa, a0))], [(0, 1, 2, 3)], [uv(PLASTER, .2, .2), uv(PLASTER, .8, .2), uv(PLASTER, .8, .8), uv(PLASTER, .2, .8)], [.8]*4, smooth=False)
    for i in range(nx+1):
        x = -xe+2*xe*i/nx; thick_ = i % 4 == 0
        sch_poly(mb, [sch_vault_pt(x, math.pi*j/na, ry+.03, V+.03, z0) for j in range(na+1)], .075 if thick_ else .030, '#2F3440' if thick_ else '#46505E')
    for j in range(0, na+1, 1):
        if j in (na//2,): continue
        sch_poly(mb, [sch_vault_pt(x, math.pi*j/na, ry+.02, V+.02, z0) for x in (-xe, 0, xe)], .055 if j in (0, na) else .026, '#46505E')
    # lanternino di colmo col cappello di rame
    lz = z0+V-.06; lx = 5.2
    for sg in (-1, 1):
        k = L3(14, 10, 4)
        for i in range(k):
            a, b = -lx+2*lx*i/k, -lx+2*lx*(i+1)/k; p = [(a, sg*.55, lz-.12), (b, sg*.55, lz-.12), (b, sg*.55, lz+.55), (a, sg*.55, lz+.55)]
            sch_pane(mb, p if sg < 0 else p[::-1], i % 3 != 1)
            sch_bar(mb, (a, sg*.57, lz-.12), (a, sg*.57, lz+.55), .035, '#39665C')
        sch_bar(mb, (lx, sg*.57, lz-.12), (lx, sg*.57, lz+.55), .035, '#39665C')
        for z in (lz-.08, lz+.55): sch_bar(mb, (-lx, sg*.57, z), (lx, sg*.57, z), .05, '#39665C')
        n = L3(12, 8, 4)
        for i in range(n):
            a, b = -lx-.2+(2*lx+.4)*i/n, -lx-.2+(2*lx+.4)*(i+1)/n; p = [(a, sg*.75, lz+.55), (b, sg*.75, lz+.55), (b, 0, lz+1.08), (a, 0, lz+1.08)]
            with tint(mb, SCH_COPPER[(i*3+(sg > 0)) % 4]):
                mb.add(p if sg < 0 else p[::-1], [(0, 1, 2, 3)], [uv(PLASTER, .2, .2), uv(PLASTER, .8, .2), uv(PLASTER, .8, .8), uv(PLASTER, .2, .8)], [.9, .9, 1.1, 1.1] if sg < 0 else [1.1, 1.1, .9, .9], smooth=False)
            sch_poly(mb, [Vector((a, sg*.76, lz+.56)), Vector((a, 0, lz+1.11))], .028, '#39665C')
    for sx in (-1, 1):
        p = [(sx*lx, -.55, lz-.12), (sx*lx, .55, lz-.12), (sx*lx, .55, lz+.55), (sx*lx, 0, lz+1.0), (sx*lx, -.55, lz+.55)]
        sch_pane(mb, p if sx > 0 else p[::-1], True)
        with put(mb, sx*(lx+.1), 0, lz+1.05): sch_bar(mb, (0, 0, 0), (0, 0, .8), .03, SCH_GOLD)
        with tint(mb, SCH_GOLD): lathe(mb, [(0, -.12, .8), (.12, 0, 1.2), (0, .12, 1.)], PLASTER, c=(sx*(lx+.1), 0, lz+1.45), n=L3(10, 8, 5))
    sch_poly(mb, [Vector((-lx-.25, 0, lz+1.12)), Vector((lx+.25, 0, lz+1.12))], .07, '#39665C')
    # testate: muro di calcare, lunetta vetrata con raggiera e ghiera di conci
    for sg in (-1, 1):
        with put(mb, sg*X, 0, 0, 90*sg):
            lwall(mb, -Y, Y, -.3, H, [(c, .55, [(1.0, 2.7)]) for c in (-1.5, 1.5)], .94)
            for c in (-1.5, 1.5): sch_win(mb, R, c, .55, 1.0, 2.7, True, .28, .18, inside='lantern')
            sch_quoins(mb, R, -Y, 0, .3, H-.3, -1, -1); sch_quoins(mb, R, Y, 0, .3, H-.3, 1, -1)
            lbox(mb, -Y, Y, -.09, .02, -.3, .30, .9)
            lcourse(mb, -Y, Y, H-.28, ((.14, .12), (.14, .26), (.16, .40)))
            n = L3(14, 10, 6); arc_ = [(-ry*math.cos(math.pi*i/n), z0+V*math.sin(math.pi*i/n)) for i in range(n+1)]
            for i, (p, q) in enumerate(zip(arc_, arc_[1:])):
                lit = i % 3 != 1
                sch_pane(mb, [(0, .12, z0), (p[0], .12, p[1]), (q[0], .12, q[1])], lit)
                with tint(mb, '#3E3A40'): mb.add([(0, .16, z0), (q[0], .16, q[1]), (p[0], .16, p[1])], [(0, 1, 2)], [uv(PLASTER, .5, .2), uv(PLASTER, .2, .8), uv(PLASTER, .8, .8)], [.8]*3, smooth=False)
                if 0 < i: sch_bar(mb, (0, .08, z0), (p[0], .08, p[1]), .035, '#2F3440')
                a = math.atan2(q[1]-p[1], q[0]-p[0]); L_ = math.dist(p, q)
                with put(mb, (p[0]+q[0])/2, 0, (p[1]+q[1])/2, 0, 0, -math.degrees(a)): lbox(mb, -L_/2-.035, L_/2+.035, -.14, .22, 0, .30, 1.04+.1*(i % 2))
            for f in (.42, .72): sch_poly(mb, [Vector((x*f, .07, z0+(z-z0)*f)) for x, z in arc_], .03, '#2F3440')
            lbox(mb, -ry-.1, ry+.1, -.18, .2, H-.02, z0+.14, 1.12)
            pinnacle(mb, 0, 0, z0+V+.24, .8)
            for c in (-Y+.25, Y-.25): lbox(mb, c-.30, c+.30, -.22, .34, H, H+.95, 1.04); pinnacle(mb, c, .0, H+.92, .75)
    hidden_tuft(mb, R, 0, 1.0)
    B = [((-X, Y-.4, -.3), (X, Y, H)), ((-X, -Y, -.3), (-X+.35, Y, H)), ((X-.35, -Y, -.3), (X, Y, H)), ((-X, -Y, -.3), (X, Y, .08)),
         ((-1.5, -Y-.85, -.3), (1.5, -Y, .09)), ((-X, -Y, H-.3), (X, Y, H+.7))]
    edges = [-X]+[e for c in bays for e in (c-hw, c+hw)]+[X]
    for a, b in zip(edges[::2], edges[1::2]): B.append(((a, -Y, -.3), (b, -Y+T, H)))
    for c in bays:
        if c: B.append(((c-hw, -Y, -.3), (c+hw, -Y+T, H-.3)))
    for c in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5): B.append(((c-.3, -Y-.62, -.3), (c+.3, -Y, 2.2)))
    B += [((-X+.35, .75, 0), (-1.2, 2.35, .42)), ((1.2, .75, 0), (X-.35, 2.35, .42)), ((-.9, 1.35, 0), (.9, 2.3, .55)), ((-X+.35, yb-.4, 0), (X-.35, yb, 2.6))]
    for x in (-6.6, -5.0, -3.2, 2.4, 4.0, 5.9): B.append(((x-.95, -1.95, 0), (x+.45, -.9, 1.2)))
    for k, (q, w) in enumerate(((.0, ry), (.4, ry*.85), (.72, ry*.55))):
        B.append(((-xe, -w, z0+V*q), (xe, w, z0+V*(.4, .72, 1.0)[k])))
    return mb, B

WEST_SCHOLARS = {"hold_arch_copy_hall": arch_copy_hall, "hold_arch_scholar_a": arch_scholar_a, "hold_arch_scholar_b": arch_scholar_b, "hold_arch_scholar_c": arch_scholar_c}
