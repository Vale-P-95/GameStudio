# ---------- Scrivenhold, mercato a corte su due livelli (concept 08-scrivenhold-mercato): ali su portico a passo di 4 m, torre dell'orologio, fontana, banchi
# Piano terra 0-3,6 m, piano alto 3,6-6,2 m. Le ali hanno la fronte a y = -2,4 e si accostano lungo X; la piazza bassa sta 1,6 m sotto.
HS, HS2, HS3, HPL, HROOF, HROOF2, HWD = '#D9C8A8', '#CDBB9A', '#E4D6BA', '#E6D7B8', '#3A5594', '#4C669E', '#7A5A40'
def ashlar(mb, R, spans, z0, z1, d=.12, row=(.34, .46), wd=(.55, 1.05), **k):
    with tint(mb, HS): rows_wall(mb, R, spans, z0, z1, d, row=row, wd=wd, back_=(.60, .53, .44), **k)
def arch_gap(x0, x1, cx, r, zs):
    def f(p, q):
        if p >= zs+r+.02: return [(x0, x1)]
        hw = r if p < zs else math.sqrt(max(0, r*r-(p-zs)**2)); return [(x0, cx-hw), (cx+hw, x1)]
    return f
def arch_plate(mb, x0, x1, z1, cx, r, zs, y, col, back=False, k=.62):
    """Piano di muro con un arco ritagliato: chiude le fughe dietro i conci, o fa la faccia interna."""
    n = L3(16, 10, 6); X = [x0]+[cx+r*math.cos(math.pi*(1-i/n)) for i in range(n+1)]+[x1]; top = lambda x: zs+math.sqrt(max(0, r*r-(x-cx)**2))
    with tint(mb, col):
        for i, (a, b) in enumerate(zip(X, X[1:])):
            za, zb = (-.3, -.3) if i in (0, n+1) else (top(a), top(b)); P_ = [(a, y, za), (b, y, zb), (b, y, z1), (a, y, z1)]; quad(mb, P_[::-1] if back else P_, PLASTER, k)
def arch_soffit(mb, cx, r, zs, y0, y1, col='#C6B596', k0=.80, k1=.52):
    """Intradosso e spallette dell'arco, piu' scuri verso l'interno."""
    n = L3(18, 12, 7); P_ = [(cx-r, -.3), (cx-r, zs)]+[(cx+r*math.cos(math.pi*(1-i/n)), zs+r*math.sin(math.pi*i/n)) for i in range(1, n)]+[(cx+r, zs), (cx+r, -.3)]; m = len(P_); rs = S_PAINT[3]
    with tint(mb, col): mb.add([(x, y, z) for y in (y0, y1) for x, z in P_], [(i, m+i, m+i+1, i+1) for i in range(m-1)], [uv(rs, .1+.8*j, tri_wave(i*.37)*.9+.05) for j in (0, 1) for i in range(m)], [k0]*m+[k1]*m, smooth=False)
def arch_front(mb, R, x0, x1, z1, cx, r, zs, th=.45, vh=.30):
    """Parete di conci con arco: fronte, chiave, intradosso e faccia interna. Fronte a y = 0 verso -Y."""
    ashlar(mb, R, arch_gap(x0, x1, cx, r+.03, zs), -.3, z1); arch_plate(mb, x0, x1, z1, cx, r+.02, zs, .02, HS2); arch_soffit(mb, cx, r, zs, -.01, th); arch_plate(mb, x0, x1, z1, cx, r, zs, th, '#BBA98E', True, .6)
    with put(mb, cx, 0, 0), tint(mb, HS3): voussoirs_front(mb, R, r, zs, -.02, L3(13, 11, 7), vh)
    with tint(mb, HS3):                                                                          # imposte
        for sg in (-1, 1): stone(mb, R, cx+sg*(r+.16)-.24, zs-.17, .48, .17, .22)
def flat_wall(mb, x0, x1, z0, z1, y, col, k=.8, back=False):
    P_ = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    with tint(mb, col): quad(mb, P_[::-1] if back else P_, PLASTER, k)
def hold_win(mb, R, x, z, w=.62, h=.95, lit=True, box=False, shut=None):
    """Finestra con cornice e davanzale di pietre a spacco e la stanza vera dietro i vetri (town_windows.py).
    shut = colore delle persiane, che prendono il posto degli stipiti."""
    with put(mb, x, -.03, z): town_small(mb, R, w, h, lit, box, shut, HWD, bare=True)
    with tint(mb, HS3):
        if not shut:
            for sg in (-1, 1):
                a, b = own(mb, x, z, sg).uniform(.28, .42)*h, own(mb, x, z, sg).uniform(.64, .74)*h                  # tre conci per lato, uno piu' lungo che morde nel muro
                for i, (p, q) in enumerate(((0, a), (a, b), (b, h))): d = .16+.07*(i == 1); stone(mb, R, x+w/2+.01 if sg > 0 else x-w/2-.01-d, z+p, d, q-p, .13)
        stone(mb, R, x-w/2-.24, z+h, w+.48, .20, .17); stone(mb, R, x-w/2-.26, z-.15, w+.52, .15, .24)
def string_course(mb, R, x0, x1, z, h=.18, d=.20, col=HS3):
    n = max(1, round((x1-x0)/L3(1.0, 1.3, 2.4)))
    with tint(mb, col): [stone(mb, R, lerp(x0, x1, i/n), z, (x1-x0)/n, h, d) for i in range(n)]
def upper_wall(mb, R, w, z0, z1, wins=(), lit=(1, 1, 1, 1), pil=True, shut=None):
    """Piano alto: intonaco chiaro, trave di legno al piede, parapetto a riquadri, lesene di pietra e finestre."""
    with tint(mb, HPL): plaster_wall(mb, R, w, z1-z0, z0)
    with tint(mb, HWD): beam(mb, R, (0, z0+.10), (w, z0+.10), .22, .24); beam(mb, R, (0, z0+.72), (w, z0+.72), .13, .15); beam(mb, R, (0, z1-.08), (w, z1-.08), .20, .22)
    if pil:
        n = round(w/2); n = max(1, n)
        with tint(mb, HS3):
            for i in range(n+1): x = min(w-.13, max(.13, w*i/n)); [stone(mb, R, x-.13, a, .26, b-a, .13) for a, b in ((z0+.22, z0+.64), (z0+.80, lerp(z0+.8, z1-.2, .5)), (lerp(z0+.8, z1-.2, .5), z1-.2))]
    if C.lod < 2:
        with tint(mb, HWD): [beam(mb, R, (w*(i+.5)/round(w/1), z0+.22), (w*(i+.5)/round(w/1), z0+.66), .07, .10) for i in range(round(w/1))]
    for i, x in enumerate(wins): hold_win(mb, R, x, z0+1.0, .66, 1.12, lit=bool(lit[i % len(lit)]), shut=shut)
def slate_gable(mb, R, x0, x1, yh, zE, zR, col=HROOF, sag=0., flare=.10, board=(1, 1), ridge=True):
    """Tetto d'ardesia azzurra con colmi di pietra e mensole in gronda; board = tavola di bordo ai due capi."""
    for sg in (-1, 1):
        f = gable_f(x0, x1, sg*yh, zE, zR, sag, flare); roof_face(mb, R, f, 'slate', col, su=.46, sv=.38, T=.12)
        with tint(mb, HWD):
            n = L3(6, 4, 2)
            for u in (0, 1):
                if board[u]: P_ = [f(u, k/n)+Vector((-.04 if u == 0 else .04, 0, -.05)) for k in range(n+1)]; [log(mb, R, a, b, .075, wob=.03, seg=1, ends=(0, 0), flat=.7) for a, b in zip(P_, P_[1:])]
            for i in range(L3(max(2, round((x1-x0)/.55)), 0, 0)): u = (i+.5)/round((x1-x0)/.55); a, b = f(u, .02), f(u, .20); log(mb, R, a+Vector((0, 0, -.16)), b+Vector((0, 0, -.18)), .05, wob=.05, seg=1)
    if ridge:
        n = max(2, round((x1-x0)/L3(.42, .6, 1.4)))
        with tint(mb, '#66789A'):
            for i in range(n): a, b = lerp(x0, x1, i/n)+.006, lerp(x0, x1, (i+1)/n)-.006; q = R.uniform(.85, 1.1); rs = S_PAINT[R.choice((0, 3, 4))]; S_ = ((-.17, -.10, .7), (-.10, .05, 1), (0, .10, 1.1), (.10, .05, 1), (.17, -.10, .7)); mb.add([(x, y, zR+z+sag*(2*i/n-1)**2) for x in (a, b) for y, z, _ in S_], [(j, 5+j, 6+j, j+1) for j in range(4)]+[(4, 3, 2, 1, 0)[::-1], (5, 6, 7, 8, 9)[::-1]], [uv(rs, .1+.8*u, j/4) for u in (0, 1) for j in range(5)], [c*q for _ in (0, 1) for *_, c in S_], smooth=False)
def hold_dormer(mb, R, x, y, z, rz=0, w=1.05, dep=1.7, lit=True):
    """Abbaino: fronte a y verso -Y locale, finestra accesa, timpano a travi e due falde d'ardesia."""
    with put(mb, x, y, z, rz):
        flat_wall(mb, -w/2, w/2, -.5, 1.05, 0, HPL, .95)
        for sg in (-1, 1):
            P_ = [(sg*w/2, 0, -.5), (sg*w/2, dep, -.5), (sg*w/2, dep, 1.05), (sg*w/2, 0, 1.05)]
            with tint(mb, HPL): quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .8)
        with put(mb, 0, 0, 1.05): gable_tri(mb, w/2, .58, HPL)
        with tint(mb, HWD): [beam(mb, R, (sg*w/2, -.3), (sg*w/2, 1.05), .12, .14) for sg in (-1, 1)]; beam(mb, R, (-w/2-.08, 1.05), (w/2+.08, 1.05), .13, .16); beam(mb, R, (-w/2-.05, 0), (w/2+.05, 0), .13, .18); [beam(mb, R, (sg*(w/2+.12), 1.0), (0, 1.66), .11, .15) for sg in (-1, 1)]
        with put(mb, 0, -.02, .16): town_small(mb, R, .50, .68, lit, frame=HWD, trim=HWD)
        with put(mb, 0, 0, 0, 90): gable_roof(mb, R, -.22, dep+.1, w/2+.24, .92, 1.72, 'slate', HROOF, su=.30, sv=.26, T=.08)
def stack(mb, R, x, y, z0, z1, a=.34, pots=2):
    """Camino quadro di conci con cornice e comignoli di terracotta."""
    with put(mb, x, y, 0):
        for px, py, rz, w in face_sides(-a, a, -a*.8, a*.8):
            with put(mb, px, py, 0, rz), tint(mb, HS2): rows_wall(mb, R, lambda p, q, w=w: [(0, w)], z0, z1, .07, row=(.22, .30), wd=(.3, .5))
        with tint(mb, HS3): worn_slab(mb, R, -a-.12, a+.12, -a*.8-.12, a*.8+.12, z1+.14, .16)
        for i in range(pots):
            with put(mb, (i-(pots-1)/2)*.32, 0, z1+.12), tint(mb, '#C9744E'): lathe(mb, [(.13, 0, .8), (.11, .30, 1), (.14, .33, 1.1), (.14, .42, 1.1), (.09, .42, .4), (.08, .2, .2)], PLASTER, n=L3(10, 7, 5))
def hold_gate(mb, R, cx, r, zs, y, col='#9A6A42'):
    """Portone a due battenti sotto l'arco, assi, traverse e bandelle di ferro."""
    with put(mb, cx-r, y, 0):
        plank_wall(mb, R, 2*r, 0, 0, col, top=lambda x: zs+math.sqrt(max(0, r*r-(x-r)**2))-.02, step=.22)
        with tint(mb, HWD): [plank(mb, R, (r+sg*(r*.5+.01), -.09, z), (r*.94, .06, .17), long=0) for sg in (-1, 1) for z in (.35, zs-.05)]; plank(mb, R, (r, -.10, (zs+r)/2-.05), (.12, .06, zs+r-.25), long=2)
        for sg in (-1, 1):
            b = len(mb.v); rod(mb, R, (r+sg*.18, -.15, 1.0), (r+sg*.18, -.15, 1.28), .02); inv, push = mb.M.inverted(), mb.M.to_3x3() @ Vector((0, .078, 0))
            for i in range(b, len(mb.v)):                                                          # i due capi piegano fino alle assi: maniglia, non un ferro sospeso davanti alla porta
                if abs((inv @ Vector(mb.v[i])).z-1.14) > .13: mb.v[i] = Vector(mb.v[i])+push
        flat_wall(mb, -.05, 2*r+.05, -.05, zs+r, .03, '#4A382C', .5)
def bracket_sign(mb, R, x, y, z, kind=0):
    """Insegna di ferro con tavoletta: penna, chiave o libro, senza scritte."""
    with put(mb, x, y, z):
        rod(mb, R, (0, 0, .30), (0, -.95, .30), .022); rod(mb, R, (0, 0, -.12), (0, -.62, .28), .016)
        with put(mb, 0, -.55, -.42, 90):
            [cord(mb, [Vector((dx, 0, .70)), Vector((dx, 0, .52))], .010) for dx in (-.18, .18)]
            with tint(mb, '#E2CFA2'): plank(mb, R, (0, 0, .22), (.56, .05, .62), long=2)
            for s_ in (-1, 1):
                if C.lod == 2: continue
                with tint(mb, ('#8C2F2F', '#2F4A6E', '#4F6B4A')[kind]):
                    if kind == 0: log(mb, R, (-.12, s_*.035, .02), (.10, s_*.035, .44), .012, .035, wob=.1, seg=2, flat=.5)
                    elif kind == 1: rod(mb, R, (0, s_*.035, .02), (0, s_*.035, .34), .018); [rod(mb, R, (0, s_*.035, .05+.08*i), (.10, s_*.035, .05+.08*i), .015) for i in (0, 1)]; cord(mb, [Vector((.07*math.cos(a), s_*.035, .40+.07*math.sin(a))) for a in (math.pi*q/4 for q in range(9))], .017, '#2F4A6E')
                    else: plank(mb, R, (-.09, s_*.035, .22), (.16, .03, .30), long=2); plank(mb, R, (.09, s_*.035, .22), (.16, .03, .30), long=2)
def balustrade(mb, R, x0, x1, z, posts=(1, 1)):
    """Balaustra lungo X a y = 0: zoccolo, colonnine tornite, corrimano e pilastrini."""
    with tint(mb, HS3):
        worn_slab(mb, R, x0, x1, -.17, .17, z+.16, .18); worn_slab(mb, R, x0, x1, -.20, .20, z+1.0, .15); n = max(2, round((x1-x0)/L3(.30, .36, .62)))
        for i in range(n):
            with put(mb, lerp(x0, x1, (i+.5)/n), 0, z+.15): lathe(mb, [(.085, 0, .8), (.085, .06, 1), (.045, .11, .85), (.10, .30, 1.05), (.055, .52, .95), (.05, .60, .85), (.085, .65, 1), (.085, .71, .8)], PLASTER, n=L3(9, 6, 4))
        for q, x in enumerate((x0, x1)):
            if posts[q]: x_ = x+(.17 if q == 0 else -.17); worn_slab(mb, R, x_-.19, x_+.19, -.22, .22, z+1.0, 1.02); worn_slab(mb, R, x_-.25, x_+.25, -.28, .28, z+1.13, .15)
def wing(kind):
    def go(R):
        """Ala su portico, passo 4 m lungo X, 4,8 m di profondita'. a = portico aperto, door = portone, shop = porta e finestra con insegna, high = come a ma con piano alto e tetto rialzati di 1,1 m e abbaino."""
        mb = MB(); w, Y, F = 4., 2.4, 3.6; H = 6.2; cx, r, zs = 2., 1.32, 1.70; zR = 8.3
        with put(mb, -2, -Y, 0):
            if kind == 'shop':
                ashlar(mb, R, arch_gap(0, w, 1.15, .62, 1.75), -.3, F-.18); arch_plate(mb, 0, w, F-.18, 1.15, .60, 1.75, .02, HS2); arch_soffit(mb, 1.15, .60, 1.75, -.16, .25)
                with put(mb, 1.15, 0, 0), tint(mb, HS3): voussoirs_front(mb, R, .60, 1.75, -.02, 9, .26)
                hold_gate(mb, R, 1.15, .60, 1.75, .16, '#7F4E36'); flat_wall(mb, 2.5, 3.5, 1.0, 2.1, -.13, HWD, .5); hold_win(mb, R, 3.0, 1.05, .80, .95, True, True); bracket_sign(mb, R, 2.05, -.10, 2.75, R.randrange(3))
            else: arch_front(mb, R, 0, w, F-.18, cx, r, zs)
            if kind == 'door': hold_gate(mb, R, cx, r, zs, .30)
            string_course(mb, R, 0, w, F-.18, .20, .24); upper_wall(mb, R, w, F, H, (1.0, 3.0), (R.random() < .7, R.random() < .7), shut={'door': '#4E6B66', 'high': '#7A4A38'}.get(kind))
        if kind in ('a', 'high'):                                                                         # portico passante: parete di fondo in ombra, solaio a travi
            with put(mb, -2, .35, 0):
                with tint(mb, '#CDB99A'): plaster_wall(mb, R, w, F+.1, -.3)
                with put(mb, 2.9, -.02, 0): door(mb, R, .95, 2.0, col='#6E4A34', step=False)
                with put(mb, 1.1, -.03, 1.1): town_small(mb, R, .7, .8, True, frame=HWD, trim=HWD)
            with tint(mb, '#8A6A4C'): quad(mb, [(-2, .4, F-.2), (2, .4, F-.2), (2, -Y+.4, F-.2), (-2, -Y+.4, F-.2)], W_NAT[1], .42); [log(mb, R, (x, -Y+.4, F-.30), (x, .4, F-.30), .11, wob=.08, seg=2) for x in (-1.5, -.5, .5, 1.5)]
            log_iron(mb, R, (0, -1.1, F-.35), (0, -1.1, F-.75)); lantern(mb, R, 0, -1.1, F-.75)
        with put(mb, 2, Y, 0, 180):
            with tint(mb, HPL): plaster_wall(mb, R, w, H, -.3)
            with tint(mb, HS): stone_field(mb, R, 0, w, -.3, .75, .12, row=(.26, .38), wd=(.4, .8), top_jag=.1)
            [hold_win(mb, R, x, F+1.0, .66, 1.12, lit=x < 2) for x in (1.0, 3.0)]; string_course(mb, R, 0, w, F-.18, .20, .14)
        for sg in (-1, 1):                                                                        # testate chiuse, nascoste quando le ali si accostano
            P_ = [(sg*2, -Y, F), (sg*2, Y, F), (sg*2, Y, H+.05), (sg*2, 0, zR-.12), (sg*2, -Y, H+.05)]
            with tint(mb, HPL): mb.add(P_, [tuple(range(5)) if sg > 0 else tuple(range(5))[::-1]], [uv(PLASTER, .5+p[1]/6, (p[2]-F)/6) for p in P_], [.85]*5, smooth=False)
            P_ = [(sg*2, .4, -.3), (sg*2, Y, -.3), (sg*2, Y, F), (sg*2, .4, F)]
            with tint(mb, HPL): quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .7)
        slate_gable(mb, R, -2, 2, Y+.48, H-.12, zR, HROOF if kind != 'door' else HROOF2, board=(0, 0))
        if kind == 'high': hold_dormer(mb, R, .1, -Y+.55, H+.50, 0, 1.05, 1.9)
        tufts_at(mb, R, -2, 2, -Y-.35, -Y-.15, 0, L3(16, 7, 2)); tufts_at(mb, R, -2, 2, Y+.15, Y+.4, 0, L3(12, 5, 2)); cushions_(mb, R, [(R.uniform(-1.9, 1.9), -Y-.2, 0, R.uniform(.08, .16)) for _ in range(4)])
        b = [((-2, -Y, F-.2), (2, Y, H+.8)), ((-2, .35, -.3), (2, Y, F-.2))]; b += [((-2, -Y, -.3), (2, .35, F-.2))] if kind in ('door', 'shop') else [((-2, -Y, -.3), (-r, -Y+.45, F-.2)), ((r, -Y, -.3), (2, -Y+.45, F-.2)), ((-r, -Y, zs+r*.75), (r, -Y+.45, F-.2))]
        return mb, b
    return go
def wing_end(R):
    """Testata di un'ala: parete di conci col timpano a travi e camino. Spessa 0,45 m, si accosta a x = 0 e guarda verso +X."""
    mb = MB(); Y, F, H, zR = 2.4, 3.6, 6.2, 8.3
    with put(mb, .32, -Y-.02, 0, 90):
        w = 2*Y+.04; ashlar(mb, R, lambda p, q: [(0, w)], -.3, F-.18); string_course(mb, R, 0, w, F-.18, .20, .24); upper_wall(mb, R, w, F, H, (1.3, 3.5)); hold_win(mb, R, 2.4, 1.15, .7, 1.0, True, True)
        with put(mb, w/2, -.01, H): tri_front(mb, R, Y, zR-H-.18, HPL, HWD)
        with tint(mb, HS3): [stone(mb, R, x, z, .42, .36, .17) for i in range(L3(9, 9, 5)) for x, z in ((0-.02, i*.38-.2), (w-.40, i*.38-.2)) if z < F-.5]
    for y, sg in ((-Y-.02, -1), (Y+.02, 1)):
        with put(mb, 0 if sg < 0 else .34, y, 0, 0 if sg < 0 else 180): ashlar(mb, R, lambda p, q: [(0, .34)], -.3, F-.18, wd=(.4, .4)); flat_wall(mb, 0, .34, F-.18, H+.05, 0, HPL)
    slate_gable(mb, R, -.02, .85, Y+.48, H-.12, zR, HROOF, board=(0, 1)); stack(mb, R, .02, .9, zR-1.5, zR+.75)
    tufts_at(mb, R, .5, .8, -Y, Y, 0, L3(14, 6, 2)); return mb, [((0, -Y, -.3), (.34, Y, H+.8))]
def corner_house(R):
    """Casa d'angolo a due piani: androne con portone di 2,6 m, abbaino e camino. Colmo lungo X."""
    mb = MB(); X, Y, F, H, zR = 3.3, 3.0, 3.75, 6.7, 10.4
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            if q == 0: arch_front(mb, R, 0, w, F-.18, 2.35, 1.30, 1.72); hold_gate(mb, R, 2.35, 1.30, 1.72, .30); hold_win(mb, R, 5.35, 1.1, .75, 1.05, True, True); bracket_sign(mb, R, 4.35, -.12, 2.85, 1)
            elif q == 1: ashlar(mb, R, arch_gap(0, w, 1.7, .68, 1.6), -.3, F-.18); arch_plate(mb, 0, w, F-.18, 1.7, .66, 1.6, .02, HS2); arch_soffit(mb, 1.7, .66, 1.6, -.16, .3); hold_gate(mb, R, 1.7, .66, 1.6, .18, '#7F4E36'); hold_win(mb, R, 4.2, 1.1, .7, 1.0)
            else: ashlar(mb, R, lambda p, z_: [(0, w)], -.3, F-.18); hold_win(mb, R, w/2, 1.15, .7, 1.0)
            if q == 1:
                with put(mb, 1.7, 0, 0), tint(mb, HS3): voussoirs_front(mb, R, .66, 1.6, -.02, 9, .26)
            string_course(mb, R, 0, w, F-.18, .20, .24); upper_wall(mb, R, w, F, H, (1.1, 3.3, 5.5) if q % 2 == 0 else (1.5, 4.5), (1, 0, 1), shut='#5B6E86')
            with tint(mb, HS3): [stone(mb, R, a, i*.40-.25, .30+.16*((i+e) % 2), .38, .17) for i in range(9) for e, a in ((0, -.03),)]
            if q % 2:
                with put(mb, w/2, -.01, H): tri_front(mb, R, Y, zR-H-.2, HPL, HWD); 
                with put(mb, w/2, -.05, H+1.0): town_small(mb, R, .5, .75, True, frame=HWD, trim=HWD)
    slate_gable(mb, R, -X-.45, X+.45, Y+.52, H-.16, zR, HROOF2, sag=.10); hold_dormer(mb, R, -.5, -Y+.75, H+.95, 0, 1.15, 2.0); stack(mb, R, 1.9, .75, zR-1.6, zR+.95, .38)
    goods(mb, R, 0, (('barrel', 1.35, -Y-.55), ('crate', -2.8, -Y-.55))); tufts_at(mb, R, -X, X, -Y-.4, -Y-.15, 0, L3(24, 10, 3)); tufts_at(mb, R, -X, X, Y+.15, Y+.4, 0, L3(16, 7, 2)); cushions_(mb, R, [(R.uniform(-X, X), -Y-.2, 0, R.uniform(.08, .18)) for _ in range(7)])
    return mb, [((-X, -Y, -.3), (X, Y, H+1.2))]
def timber_house(R):
    """Casa a graticcio su base di conci: porta ad arco, piano alto sporgente, timpano sul fronte, abbaino a destra."""
    mb = MB(); X, Y, F, H, zR = 2.3, 2.4, 3.6, 6.2, 9.3; o = .28
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            if q == 0:
                ashlar(mb, R, arch_gap(0, w, 3.2, .70, 1.65), -.3, F-.05); arch_plate(mb, 0, w, F-.05, 3.2, .68, 1.65, .02, HS2); arch_soffit(mb, 3.2, .68, 1.65, -.16, .3); hold_gate(mb, R, 3.2, .68, 1.65, .2, '#6E4A34')
                with put(mb, 3.2, 0, 0), tint(mb, HS3): voussoirs_front(mb, R, .68, 1.65, -.02, 9, .27)
                with put(mb, 1.15, -.12, 1.0): town_small(mb, R, .62, 1.15, True, frame=HWD, trim=HS3, arch=True)
                bracket_sign(mb, R, 2.1, -.12, 2.7, 0)
            else: ashlar(mb, R, lambda p, z_: [(0, w)], -.3, F-.05); hold_win(mb, R, w/2, 1.15, .7, .95) if q != 2 else None
    with tint(mb, HWD): [log(mb, R, (x, -Y+.4, F-.12), (x, -Y-o-.12, F-.12), .10, wob=.1, seg=1) for x in (-2.1, -1.05, 0, 1.05, 2.1)]; [log(mb, R, (sg*(X-.4), y, F-.12), (sg*(X+o+.12), y, F-.12), .10, wob=.1, seg=1) for sg in (-1, 1) for y in (-1.6, 0, 1.6)]
    x_, y_ = X+o, Y+o; quad(mb, [(-x_, y_, F-.02), (x_, y_, F-.02), (x_, -y_, F-.02), (-x_, -y_, F-.02)], W_NAT[1], .45)
    for q, (x, y, rz, w) in enumerate(face_sides(-x_, x_, -y_, y_)):
        with put(mb, x, y, 0, rz):
            with thick(1.2): timber_wall(mb, R, w, H-F, F, HPL, 4, brace=(0, 3), wood='#8E6038')
            with tint(mb, '#8E6038'): beam(mb, R, (-.05, F+.08), (w+.05, F+.08), .22, .22); beam(mb, R, (-.05, H-.05), (w+.05, H-.05), .20, .22)
            for x1 in ((w/2,) if q == 0 else (1.4, w-1.4)):
                with put(mb, x1, -.07, F+1.0): town_small(mb, R, .72 if q else .85, .88, True, box=q == 0, frame=HWD, trim=HWD)
            if q % 2 == 0:
                with put(mb, w/2, -.01, H): tri_front(mb, R, x_, zR-H-.2, HPL, '#8E6038')
                with put(mb, w/2+.62, -.06, H+.55): town_small(mb, R, .42, .55, True, frame=HWD, trim=HWD)
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, -y_-.45, y_+.45, x_+.45, H-.16, zR, HROOF2, sag=.12)
    hold_dormer(mb, R, x_-.75, -.3, H+.85, 90, 1.0, 1.8); stack(mb, R, -.75, 1.1, zR-1.8, zR+.65)
    goods(mb, R, 0, (('barrel', -1.95, -Y-.5), ('basket', -1.3, -Y-.45), ('pot', 2.15, -Y-.4))); tufts_at(mb, R, -X, X, -Y-.4, -Y-.15, 0, L3(18, 8, 3))
    return mb, [((-X-.05, -Y-.05, -.3), (X+.05, Y+.05, F)), ((-x_, -y_, F-.1), (x_, y_, H+1.0))]
def clock_face(mb, R, r=.78):
    """Quadrante a y = 0 verso -Y: cornice dorata, tacche e lancette, nessuna cifra."""
    with put(mb, 0, -.06, 0, 0, 90):
        with tint(mb, '#C9A050'): lathe(mb, [(r+.13, -.08, .7), (r+.13, .06, 1), (r+.04, .11, 1.15), (r-.02, .05, .8)], PLASTER, n=L3(32, 20, 12))
        with tint(mb, '#F2E4BE'): lathe(mb, [(r+.02, .02, .85), (r*.62, .035, 1.05), (0, .035, 1.1)], PLASTER, n=L3(32, 20, 12))
        if C.lod < 2:
            with tint(mb, '#7A5A2E'): cord(mb, [Vector((math.cos(a)*r*.60, math.sin(a)*r*.60, .04)) for a in (2*math.pi*k/24 for k in range(25))], .012, '#A8843F')
        with tint(mb, '#33291F'):
            for k in range(12):
                with put(mb, 0, 0, .045, 30*k): plank(mb, R, (r*.82, 0, 0), (.17 if k % 3 == 0 else .11, .055 if k % 3 == 0 else .035, .02), long=0, bev=.002)
            for a, l, w in ((62, .62, .05), (-25, .40, .075)):
                with put(mb, 0, 0, .075, a): plank(mb, R, (l*r/2-.04, 0, 0), (l*r+.10, w, .02), long=0, bev=.004)
            lathe(mb, [(.07, .04, .8), (.06, .11, 1.1), (0, .12, 1)], PLASTER, n=L3(10, 7, 5))
def clock_tower(R):
    """Torre dell'orologio: 4,2 m di lato, quadranti a 10,3 m sui quattro lati, cuspide d'ardesia ricurva fino a circa 19 m."""
    mb = MB(); a = 2.05; H = 9.0; T = 11.7
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz):
            if q == 0:
                ashlar(mb, R, arch_gap(0, w, w/2, .72, 1.7), -.3, H, wd=(.7, 1.3), row=(.38, .52)); arch_plate(mb, 0, w, 3, w/2, .70, 1.7, .02, HS2); arch_soffit(mb, w/2, .70, 1.7, -.16, .4); hold_gate(mb, R, w/2, .70, 1.7, .25, '#7F4E36')
                with put(mb, w/2, 0, 0), tint(mb, HS3): voussoirs_front(mb, R, .70, 1.7, -.02, 9, .28)
            else: ashlar(mb, R, lambda p, z_: [(0, w)], -.3, H, wd=(.7, 1.3), row=(.38, .52))
            for z in (4.4, 6.9):
                with put(mb, w/2, -.12, z): arch_win(mb, R, .52, 1.15, True, HWD, st=HS3)
            with tint(mb, HS3): [stone(mb, R, -.04, i*.46-.25, .34+.20*(i % 2), .44, .18) for i in range(20)]; [stone(mb, R, w-.30-.20*((i+1) % 2), i*.46-.25, .34+.20*((i+1) % 2), .44, .18) for i in range(20)]
            string_course(mb, R, -.10, w+.10, 3.7, .20, .22)
            for z, h, d in ((H-.15, .22, .26), (H+.07, .16, .36)): string_course(mb, R, -d+.05, w+d-.05, z, h, d)
            flat_wall(mb, 0, w, H, T, 0, HPL, .95)
            with tint(mb, HWD): beam(mb, R, (.10, H+.2), (.10, T), .22, .20); beam(mb, R, (w-.10, H+.2), (w-.10, T), .22, .20); beam(mb, R, (0, H+.32), (w, H+.32), .18, .18); beam(mb, R, (0, T-.10), (w, T-.10), .22, .24)
            with put(mb, w/2, -.05, H+1.42): clock_face(mb, R)
    swept_hip(mb, R, a, a, .62, T-.32, 6.9, .05, .05, HROOF, .20, su=.42, sv=.36); rod(mb, R, (0, 0, T+6.4), (0, 0, T+7.9), .035)
    with put(mb, 0, 0, T+6.75), tint(mb, '#C9A050'): lathe(mb, [(0, 0, .8), (.13, .10, 1), (.13, .18, 1.1), (0, .28, 1.1)], PLASTER, n=L3(10, 7, 5))
    tufts_at(mb, R, -a, a, -a-.4, -a-.15, 0, L3(16, 7, 2)); return mb, [((-a, -a, -.3), (a, a, T+1))]
def hold_terrace(R):
    """Terrazza sul portico, passo 4 m: arco aperto sotto, lastricato a 3,6 m, balaustra e vasi."""
    mb = MB(); w, Y, F = 4., 2.4, 3.6
    with put(mb, -2, -Y, 0): arch_front(mb, R, 0, w, F-.18, 2., 1.32, 1.70); string_course(mb, R, 0, w, F-.18, .20, .24)
    with put(mb, 0, -Y+.12, F): balustrade(mb, R, -2, 2, 0)
    with put(mb, -2, .35, 0):
        with tint(mb, '#CDB99A'): plaster_wall(mb, R, w, F+.1, -.3)
        with put(mb, 2., -.02, 0): door(mb, R, .95, 2.0, col='#6E4A34', step=False)
    with tint(mb, '#8A6A4C'): quad(mb, [(-2, .4, F-.2), (2, .4, F-.2), (2, -Y+.4, F-.2), (-2, -Y+.4, F-.2)], W_NAT[1], .42); [log(mb, R, (x, -Y+.4, F-.30), (x, .4, F-.30), .11, wob=.08, seg=2) for x in (-1.5, -.5, .5, 1.5)]
    n, m = L3(5, 4, 2), L3(5, 4, 2)
    for i in range(n):
        for j in range(m):
            with tint(mb, R.choice((HS, HS2, HS3))): worn_slab(mb, R, lerp(-2, 2, i/n)+.012, lerp(-2, 2, (i+1)/n)-.012, lerp(-Y+.1, Y, j/m)+.012, lerp(-Y+.1, Y, (j+1)/m)-.012, F-R.uniform(0, .025), .16)
    with put(mb, 2, Y, 0, 180): ashlar(mb, R, lambda p, z_: [(0, w)], -.3, F-.02)
    for sg in (-1, 1):
        P_ = [(sg*2, .4, -.3), (sg*2, Y, -.3), (sg*2, Y, F-.1), (sg*2, .4, F-.1)]
        with tint(mb, HPL): quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .7)
    for x, y in ((-1.4, -1.55), (1.45, -1.5)): planter(mb, R, x, y, F, .26, .34)
    lantern(mb, R, 0, -1.1, F-.75); tufts_at(mb, R, -2, 2, -Y-.35, -Y-.15, 0, L3(16, 7, 2))
    return mb, [((-2, -Y, F-.2), (2, Y, F)), ((-2, -Y, F), (2, -Y+.3, F+1.1)), ((-2, .35, -.3), (2, Y, F-.2)), ((-2, -Y, -.3), (-1.32, -Y+.45, F-.2)), ((1.32, -Y, -.3), (2, -Y+.45, F-.2)), ((-1.32, -Y, 2.7), (1.32, -Y+.45, F-.2))]
def planter(mb, R, x, y, z, r=.3, h=.4, k=60):
    """Vaso di pietra con cespuglio."""
    with put(mb, x, y, z), tint(mb, HS2): lathe(mb, [(r*.62, 0, .6), (r*.75, h*.12, .9), (r*.70, h*.2, .8), (r*1.0, h*.85, 1.05), (r*1.12, h*.88, 1.1), (r*1.12, h, 1.1), (r*.9, h, .6), (r*.85, h*.8, .3)], PLASTER, n=L3(14, 9, 6))
    leaves(mb, R, Vector((x, y, z+h+r*.75)), Vector((r*1.15, r*1.15, r*.95)), L3(k*4, k, k//4), s=L3(.062, .125, .27))
def flight(mb, R, W, H, L, n, z0=0., cheek=.30, landing=0.):
    """Rampa di pietra che sale verso +Y da y = 0, con spallette inclinate di conci e copertina."""
    rise, run = H/n, L/n; hw = W/2; k = L3(2, 2, 1)
    for i in range(n):
        cut = [-hw]+[lerp(-hw, hw, j/k)+R.uniform(-.2, .2) for j in range(1, k)]+[hw]
        for a, b in zip(cut, cut[1:]):
            with tint(mb, R.choice((HS, HS2, HS3))): worn_slab(mb, R, a+.006, b-.006, run*i, run*(i+1)+.10, rise*(i+1), rise+.10)
    if landing:
        for j in range(k):
            with tint(mb, R.choice((HS, HS2, HS3))): worn_slab(mb, R, lerp(-hw, hw, j/k)+.006, lerp(-hw, hw, (j+1)/k)-.006, L, L+landing, H, .2)
    ang = math.degrees(math.atan2(H, L)); up = .42
    for sg in (-1, 1):
        at = lambda z: max(-.45, min(L, (z-up)*L/H-.10))
        for x, rz in (((hw+cheek), 90), (hw, -90)) if sg > 0 else (((-hw-cheek), -90), (-hw, 90)):   # facce esterna e interna
            with put(mb, x, 0, 0, rz):
                if rz == 90: ashlar(mb, R, lambda p, q: [(at(p) if p > up else -.45, L+landing)], z0-.3, H+up-.02, .09, row=(.28, .38), wd=(.45, .85))
                else: ashlar(mb, R, lambda p, q: [(-L-landing, -(at(p) if p > up else -.45))], z0-.3, H+up-.02, .09, row=(.28, .38), wd=(.45, .85))
        with put(mb, sg*(hw+cheek/2), 0, up+.02):                                                 # copertina inclinata
            with put(mb, 0, 0, 0, 90, 0, -ang), tint(mb, HS3): coping(mb, R, 0, math.hypot(L, H)+.05, cheek/2+.10, 0, .7, .14)
        if landing:
            with put(mb, sg*(hw+cheek/2), 0, H+up+.02, 90), tint(mb, HS3): coping(mb, R, L, L+landing, cheek/2+.10, 0, .7, .14)
        with put(mb, sg*(hw+cheek/2), -.20, 0), tint(mb, HS3): worn_slab(mb, R, -cheek/2-.10, cheek/2+.10, -.30, .30, up+.28, up+.6); worn_slab(mb, R, -cheek/2-.16, cheek/2+.16, -.36, .36, up+.42, .15); lathe(mb, [(.05, up+.40, .7), (.07, up+.47, .9), (.16, up+.60, 1.1), (.13, up+.72, 1.1), (.03, up+.80, 1), (0, up+.86, 1)], PLASTER, n=L3(11, 8, 5))
def plaza_stairs(R):
    """Scala tra le due piazze: larga 3 m, sale 1,6 m verso +Y in 3 m, spallette con pigne."""
    mb = MB(); flight(mb, R, 3.0, 1.6, 3.0, 10); tufts_at(mb, R, -1.7, 1.7, -.75, -.55, 0, L3(12, 6, 2)); tufts_at(mb, R, 1.85, 2.1, 0, 3, 0, L3(10, 5, 1))
    return mb, [((-1.5, 0, -.3), (1.5, 3.0, 0), 0., 1.6), ((-1.85, -.5, -.3), (-1.5, 3.0, 0), .8, 2.1), ((1.5, -.5, -.3), (1.85, 3.0, 0), .8, 2.1)]
def wing_stairs(R):
    """Scala esterna al piano alto: larga 1,5 m, sale 3,6 m verso +Y in 5,4 m, pianerottolo di 1,5 m."""
    mb = MB(); flight(mb, R, 1.5, 3.6, 5.4, 20, landing=1.5); tufts_at(mb, R, 1.15, 1.4, 0, 6.5, 0, L3(18, 8, 2)); tufts_at(mb, R, -1.4, -1.15, 0, 6.5, 0, L3(14, 6, 2)); goods(mb, R, 0, (('barrel', 1.55, 4.6), ('crate', 1.6, 5.4)))
    with put(mb, .75, 6.9, 0, 180): ashlar(mb, R, lambda p, q: [(0, 1.5)], -.3, 3.4)
    return mb, [((-.75, 0, -.3), (.75, 5.4, 0), 0., 3.6), ((-.75, 5.4, -.3), (.75, 6.9, 3.6)), ((-1.08, -.5, -.3), (-.75, 5.4, 0), .9, 4.1), ((.75, -.5, -.3), (1.08, 5.4, 0), .9, 4.1), ((-1.08, 5.4, -.3), (-.75, 6.9, 4.1)), ((.75, 5.4, -.3), (1.08, 6.9, 4.1))]
def plaza_wall(kind):
    def go(R):
        """Muro tra le due piazze: 3 m lungo X, fronte a y = 0 verso -Y, alto 1,6 m piu' parapetto di 0,55. b = targa e lanterna, corner = pilastro d'angolo con pigna."""
        mb = MB(); H, P = 1.6, 2.15
        if kind == 'corner':
            for x, y, rz, w in face_sides(-.36, .36, -.30, .42):
                with put(mb, x, y, 0, rz): ashlar(mb, R, lambda p, q: [(0, w)], -.3, P+.05, wd=(.5, .8))
            with tint(mb, HS3): worn_slab(mb, R, -.50, .50, -.44, .56, P+.22, .20)
            planter(mb, R, 0, .06, P+.21, .34, .42, 110); tufts_at(mb, R, -.5, .5, -.55, -.4, 0, L3(8, 4, 1)); return mb, [((-.45, -.4, -.3), (.45, .5, 2.4))]
        with put(mb, -1.5, 0, 0): ashlar(mb, R, lambda p, q: [(0, 3)], -.3, P)
        with put(mb, 1.5, .34, 0, 180): ashlar(mb, R, lambda p, q: [(0, 3)], H-.25, P, .06)
        with put(mb, 0, .16, 0), tint(mb, HS3): coping(mb, R, -1.5, 1.5, .30, P-.02, .75, .15)
        string_course(mb, R, -1.5, 1.5, H-.08, .15, .19)
        if kind == 'b':
            with tint(mb, '#EAD9B0'): plank(mb, R, (.55, -.16, 1.0), (.52, .04, .66), long=2)
            with tint(mb, '#8C2F2F'): plank(mb, R, (.55, -.19, .80), (.12, .03, .12), long=0)
            log_iron(mb, R, (-.7, -.1, 1.75), (-.7, -.42, 1.75)); lantern(mb, R, -.7, -.42, 1.72)
        tufts_at(mb, R, -1.5, 1.5, -.45, -.18, 0, L3(16, 7, 2)); cushions_(mb, R, [(R.uniform(-1.4, 1.4), -.22, 0, R.uniform(.10, .20)) for _ in range(4)])
        return mb, [((-1.5, -.1, -.3), (1.5, .4, 2.25))]
    return go
def curb_ring(mb, R, ri, ro, z0, H, m, col=HS3):
    """Bordo di vasca in conci curvi con toro esterno."""
    with tint(mb, col):
        for k in range(m):
            a0, a1 = 2*math.pi*(k+.015)/m, 2*math.pi*(k+.985)/m; q = R.uniform(.90, 1.07); rs = S_PAINT[R.choice((0, 3, 4, 7))]; sec = ((ri, z0, .4), (ri, H-.02, .95), (ri+.05, H+.03, 1.1), (ro+.03, H+.03, 1.12), (ro+.10, H-.04, 1), (ro+.08, H-.15, .75), (ro, H-.20, .5), (ro, z0, .5)); c_ = len(sec); am = (a0+a1)/2
            mb.add([(math.cos(a)*r_, math.sin(a)*r_, z) for a in (a0, am, a1) for r_, z, _ in sec], [(j*c_+i, j*c_+(i+1) % c_, (j+1)*c_+(i+1) % c_, (j+1)*c_+i) for j in (0, 1) for i in range(c_)]+[tuple(range(c_))[::-1], tuple(range(2*c_, 3*c_))], [uv(rs, .06+.44*j, .05+.9*i/(c_-1)) for j in range(3) for i in range(c_)], [c*q for _ in range(3) for *_, c in sec], smooth=False)
def fountain(R):
    """Fontana della piazza: vasca tonda di 4,2 m, coppa rialzata, zampilli, aiuola di fiori intorno."""
    mb = MB(); ro, ri, H = 2.0, 1.66, .62; disk = lambda r: (lambda u, v: (lambda r_, a: (math.cos(a)*r_, math.sin(a)*r_))(r*(.02+.98*v), -2*math.pi*u))
    curb_ring(mb, R, ri, ro, -.3, H, L3(18, 14, 9)); curb_ring(mb, R, ro+.05, ro+.36, -.3, .14, L3(20, 14, 9), HS2); ripple(mb, R, disk(ri+.01), H-.16, '#2E7C92', '#A6DDE2')
    with tint(mb, HS3):
        lathe(mb, [(.52, .1, .5), (.52, .52, .8), (.44, .60, 1), (.30, .66, .8), (.22, .95, .9), (.30, 1.12, 1), (.20, 1.22, .8), (.34, 1.34, .85), (.92, 1.54, .95), (1.02, 1.62, 1.1), (1.02, 1.70, 1.15), (.90, 1.70, .9), (.80, 1.60, .5)], PLASTER, n=L3(24, 16, 9))
        lathe(mb, [(.20, 1.55, .6), (.14, 1.80, .9), (.20, 1.92, 1), (.12, 2.02, .8), (.12, 2.22, .9), (.30, 2.34, 1), (.32, 2.40, 1.1), (.10, 2.44, .8), (.08, 2.60, .9), (.15, 2.74, 1.1), (.05, 2.88, 1), (0, 3.02, 1.1)], PLASTER, n=L3(14, 10, 6))
    ripple(mb, R, disk(.86), 1.645, '#3E90A6', '#BFE8EA')
    for k in range(L3(8, 8, 4)):                                                                 # veli d'acqua dalla coppa
        a = 2*math.pi*k/L3(8, 8, 4)+.2; e = Vector((math.cos(a), math.sin(a), 0)); cord(mb, [e*(1.0+.34*t**.8)+Vector((0, 0, 1.70+.05*math.sin(math.pi*t)-1.2*t*t)) for t in (q/6 for q in range(7))], .022, '#CFEFF2')
    for k in range(4): a = math.pi*k/2+.6; e = Vector((math.cos(a), math.sin(a), 0)); cord(mb, [e*(.10+.62*t)+Vector((0, 0, 2.42+.30*math.sin(math.pi*t*.9)-.72*t*t)) for t in (q/6 for q in range(7))], .016, '#D8F3F5') if C.lod < 2 else None
    for k in range(L3(16, 10, 5)): a = 2*math.pi*(k+R.uniform(-.3, .3))/L3(16, 10, 5); r_ = R.uniform(2.40, 2.62); bushes(mb, R, ((math.cos(a)*r_, math.sin(a)*r_, 0, R.uniform(.22, .36)),), bloom=R.choice(('#E8B94A', '#D9704E', '#EDE3C8')))
    for _ in range(L3(60, 24, 6)): a, r_ = R.uniform(0, 6.28), R.uniform(2.36, 2.9); blade(mb, R, (math.cos(a)*r_, math.sin(a)*r_, 0), R.uniform(.10, .24), L3(.022, .04, .09), R.uniform(.3, .8), a, R.choice((0, 1, 2)), .8)
    return mb, [((-2.1, -.87, -.3), (2.1, .87, .65)), ((-.87, -2.1, -.3), (.87, 2.1, .65)), ((-1.5, -1.5, -.3), (1.5, 1.5, .65)), ((-.5, -.5, .6), (.5, .5, 2.9))]
def canopy(mb, R, w, d, zb, zf, c1, c2, k=9):
    """Tenda a strisce tesa tra quattro pali: pende verso il fronte (-Y), si insella tra i pali, bordo a smerlo."""
    n = L3(6, 4, 2); f = lambda x, t: Vector((x, lerp(d/2, -d/2-.25, t), lerp(zb, zf, t)-.10*math.sin(math.pi*t)-.05*math.sin(math.pi*(x/w+.5))))
    for i in range(k):
        a, b = -w/2+w*i/k, -w/2+w*(i+1)/k
        with tint(mb, c1 if i % 2 == 0 else c2):
            for s_, dz, q in ((1, 0, 1.), (-1, -.014, .72)):
                P_ = [f(x, j/n)+Vector((0, 0, dz)) for j in range(n+1) for x in (a, b)]; F = [(2*j, 2*j+2, 2*j+3, 2*j+1) for j in range(n)]; mb.add(P_, F if s_ > 0 else [g[::-1] for g in F], [uv(PLASTER, .2+.2*(j % 2), .1+.7*(j//2)/n) for j in range(2*n+2)], [q*(1+.06*math.sin(j//2*1.9)) for j in range(2*n+2)], smooth=False)
                for t, y in ((1, -.004), (0, .004)):
                    p, q_ = f(a, t), f(b, t); m = (p+q_)/2; g = [p, p-Vector((0, 0, .13)), m-Vector((0, 0, .22)), q_-Vector((0, 0, .13)), q_]; g = [v+Vector((0, y*s_, 0)) for v in g]; quad(mb, g if (s_ > 0) == (t == 1) else g[::-1], PLASTER, .95*q, [(.1, .5), (.1, .3), (.2, .1), (.3, .3), (.3, .5)])
def hold_stall(kind, c1, c2):
    def go(R):
        """Banco di mercato: 2,5 x 1,5 m, quattro pali, piano a 0,95 m, tenda a strisce e merce."""
        mb = MB(); X, Y = 1.18, .68; wd = '#A8764A'
        with tint(mb, wd):
            for sx in (-1, 1): log(mb, R, (sx*X, -Y, -.1), (sx*(X+.02), -Y-.02, 2.04), .05, wob=.08); log(mb, R, (sx*X, Y, -.1), (sx*(X+.02), Y, 2.46), .05, wob=.08); log(mb, R, (sx*X, Y, 2.38), (sx*X, -Y-.05, 1.98), .03, wob=.06)
            log(mb, R, (-X-.1, -Y-.02, 2.0), (X+.1, -Y-.02, 2.0), .035, wob=.06); log(mb, R, (-X-.1, Y, 2.42), (X+.1, Y, 2.42), .035, wob=.06)
            for y, rz in ((-Y+.03, 0), (Y-.25, 180)):
                with put(mb, 0, y, 0, rz): [plank(mb, R, (0, 0, .14+.21*i), (2*X+.04, .05, .20), long=0) for i in range(4)]
            for sx in (-1, 1):
                with put(mb, sx*(X-.02), -.11, 0, 90*sx): [plank(mb, R, (0, 0, .14+.21*i), (1.10, .05, .20), long=0) for i in range(4)]
            for i in range(4): plank(mb, R, (0, lerp(-Y-.10, Y-.30, (i+.5)/4), .95), (2*X+.22, .295, .06), long=0)
        canopy(mb, R, 2*X+.42, 2*Y+.10, 2.58, 2.14, c1, c2)
        z = .985
        if kind == 'bread':
            for i, x in enumerate((-.78, 0, .78)):
                heap(mb, R, x, -.32, z, .50, .42, ('#C98A44', '#D9A05A', '#B87636')[i], L3(9, 7, 4), .15); heap(mb, R, x, .16, z, .5, .3, ('#D9A05A', '#B87636', '#C98A44')[i], L3(6, 4, 3), .13)
        elif kind == 'greens':
            for i, (x, c) in enumerate(((-.85, '#6F9A3E'), (-.28, '#D9702E'), (.28, '#8CB04C'), (.85, '#C8452F'))):
                with put(mb, x, -.12, z): crate(mb, R, .50, .20)
                if c in ('#6F9A3E', '#8CB04C'): [leaves(mb, R, Vector((x+dx, -.12+dy, z+.26)), Vector((.13, .13, .11)), L3(26, 12, 4), cols=(c, '#A9C765', '#4F7034'), s=L3(.12, .16, .24)) for dx in (-.12, .12) for dy in (-.12, .12)]
                else: heap(mb, R, x, -.12, z+.14, .40, .40, c, L3(14, 9, 4), .075)
        elif kind == 'books':
            for i in range(L3(20, 12, 6)):
                x = lerp(-1.0, .15, (i % 10)/9.5); h_ = R.uniform(.24, .34)
                with put(mb, x, .12 if i < 10 else -.18, z+(0 if i < 10 else 0), R.uniform(-4, 4)), tint(mb, R.choice(('#8C2F2F', '#2F4A6E', '#4F6B4A', '#7A5A34', '#B0883E'))): plank(mb, R, (0, 0, h_/2), (R.uniform(.07, .10), .22, h_), long=2)
            for i in range(L3(7, 5, 3)):
                with put(mb, R.uniform(.35, 1.0), R.uniform(-.45, .15), z+.012*i, R.uniform(-30, 30)), tint(mb, '#F2E6C8'): plank(mb, R, (0, 0, .005), (.30, .22, .010), long=0, bev=.001)
            for i in range(4):
                with tint(mb, ('#B8322E', '#F0E2C0', '#B8322E', '#C9A050')[i]): log(mb, R, (.32+.10*i, -.52, z+.05), (.40+.10*i, -.20, z+.05), .035, wob=.03, seg=1)
        else:
            for i in range(6):
                with tint(mb, ('#B8432E', '#2F6E78', '#D9A441', '#6E4A78', '#E2D2B0', '#4F7A4A')[i]): log(mb, R, (-.95+.36*i, -.55, z+.09), (-.95+.36*i, .30, z+.09), .095, .095, wob=.03, seg=2); (log(mb, R, (-.77+.36*i, -.50, z+.25), (-.77+.36*i, .28, z+.25), .09, .09, wob=.03, seg=2) if i < 5 else None)
        goods(mb, R, 0, ((('basket', -1.5, -.35), ('crate', 1.55, .1)), (('crate', -1.5, .05), ('basket', 1.5, -.35)), (('barrel', 1.52, .15), ('crate', -1.5, .1)), (('barrel', -1.5, .1), ('basket', 1.5, -.2)))[('bread', 'greens', 'books', 'cloth').index(kind)])
        tufts_at(mb, R, -X, X, Y-.1, Y+.1, 0, L3(5, 3, 1)); return mb, [((-X-.1, -Y-.1, -.1), (X+.1, Y-.2, 1.0))]
    return go
def topiary(kind):
    def go(R):
        """Alberello potato in vaso di pietra: a palla o a due palle."""
        mb = MB(); a = .42
        for x, y, rz, w in face_sides(-a, a, -a, a):
            with put(mb, x, y, 0, rz): ashlar(mb, R, lambda p, q: [(0, w)], -.1, .52, .07, row=(.24, .30), wd=(.4, .6))
        with tint(mb, HS3): worn_slab(mb, R, -a-.10, a+.10, -a-.10, a+.10, .60, .12)
        with tint(mb, '#5A4632'): quad(mb, [(-a+.08, -a+.08, .605), (a-.08, -a+.08, .605), (a-.08, a-.08, .605), (-a+.08, a-.08, .605)], PLASTER, .7)
        S_ = [(1.75, .62)] if kind == 'a' else [(1.30, .50), (2.12, .34)]
        log(mb, R, (0, 0, .55), (.02, 0, S_[-1][0]), .055, .04, wob=.12)
        for z, r in S_:
            with tint(mb, '#46602A'): boulder(mb, R, (0, 0, z), (r*.94, r*.94, r*.94), .02)
            def f(u, v, z=z, r=r): c = 1-2*v; q = math.sqrt(max(0, 1-c*c)); d = Vector((q*math.cos(2*math.pi*u), q*math.sin(2*math.pi*u), c)); return Vector((0, 0, z))+d*r*R.uniform(.94, 1.01), d
            ivy(mb, R, f, round(L3(1150, 420, 70)*(r/.62)**2), L3(.072, .12, .27), ('#6F8A38', '#8CA648', '#53702F', '#7C963E'))
        tufts_at(mb, R, -.3, .3, -.3, .3, .60, L3(16, 7, 2)); 
        if C.lod < 2:
            with put(mb, 0, 0, .60): flowers(mb, R, [(R.uniform(-.3, .3), R.uniform(-.3, .3)) for _ in range(L3(10, 5, 0))], '#E8C25A')
        return mb, [((-.5, -.5, -.1), (.5, .5, .62))]
    return go
def handcart(R):
    """Carretto a mano con casse e ortaggi."""
    mb = MB()
    with tint(mb, '#A8764A'):
        for i in range(4): plank(mb, R, (0, lerp(-.42, .42, (i+.5)/4), .58), (1.5, .20, .05), long=0)
        for sg in (-1, 1): log(mb, R, (-.8, sg*.40, .54), (1.65, sg*.34, .70), .045, .032, wob=.05); [plank(mb, R, (0, sg*.45, .68+.15*i), (1.5, .04, .13), long=0) for i in (0, 1)]; [log(mb, R, (x, sg*.42, .52), (x, sg*.48, .95), .035, wob=.05, seg=1) for x in (-.7, .7)]
        plank(mb, R, (-.74, 0, .72), (.04, .86, .24), long=1); log(mb, R, (1.62, -.36, .70), (1.62, .36, .70), .03, wob=.05, seg=1); log(mb, R, (.9, 0, .55), (.95, 0, 0), .04, wob=.05, seg=1); log(mb, R, (-.25, -.62, .44), (-.25, .62, .44), .05, wob=.03, seg=1)
    for sg in (-1, 1):
        with put(mb, -.25, sg*.58, .44): wheel(mb, R, .44, .08)
    with put(mb, -.35, 0, .61): crate(mb, R, .5, .28)
    heap(mb, R, -.35, 0, .82, .40, .40, '#D9702E', L3(12, 8, 4), .08); heap(mb, R, .35, 0, .62, .55, .6, '#B98E52', L3(10, 7, 4), .15); tufts_at(mb, R, -.6, .4, -.3, .3, 0, L3(5, 3, 1))
    return mb, [((-.85, -.65, 0), (.8, .65, 1.0))]
HOLD = {"hold_wing_400_a": wing('a'), "hold_wing_400_dormer": wing('high'), "hold_wing_400_gate": wing('door'), "hold_wing_400_shop": wing('shop'), "hold_wing_end": wing_end, "hold_corner_house": corner_house, "hold_timber_house": timber_house, "hold_clock_tower": clock_tower, "hold_terrace_400": hold_terrace,
        "hold_stairs_360": wing_stairs, "hold_plaza_stairs": plaza_stairs, "hold_plaza_wall_300": plaza_wall('a'), "hold_plaza_wall_300_b": plaza_wall('b'), "hold_plaza_pillar": plaza_wall('corner'), "hold_fountain": fountain,
        "hold_stall_bread": hold_stall('bread', '#C8452F', '#EAD9B8'), "hold_stall_greens": hold_stall('greens', '#4F8A7A', '#EADDBE'), "hold_stall_books": hold_stall('books', '#D05A38', '#F0E2C4'), "hold_stall_cloth": hold_stall('cloth', '#D9A441', '#F0E4C6'), "hold_topiary_a": topiary('a'), "hold_topiary_b": topiary('b'), "hold_handcart": handcart,
        "hold_paving_a": paving(31), "hold_paving_b": paving(47)}
HOLD = {n_: weathered(f_, .55, .8) if not any(q in n_ for q in ("stall", "topiary", "handcart")) else f_ for n_, f_ in HOLD.items()}
