# Terza revisione delle stanze, gruppo C (eseguito da hollow_plains_interiors.py).
# Granaio delle decime, casa a due torri tonde, casa sul ponte, base del campanile, casa su pali del cacciatore. Coordinate prima di grow().
def dyed_sheet(mb, f, a, b, cs, q=.004):
    """Telo a due facce con il colore punto per punto: cs(u, v) -> terna."""
    def N(u, v): e = .01; u, v = min(u, 1-e), min(v, 1-e); return (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v)).normalized()
    for fl in (False, True): sheet(mb, lambda u, v: f(u, v)+N(u, v)*(-q if fl else q), a, b, PLASTER, cs, lambda u, v: (.3+.2*u, .3+.2*v), flip=fl)
def wheat_ear(mb, R, p, d, L=.16, col=None):
    """Spiga col suo stelo corto: p base, d direzione."""
    p, d = Vector(p), Vector(d).normalized(); e = p+d*L; rod(mb, p, e, .004, GOLDC, n=4); rod(mb, e, e+d*.085, .015, col or R.choice(('#E2BC58', '#D8A840', '#EBCB74')), .004, n=5)
def tiny_sheaf(mb, R, x, y, z, cord='#B0463A'):
    """Covoncino segnaconto, lungo una spanna, appeso per il cordoncino."""
    for i in range(7): a = -.36+.12*i; wheat_ear(mb, R, (x-a*.06, y-.006*(i % 2), z-.085), (a, -.10*(i % 2), 1), .085); rod(mb, (x-a*.06, y, z-.085), (x-a*.12, y, z-.135), .004, GOLDC, n=4)
    turn(mb, [(.012, -.012, .8), (.020, 0, 1), (.012, .012, .8)], cord, (x, y, z-.075), PLASTER, 9)
# ---------- granaio delle decime
def p_tithe_tally(R, w=1.42, h=.70):
    """Tavola delle decime senza parole: una colonna per famiglia, un covoncino per ogni sacco portato. La colonna vuota ha un fiore: quest'anno e' perdonata."""
    mb = MB(); [box(mb, R, (0, -.030, -h/2+h*(i+.5)/4), (w, .040, h/4-.006), R.choice(('#7E5636', '#8A5F3C', '#74502F')), 0, bev=.008) for i in range(4)]
    for z in (-h/2, h/2): box(mb, R, (0, -.045, z), (w+.12, .075, .065), '#5E4030', 0, bev=.014)
    for s_ in (-1, 1): box(mb, R, (s_*(w/2+.015), -.045, 0), (.065, .070, h), '#5E4030', 2, bev=.014); soft(mb, (s_*(w/2+.015), -.085, h/2-.015), (.035, .018, .035), IRONC, 2, 0, 8, 5)
    cols, N = ('#B0463A', '#3F6E9A', '#D9A23A', '#5F7A42', '#8E5A86', '#C9683E'), (3, 2, 4, 0, 3, 2)
    for i, (c, n) in enumerate(zip(cols, N)):
        x = -w/2+.12+(w-.24)*i/5; turn_y_at(mb, (x, -.060, h/2-.115), .064, .024, c); turn_y_at(mb, (x, -.074, h/2-.115), .046, .016, CREAM)          # tondo dipinto della famiglia
        with put(mb, x, -.084, h/2-.115):                                                             # il segno: ruota, onda, foglia, sole, croce di assi, casa
            if i in (0, 3): [rod(mb, (0, 0, 0), (.028*math.cos(a), 0, .028*math.sin(a)), .004, '#4A3428', n=4) for a in (math.pi*k/(3 if i else 2) for k in range(6 if i else 4))]
            elif i == 1: tube(mb, [(-.024, 0, 0), (-.010, 0, .012), (.006, 0, -.012), (.024, 0, .004)], .005, col='#4A3428', n=5, reg=PLASTER)
            elif i == 2: soft(mb, (0, 0, -.022), (.022, .008, .046), '#5F7A42', 1.7, 0, 9, 6, reg=PLASTER)
            else: [seg(mb, R, (s_*.024, 0, -.016), (0, 0, .020), (.007, .006), '#4A3428', .001) for s_ in (-1, 1)]; i == 5 and seg(mb, R, (-.022, 0, -.016), (.022, 0, -.016), (.007, .006), '#4A3428', .001)
        for k in range(4):
            z = h/2-.215-.120*k; rod(mb, (x, -.045, z), (x, -.105, z+.010), .006, '#C99A5A', n=6, reg=W_PAINT[1])
            if k < n: tiny_sheaf(mb, R, x, -.090, z, c)
        if not n: turn(mb, [(.010, -.02, .8), (.014, 0, 1), (.010, .02, .8)], CREAM, (x, -.092, h/2-.255), PLASTER, 8); rod(mb, (x, -.092, h/2-.335), (x, -.095, h/2-.20), .004, '#5F7A42', n=4); [soft(mb, (x+.022*math.cos(a), -.104, h/2-.21+.022*math.sin(a)), (.026, .012, .026), '#F0E8D8', 2, 0, 7, 5) for a in (1.0472*q for q in range(6))]; soft(mb, (x, -.112, h/2-.205), (.018, .012, .018), '#D9A23A', 2, 0, 7, 5)
    return mb
def p_harvest_crown(R, r=.55, drop=1.0):
    """Corona del raccolto: cerchio di spighe a quattro archi, nastri e grappoli di mais, appesa alla catena del tetto con la sua fune. Origine al gancio."""
    mb = MB(); zc = -drop; T = Vector((0, 0, zc+.62)); rope(mb, (0, 0, .02), tuple(T+Vector((0, 0, .02))), '#C9A468', .013, 12); ring_rod(mb, (0, 0, zc), r, .034, '#C99A4A', 40, 'z', THATCH)
    for i in range(130): a = 6.2832*i/130; o = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0)); q = (-.45, .1, .6)[i % 3]; wheat_ear(mb, R, o*r+Vector((0, 0, zc+.03*q)), o*(.55+.2*abs(q))+t*.9+Vector((0, 0, q)), .10)
    for i in range(4):                                                                               # quattro archi che si chiudono in cima
        a = math.pi/4+math.pi*i/2; o = Vector((math.cos(a), math.sin(a), 0)); P = [o*r*math.cos(u)+Vector((0, 0, zc+.60*math.sin(u))) for u in (math.pi/2*k/8 for k in range(9))]; tube(mb, P, .022, .018, '#C99A4A', 7, THATCH, 3)
        [wheat_ear(mb, R, P[k], (P[k+1]-P[k])*4+o*.35*s_+Vector((-o.y, o.x, 0))*.4*s_, .07) for k in range(8) for s_ in (-1, 1)]
    turn(mb, [(.03, -.05, .8), (.055, 0, 1), (.03, .05, .9)], REDCORD, tuple(T), PLASTER, 12)
    for i, c in enumerate(('#B0463A', '#3F6E9A', '#D9A23A', '#5F7A42')):
        a = math.pi*i/2; o = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-o.y, o.x, 0)); L = .52+.08*(i % 2)
        for s_ in (-1, 1): p = o*(r+.02)+t*.035*s_+Vector((0, 0, zc-.03)); g = lambda u, v, p=p, s_=s_: p+t*((u-.5)*.05+.05*s_*v)+o*.022*math.sin(v*7+s_)+Vector((0, 0, -L*(1-.12*(s_ > 0))*v)); tn = tint(mb, c); tn.__enter__(); both_sheet(mb, g, 2, 12); tn.__exit__(None, None, None)
        soft(mb, tuple(o*(r+.03)+Vector((0, 0, zc-.055))), (.075, .075, .05), c, 2.4, .05, 10, 7)
        b = o*.0+Vector((.10*math.cos(a+.8), .10*math.sin(a+.8), zc+.30)); rod(mb, T-Vector((0, 0, .04)), b, .004, ROPE, n=4); soft(mb, tuple(b-Vector((0, 0, .15))), (.052, .052, .16), ('#E2A83A', '#C9683E')[i % 2], 2.2, .03, 11, 9); [rod(mb, b-Vector((0, 0, .01)), b+Vector((.05*math.cos(q), .05*math.sin(q), .035)), .012, '#D9C48A', .003, n=5) for q in (0, 2.1, 4.2)]
    return mb
def p_grain_heap(R, w=1.20, d=.98, h=.44):
    """Il grano appena trebbiato: cono di chicchi, pala di legno piantata, vaglio appoggiato e un sacchetto a meta'."""
    mb = MB(); f = lambda x, y: h*max(0, 1-math.sqrt((2*x/w)**2+(2*y/d)**2)*(1+.10*n3((x*2, y*2, 4), 1.)))**.80
    def cs(u, v): k = .5+n3((u*26, v*22, 2), 1.); return tuple(lerp(p, q, min(1, max(0, k)))*(.80+.25*f(w*(u-.5), d*(v-.5))/h) for p, q in zip(hx('#DDA030'), hx('#FFD468')))
    sheet(mb, lambda u, v: Vector((w*(u-.5), d*(v-.5), f(w*(u-.5), d*(v-.5))+.004+.006*n3((u*30, v*30, 1), 1.))), 40, 32, PLASTER, cs, lambda u, v: (.2+.5*u, .2+.5*v))
    for i in range(420):                                                                             # chicchi rotolati via
        a, q = R.uniform(0, 6.28), abs(R.gauss(0, .30))+.55*(i % 3 > 0); x, y = w*.62*q*math.cos(a), d*.62*q*math.sin(a); z = f(x, y)+.006; b = R.uniform(0, 3.1); u, v = Vector((math.cos(b), math.sin(b), .2))*.013, Vector((-math.sin(b), math.cos(b), .2))*.006
        with tint(mb, R.choice(('#E2BC58', '#D2A03E', '#F0D488'))): p = Vector((x, y, z)); quad(mb, [p-u, p-v, p+u, p+v], PLASTER, 1.)
    with put(mb, -.12, .08, h*.66, 25, 14):                                                            # pala
        rod(mb, (0, 0, .10), (0, 0, 1.02), .017, '#A87848', .015, reg=W_PAINT[1]); box(mb, R, (0, 0, 0), (.27, .022, .34), '#B98A56', 2, bev=.009); box(mb, R, (0, 0, 1.03), (.13, .030, .030), '#8A5F3C', 0, bev=.008)
    with put(mb, .36, -.20, .125, 60, 0, 24):                                                            # vaglio
        turn(mb, [(0, 0, .8), (.255, 0, .9), (.29, .03, 1), (.30, .10, 1), (.282, .10, .8), (.262, .03, .7), (0, .015, .8)], '#C99A5A', reg=PLASTER, n=30); turn(mb, [(.24, .022, .8), (.16, .055, 1), (0, .075, 1)], '#F0C45C', (.01, 0, 0), PLASTER, 22, wob=.05); [ring_rod(mb, (0, 0, .022), q, .005, '#A87848', 26) for q in (.08, .15, .22)]; ring_rod(mb, (0, 0, .10), .294, .013, '#8A5F3C', 30)
    sack(mb, R, -.44, -.26, .72, '#D3BC8E'); return mb
@enrich('tithe_barn')
def _(rm, R, F):
    relight(rm, 1.05); b = rm.g['Base']; on_wall(rm, F, 'WallFront', p_tithe_tally(R), 8.68, 1.68, out=.10, solid=False); rm.put(p_harvest_crown(R, .55, .95), -1.66, 0, 20, 4.63, 'Base', False)
    rm.put(p_grain_heap(R), -2.0, -.10, 0, solid=False); rm.box((-2.52, -.54, 0), (-1.46, .34, .5)); on_wall(rm, F, 'WallRight', p_ledger_desk(R), 2.62, out=.38); rm.put(p_stool(R, .19, .47, '#8A5A36', '#B0463A'), 5.0, .36, 20)
    on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.35, 1.80, out=.10, solid=False); rm.light('omni', (5.45, -.30, 1.70), '#FFB45E', 2.0, 3.6, True); on_wall(rm, F, 'WallLeft', p_grain_bin(R), 4.44, out=.42)
# ---------- casa a due torri: la famiglia di tessitori
def bootie_pair(mb, x, y, z, col, s=1.):
    """Paio di scarpine di feltro appese per il laccio."""
    for s_ in (-1, 1):
        rod(mb, (x, y, z), (x+s_*.022*s, y-.004, z-.055*s), .0022, CREAM, n=4)
        with put(mb, x+s_*.026*s, y-.012, z-.115*s, s_*12, 58, 0, s): soft(mb, (0, -.020, 0), (.046, .092, .036), col, 2.4, .02, 12, 8); turn(mb, [(.018, .020, .8), (.024, .036, 1), (.026, .052, 1), (.018, .050, .5), (0, .030, .4)], CREAM, (0, .016, 0), PLASTER, 12); soft(mb, (0, -.030, .032), (.014, .014, .010), '#D9A23A', 2, 0, 7, 5)
def p_birth_bands(R, w=1.12):
    """Il ramo dei nati: una fascia tessuta per ogni figlio con le prime scarpine; l'ultima e' ancora da finire."""
    mb = MB(); f = lambda t: Vector((w*(t-.5), -.085-.012*math.sin(t*5), .035*math.sin(math.pi*t)+.012*math.sin(t*11))); tube(mb, [f(i/9) for i in range(10)], .026, .017, '#8A6038', 9, W_PAINT[1], 4, .20)
    for t, dx, dz in ((.10, -.05, .10), (.52, .06, .11), (.93, .07, .08)): p = f(t); tube(mb, [p, p+Vector((dx*.5, -.02, dz*.6)), p+Vector((dx, -.03, dz))], .011, .004, '#8A6038', 6, W_PAINT[1], 4); leaf_to(mb, R, p+Vector((dx, -.03, dz)), p+Vector((dx*1.7, -.05, dz+.07)), ('#6E8A4A', '#82A05A'))
    [rod(mb, (s_*w*.32, 0, .07), tuple(f(.5+s_*.32)), .010, IRONC, n=7) for s_ in (-1, 1)]
    P = (('#3E5E86', '#E6D8B8', '#D9A23A'), ('#A8432F', '#E6D8B8', '#3E5E86'), ('#5F7A42', '#EFE4CC', '#C9683E'), ('#8E5A86', '#E6D8B8', '#D9A23A'), ('#4E8A8E', '#F0E6D0', '#A8432F'))
    for i, cs3 in enumerate(P):
        t = .13+.185*i; p = f(t); L = (.62, .70, .64, .72, .40)[i]; bw = .118; C3 = [hx(c) for c in cs3]
        def cs(u, v, i=i, L=L, C3=C3):
            q = v*L/.052; k = int(q) % 6; x = abs(u-.5)*2
            if x > .84: return C3[0]
            if k in (0, 3): return C3[2] if k == 0 else C3[0]
            return C3[0] if abs(x-abs((q*(1 if i % 2 else .5)) % 2-1)) < .30 else C3[1]
        dyed_sheet(mb, lambda u, v: p+Vector(((u-.5)*bw, -.030-.010*math.sin(v*6+i)*v, .030-L*v)), 12, 56, cs)
        z1 = p.z+.030-L
        if i < 4: [rod(mb, (p.x+(k/6-.5)*bw*.92, p.y-.030, z1+.005), (p.x+(k/6-.5)*bw, p.y-.034, z1-.045), .004, cs3[k % 3], n=4) for k in range(7)]; bootie_pair(mb, p.x, p.y-.045, z1+.035, cs3[2 if i % 2 else 0], 1.05)
        else: [rod(mb, (p.x+(k/8-.5)*bw*.92, p.y-.030, z1+.005), (p.x+(k/8-.5)*bw*1.1, p.y-.030, z1-.22), .0024, '#EFE4CC', n=4) for k in range(9)]; box(mb, R, (p.x, p.y-.034, z1-.225), (bw+.05, .020, .022), '#B98A56', 0, bev=.005); box(mb, R, (p.x+.012, p.y-.044, z1-.03), (.15, .016, .022), '#8A5A36', 0, Matrix.Rotation(.12, 4, 'Y'), .006); tube(mb, [(p.x+.08, p.y-.044, z1-.03), (p.x+.11, p.y-.05, z1-.12), (p.x+.07, p.y-.05, z1-.24), (p.x+.10, p.y-.05, z1-.34)], .003, col='#A8432F', n=5, reg=PLASTER)
    return mb
def skein_loop(mb, x, y, z, col, L=.40, tw=0.):
    """Matassa appesa: quattro fili grossi a occhiello, stretta in basso dalla sua fascetta."""
    for j in range(4): q = .008*(j-1.5); w_ = .040+.008*(j % 2); tube(mb, [(x+q, y-.014, z+.012), (x-w_+q, y-.018+q, z-L*.30), (x-w_*.75+q+tw*.02, y-.020-q, z-L*.72), (x+q+tw*.03, y-.022, z-L), (x+w_*.75+q+tw*.02, y-.026+q, z-L*.70), (x+w_+q, y-.024-q, z-L*.28), (x+q, y-.014, z+.012)], .0155, col=tuple_hex(col, 1.+.06*(j % 2)), n=7, reg=PLASTER, k=4)
    turn(mb, [(.040, -.014, .8), (.050, 0, 1), (.040, .014, .8)], CREAM, (x+tw*.02, y-.022, z-L*.78), PLASTER, 12)
def p_skein_wall(R, w=1.10):
    """Asse coi pioli e le matasse tinte in casa, dal blu al rosso; sopra, i rocchetti."""
    mb = MB(); box(mb, R, (0, -.022, 0), (w, .040, .115), '#8A5A36', 0, bev=.012); box(mb, R, (0, -.085, .085), (w+.06, .17, .030), '#9A6A40', 0, bev=.010); [seg(mb, R, (s_*(w/2-.10), -.02, -.02), (s_*(w/2-.10), -.14, .075), (.030, .030), '#8A5A36', .006) for s_ in (-1, 1)]
    for i, c in enumerate(('#2F4E7A', '#4E7A9E', '#8EA8B0', '#E6D8B8', '#D9A23A', '#C9683E', '#A8432F')): x = -w/2+.09+(w-.18)*i/6; rod(mb, (x, -.03, -.01), (x, -.12, .012), .011, '#C99A5A', n=8, reg=W_PAINT[1]); skein_loop(mb, x, -.055, -.012, c, (.40, .46, .38, .44, .48, .39, .45)[i], R.uniform(-1, 1))
    for i, c in enumerate(('#A8432F', '#E6D8B8', '#3E5E86', '#D9A23A', '#5F7A42', '#E6D8B8', '#8E5A86')): x = -w/2+.12+(w-.26)*i/6; turn(mb, [(.034, 0, .7), (.036, .010, 1), (.014, .014, .8), (.030, .020, .9), (.033, .050, 1), (.030, .080, .9), (.014, .086, .8), (.036, .090, 1), (.034, .100, .9), (0, .102, .8)], c, (x, -.09, .100), PLASTER, 14); [turn(mb, [(.034, z, .7), (.0375, z+.006, 1), (.034, z+.012, .9)], '#B98A56', (x, -.09, .100), PLASTER, 14) for z in (0, .089)]
    return mb
def p_toy_spill(R):
    """Giochi lasciati sul tappeto: cubi dipinti, anelli da impilare, carretto a tirare e palla di lana."""
    mb = MB(); C6 = ('#A8432F', '#3E5E86', '#D9A23A', '#5F7A42', '#E6D8B8', '#C9683E')
    for i, (x, y, z, a) in enumerate(((0, 0, 0, 12), (.115, .02, 0, -18), (.055, .012, .095, 34), (-.16, -.13, 0, 50), (.24, -.12, 0, 5))): box(mb, R, (x, y, z+.047), (.092, .092, .092), C6[i], 2, Matrix.Rotation(math.radians(a), 4, 'Z'), .012)
    with put(mb, -.30, .13, 0): turn(mb, [(.075, 0, .7), (.08, .012, 1), (.010, .018, .8), (.010, .16, 1), (0, .165, 1)], '#B98A56', reg=PLASTER, n=16); [turn(mb, [(.012, z-.013, .7), (r-.012, z-.014, .8), (r, z, 1), (r-.012, z+.014, 1), (.012, z+.013, .9)], C6[i], reg=PLASTER, n=20, sm=1) for i, (z, r) in enumerate(((.032, .070), (.062, .059), (.092, .048), (.120, .037)))]
    with put(mb, .10, -.33, 0, 28):
        box(mb, R, (0, 0, .068), (.24, .13, .020), '#B98A56', 0, bev=.006); [box(mb, R, (0, s_*.062, .098), (.24, .012, .050), C6[1], 0, bev=.004) for s_ in (-1, 1)]; [box(mb, R, (s_*.115, 0, .098), (.012, .13, .050), C6[1], 1, bev=.004) for s_ in (-1, 1)]; [turn_y_at(mb, (sx*.075, sy*.078, .042), .042, .020, C6[2]) for sx in (-1, 1) for sy in (-1, 1)]; [soft(mb, (-.05+.05*i, .01*(-1)**i, .078), (.055, .055, .055), C6[(i*2+3) % 6], 2, .04, 10, 7) for i in range(3)]
        tube(mb, [(.12, 0, .075), (.20, .03, .010), (.30, -.03, .008), (.36, .05, .008)], .005, col=CREAM, n=5, reg=PLASTER); soft(mb, (.37, .055, 0), (.030, .030, .026), C6[0], 2, 0, 8, 6)
    soft(mb, (.34, .12, 0), (.13, .13, .125), '#4E8A8E', 2, .03, 16, 11, THATCH); [ring_rod(mb, (.34, .12, .062), .0655, .0035, '#76AEB0', 22, ax) for ax in 'xyz']; tube(mb, [(.40, .14, .012), (.47, .22, .006), (.40, .30, .006), (.50, .34, .006)], .004, col='#4E8A8E', n=5, reg=PLASTER); return mb
def ungrow(rm, k, X, Y):
    """Punto della pianta originale che grow() porta in (X, Y): serve ai pezzi appesi ai muri tondi fuori centro."""
    def inv(U, H): d = k*H-abs(U); return math.copysign(H-d, U) if d < WALL_BAND else U*(H-WALL_BAND)/(k*H-WALL_BAND)
    return inv(X, rm.info['size'][0]/2), inv(Y, rm.info['size'][1]/2)
@enrich('house_twin')
def _(rm, R, F):
    c1, c2 = (-1.72, .42), (1.72, -.62)
    def hang(p, c, r, deg, inset, z): t = math.radians(deg); q = r*1.3-inset; rm.put(p, *ungrow(rm, 1.3, c[0]*1.3+q*math.cos(t), c[1]*1.3+q*math.sin(t)), deg-90, z, 'WallFront', False)
    hang(p_birth_bands(R), c2, 1.80, 236, .11, 1.70); hang(p_skein_wall(R), c1, 2.55, 229, .10, 1.62); rm.put(p_toy_spill(R), c2[0]+.10, c2[1]-.42, 20, .024, solid=False)
    hang(p_shelf(R, .82, 2, .24, .34, '#8A5A36', fill_linen), c2, 1.80, 289, .08, 1.36); rm.put(p_floor_cushion(R, .52, '#3E5E86'), c1[0]-.95, c1[1]-1.05, 38, .004, solid=False); rm.put(p_floor_cushion(R, .50, '#C9683E'), c1[0]-.25, c1[1]-1.28, 8, .004, solid=False)
    rm.light('omni', (c1[0]-1.35, c1[1]-1.0, 1.75), '#FFD7A0', 1.2, 3.6); rm.light('omni', (c2[0]-.2, c2[1]-.4, 1.9), '#FFD7A0', 1.0, 3.4)
# ---------- casa sul ponte: il corriere
def parcel_box(mb, R, x, y, z, s, rz=0, paper='#C9A06A', cord='#A8432F', seal=True):
    """Pacco di carta con lo spago incrociato, il fiocco e il cartellino."""
    w, d, h = s
    with put(mb, x, y, z, rz):
        box(mb, R, (0, 0, h/2), s, paper, 0, bev=.012); [box(mb, R, (0, 0, h/2), q, cord, 0, bev=.002) for q in ((w+.008, .010, h+.008), (.010, d+.008, h+.008))]
        [ring_rod(mb, (s_*.026, 0, h+.012), .024, .0045, cord, 12, 'z') for s_ in (-1, 1)]; soft(mb, (0, 0, h), (.020, .020, .016), cord, 2, 0, 8, 5)
        if seal: box(mb, R, (w*.28, -d/2-.007, h*.45), (.060, .005, .038), '#EFE4CC', 0, Matrix.Rotation(.18, 4, 'Y'), .001)
def p_parcel_bench(R, w=1.60, d=.44):
    """Panca delle consegne: pacchi di ogni forma pronti a partire. Uno e' un violino, uno un alberello, uno e' tornato indietro."""
    mb = MB(); h = .36; [box(mb, R, (0, -d/2+d*(i+.5)/3-d/2, h), (w, d/3-.010, .035), R.choice(('#9A6A40', '#8A5A36', '#A67646')), 0, bev=.008) for i in range(3)]; [box(mb, R, (sx*(w/2-.10), y, h/2), (.07, .06, h), '#7A4E30', 2, bev=.010) for sx in (-1, 0, 1) for y in (-.05, -d+.05)]; box(mb, R, (0, -d/2, .11), (w-.10, d-.10, .025), '#8A5A36', 0, bev=.006); z0 = h+.018
    parcel_box(mb, R, -.55, -.23, z0, (.40, .30, .24), 4, '#C9A06A', '#A8432F'); parcel_box(mb, R, -.60, -.22, z0+.24, (.26, .22, .13), -14, '#7E9AA6', '#E6D8B8'); parcel_box(mb, R, -.06, -.27, z0, (.30, .24, .16), -8, '#D9BE8E', '#3E5E86'); parcel_box(mb, R, -.03, -.25, z0+.16, (.20, .18, .10), 22, '#B8604A', '#E6D8B8')
    turn(mb, [(0, 0, .6), (.150, 0, .7), (.152, .15, 1), (.160, .152, .8), (.160, .20, 1), (0, .205, 1)], '#E2CC9A', (.36, -.23, z0), PLASTER, 30); [turn(mb, [(.151, z, .7), (.156, z+.012, 1), (.151, z+.024, .8)], '#4E7A8E', (.36, -.23, z0), PLASTER, 30) for z in (.045, .100)]; [soft(mb, (.36+.045*math.cos(a), -.23+.045*math.sin(a), z0+.200), (.075, .045, .035), '#4E7A8E', 2.2, .03, 10, 6) for a in (.4, 2.5, 4.6)]
    with put(mb, .665, -.13, z0, -8, -9):                                                             # il violino incartato
        P = '#CDAE78'; soft(mb, (0, 0, 0), (.21, .085, .22), P, 2.4, .03, 18, 10); soft(mb, (0, 0, .17), (.165, .078, .18), P, 2.4, .03, 16, 9); soft(mb, (0, 0, .32), (.060, .050, .30), P, 3, .03, 12, 9); [ring_rod(mb, (0, 0, z), r, .006, '#A8432F', 18) for z, r in ((.185, .060), (.345, .040), (.52, .034))]; [soft(mb, (s_*.022, -.050, .175), (.045, .018, .030), '#A8432F', 2, 0, 9, 6) for s_ in (-1, 1)]
    with put(mb, .60, -.70, 0):                                                                       # alberello nella tela di sacco
        soft(mb, (0, 0, 0), (.24, .24, .22), '#C6A878', 2.3, .07, 16, 10); turn(mb, [(.040, .185, .8), (.052, .205, 1), (.036, .225, .8)], '#A8432F', reg=PLASTER, n=12); tube(mb, [(0, 0, .19), (.015, .01, .42), (-.01, 0, .66), (.01, .01, .86)], .013, .006, '#7A5636', 7, W_PAINT[1])
        for i in range(30): a, z = 2.4*i, R.uniform(.42, .92); q = R.uniform(.05, .17)*(1.25-z*.7); soft(mb, (q*math.cos(a), q*math.sin(a), z), (.085, .060, .030), ('#6E9A40', '#82AC4C', '#5E8A38')[i % 3], 1.8, .10, 8, 5)
        [tube(mb, [(0, 0, z), (.05*math.cos(a), .05*math.sin(a), z+.05), (.14*math.cos(a), .14*math.sin(a), z+.08)], .006, .003, '#7A5636', 5, W_PAINT[1], 4) for z, a in ((.44, .6), (.52, 2.7), (.60, 4.5), (.68, 1.4), (.76, 3.6))]
    parcel_box(mb, R, -.45, -.23, .125, (.46, .28, .17), 0, '#B98A58', '#5F7A42', False); parcel_box(mb, R, .10, -.22, .125, (.34, .26, .13), 7, '#8E7A6A', '#C9A46A', False)
    for i, (x, c) in enumerate(((.42, '#E2CC9A'), (.50, '#C9A06A'), (.46, '#EFE4CC'))): z = .165+.07*(i == 2); rod(mb, (x, -.40, z), (x+.01, -.06, z), .036, c, n=14); [ring_rod(mb, (x, y, z), .037, .004, '#A8432F', 14, 'y') for y in (-.33, -.13)]
    return mb
def p_route_board(R, w=1.12, h=.76):
    """Il giro del corriere: fiume dipinto, casette sui pioli, filo rosso teso da una all'altra. Il filo finisce prima dell'ultima casa e il rocchetto pende."""
    mb = MB(); [box(mb, R, (0, -.025, -h/2+h*(i+.5)/4), (w, .034, h/4-.004), tuple_hex('#A9B07A', R.uniform(.93, 1.07)), 0, bev=.005) for i in range(4)]; [box(mb, R, (0, -.035, s_*h/2), (w+.10, .060, .055), '#7A4E30', 0, bev=.012) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.035, 0), (.055, .058, h), '#7A4E30', 2, bev=.012) for s_ in (-1, 1)]
    riv = lambda t: Vector((w*(-.47+.94*t), -.045, .10*math.sin(t*6.2)-.06+.05*t)); W_ = lambda t: .034+.014*math.sin(t*9)
    dyed_sheet(mb, lambda u, v: riv(u)+Vector((0, 0, (v-.5)*2*W_(u))), 44, 4, lambda u, v: hx('#4E8AA8') if abs(v-.5) < .3 else hx('#86B4BE'), .002)
    for x, z, s_ in ((-.44, .22, 1.), (-.30, .27, .8), (.10, .26, 1.), (.22, .30, .8), (.44, -.24, 1.), (-.12, -.28, .9), (.30, -.29, .8)): [soft(mb, (x+dx, -.055, z+dz), (.060*s_, .030, .060*s_), c, 2.2, .06, 10, 7) for dx, dz, c in ((0, 0, '#5F7A42'), (.035*s_, -.012, '#6E8E4A'), (-.03*s_, -.010, '#547038'))]
    H = [(-.42, -.24, '#A8432F'), (-.22, -.10, '#3E5E86'), (-.33, .13, '#D9A23A'), (-.02, .16, '#A8432F'), (.12, -.17, '#8E5A86'), (.30, .13, '#3E5E86'), (.45, .24, '#77757C')]
    for x, z, c in H:
        with put(mb, x, -.062, z): box(mb, R, (0, 0, .028), (.062, .040, .056), '#EBDDBB', 0, bev=.004); [seg(mb, R, (s_*.046, 0, .050), (0, 0, .092), (.050, .010), c, .002) for s_ in (-1, 1)]; box(mb, R, (0, -.021, .020), (.016, .004, .034), '#5E3E2A', 2, bev=.001); soft(mb, (0, -.020, -.026), (.018, .018, .018), BRASS, 2, 0, 8, 6)
    Q = [Vector((x, -.090, z-.016)) for x, z, _ in H[:6]]
    for a, b_ in zip(Q, Q[1:]): tube(mb, [a, a.lerp(b_, .5)-Vector((0, 0, .008)), b_], .0042, col='#C4322A', n=5, reg=PLASTER, k=4)
    e = Q[-1]; tube(mb, [e, e+Vector((.03, -.01, -.12)), e+Vector((.015, -.01, -.30)), e+Vector((.03, -.012, -.60))], .0042, col='#C4322A', n=5, reg=PLASTER, k=5); s = e+Vector((.03, -.012, -.66)); turn(mb, [(.028, 0, .7), (.030, .010, 1), (.012, .014, .8), (.026, .020, .9), (.028, .045, 1), (.012, .056, .8), (.030, .060, 1), (0, .070, .9)], '#C4322A', tuple(s), PLASTER, 14)
    with put(mb, .0, -.060, riv(.5).z-.035): curve_seg(mb, R, (-.075, 0, 0), (0, 0, .085), (.075, 0, 0), (.022, .022), '#8A5A36'); [rod(mb, (x, -.010, .02+.018*(1-abs(x)*12)), (x, -.010, .065), .0035, '#6E4630', n=4) for x in (-.045, 0, .045)]
    return mb
@enrich('house_bridge')
def _(rm, R, F):
    on_wall(rm, F, 'WallFront', p_parcel_bench(R), 5.98, out=.17); on_wall(rm, F, 'WallFront', p_route_board(R), 5.08, 1.62, out=.02, solid=False); rm.put(p_ribbon_ring(R, .52), .82, -.38, 10, 3.30, 'Ceiling', False)
    rm.put(p_rug_oval(R, .82, .46, ('#5F7A42', '#E6C6A0')), .48, .98, 0, .006, solid=False); rm.light('omni', (-1.6, -1.0, 1.9), '#FFD09A', 1.2, 3.6)
# ---------- base del campanile
def p_station_mat(R, r0=.66, r1=1.12):
    """Stuoia ad anello coi posti dei tre campanari: ogni settore ha il colore della sua fune, orme consumate dove si puntano i piedi."""
    mb = MB(); n, K = 7, 120; w = (r1-r0)/n; C3 = [hx(c) for c in ('#C2493C', '#F2E4C0', '#4E9A92')]; J = hx('#A87840'); a0 = math.radians(20)
    def col(a, i): q = ((a-a0) % 6.2832)/2.0944; k = int(q) % 3; e = min(q % 1, 1-q % 1); return J if e < .022 else tuple(c*(.86 if i % 2 else 1.)*(.80 if abs(e-.41) < .035 and 1 < i < 5 else 1) for c in C3[k])
    for i in range(n):
        q0, q1 = r0+w*i, r0+w*(i+1); V, U, C_ = [], [], []
        for r, z, s_ in ((q1, .001, .55), (q1-w*.28, .019, 1.), (q0+w*.28, .019, .98), (q0, .001, .55)):
            for k in range(K): a = 6.2832*k/K; rr = r+.004*math.sin(a*40+i*2); V.append((rr*math.cos(a), rr*math.sin(a), z+.002*math.sin(a*60+i))); U.append(uv(PLASTER, .2+.5*tri_wave(a*3), .2+.08*i)); C_.append(tuple(c*s_*R.uniform(.93, 1.) for c in col(a, i)))
        mb.add(V, [(j*K+k, j*K+(k+1) % K, (j+1)*K+(k+1) % K, (j+1)*K+k) for j in range(3) for k in range(K)], U, C_)
    return mb
def p_bell_frame(R):
    """Campana nuova sul cavalletto da accordare: legature di ferro, giri di gesso, mazzuolo di legno e trucioli di bronzo nel piatto."""
    mb = MB(); w, z1 = '#7A5236', .98
    for s_ in (-1, 1):
        [seg(mb, R, (s_*.46, t*.27, 0), (s_*.40, t*.045, z1), (.075, .075), w, .012) for t in (-1, 1)]; seg(mb, R, (s_*.445, -.22, .22), (s_*.445, .22, .22), (.055, .055), w, .010); box(mb, R, (s_*.40, 0, z1-.10), (.095, .20, .030), IRONC, 1, bev=.005)
    box(mb, R, (0, 0, .22), (.90, .06, .06), w, 0, bev=.010); box(mb, R, (0, 0, z1+.04), (1.02, .135, .125), '#8E6240', 0, bev=.020); [box(mb, R, (x, 0, z1+.04), (.045, .150, .140), IRONC, 0, bev=.005) for x in (-.33, -.10, .10, .33)]; [rod(mb, (x, 0, z1+.02), (x, 0, z1-.10), .011, IRONC, n=8) for x in (-.05, .05)]
    with put(mb, 0, 0, .44): bell(mb, .245, .42, '#C08A3E'); [ring_rod(mb, (0, 0, z), r, .0045, '#F0E8D8', 34) for z, r in ((.145, .222), (.215, .196))]; rod(mb, (0, 0, .30), (0, 0, -.035), .012, IRONC, n=8); soft(mb, (0, 0, -.075), (.075, .075, .085), IRONC, 2, 0, 14, 9, reg=PLASTER)
    turn(mb, [(0, 0, .7), (.17, 0, .8), (.20, .035, 1), (.185, .035, .8), (.16, .012, .6), (0, .012, .6)], '#9A6A40', (0, 0, .005), PLASTER, 24); [soft(mb, (R.gauss(0, .06), R.gauss(0, .06), .016), (.028, .012, .010), BRASS, 2, .2, 7, 4) for _ in range(34)]
    with put(mb, .30, -.36, 0, 0, -14, 10): rod(mb, (0, 0, .06), (0, 0, .62), .014, '#C99A5A', .012, reg=W_PAINT[1]); turn(mb, [(0, .54, .7), (.050, .54, .8), (.058, .58, 1), (.058, .67, 1), (.050, .71, 1), (0, .71, .9)], '#8A5A36', reg=PLASTER, n=16); [ring_rod(mb, (0, 0, .10+.018*i), .016, .005, '#A83A30', 10) for i in range(6)]
    return mb
def p_change_board(R, w=1.24, h=.62):
    """Spartito delle campane: perle rosse, crema e verdi infilate su sei corde, una riga per ogni giro. Si legge con le dita, da sinistra a destra."""
    mb = MB(); [box(mb, R, (0, -.018, -h/2+h*(i+.5)/3), (w-.02, .026, h/3-.004), R.choice(('#6E4A30', '#7A5236', '#66442C')), 0, bev=.005) for i in range(3)]; [seg(mb, R, (-w/2-.05, -.050, s_*h/2), (w/2+.05, -.050, s_*h/2), (.055, .060), '#8E6240', .014) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.050, 0), (.055, .060, h+.02), '#8E6240', 2, bev=.014) for s_ in (-1, 1)]
    C3 = ('#B8362E', '#EADCC0', '#3F8A86'); G = ('012012012012', '021021102102', '102120210201', '120120021021', '210201012120', '012')
    for j, g in enumerate(G):
        z = h/2-.095-(h-.17)*j/5; tube(mb, [(-w/2+.02, -.060, z), (0, -.062, z-.008), (w/2-.02, -.060, z)], .0045, col=ROPE, n=5, reg=PLASTER, k=5)
        for k, q in enumerate(g): x = -w/2+.12+(w-.24)*(k+.18*(k % 3 == 0)-.18*(k % 3 == 2))/11; soft(mb, (x, -.062, z-.030-.006*math.sin(3*(x/w+.5))), (.050, .044, .050), C3[int(q)], 2, 0, 12, 8, reg=PLASTER)
    x = -w/2+.12+(w-.24)*3.3/11; tube(mb, [(x, -.062, h/2-.095-(h-.17)-.0), (x+.06, -.075, -h/2-.02), (x+.05, -.08, -h/2-.12)], .0045, col=ROPE, n=5, reg=PLASTER); [soft(mb, (x+.05+.012*i, -.08, -h/2-.17-.045*i), (.048, .044, .048), C3[i], 2, 0, 12, 8, reg=PLASTER) for i in range(3)]      # il giro ancora da comporre
    for i, c in enumerate(C3): x = -.22+.22*i; rod(mb, (x, -.02, h/2+.02), (x, -.02, h/2+.16), .010, '#8E6240', n=8); rod(mb, (x, -.02, h/2+.15), (x, -.10, h/2+.15), .008, IRONC, n=7); tube(mb, [(x, -.10, h/2+.15), (x, -.10, h/2+.135)], .006, col=c, n=6, reg=PLASTER); turn(mb, [(.048, 0, .7), (.050, .008, 1), (.036, .040, 1), (.028, .068, 1), (.010, .080, .9), (0, .082, .9)], BRASS, (x, -.10, h/2+.050), PLASTER, 16); soft(mb, (x, -.10, h/2+.034), (.018, .018, .020), IRONC, 2, 0, 8, 6)
    return mb
@enrich('bell_base')
def _(rm, R, F):
    at = ringer(rm, 2.45); l = rm.lights[0]; l['pos'] = [-1.02, 1.42, -1.12]; l['energy'] = round(l['energy']*.80, 3)                       # il lume non brucia piu' il muro alle sue spalle
    rm.put(p_station_mat(R), 0, 0, 0, .010, solid=False); at(p_bell_frame(R), 121, .58, rz=4); at(p_change_board(R), 193, .06, 1.55, 'WallLeft' if False else 'WallFront', False); at(p_cloaks(R, .85), 297, .15, 1.72, 'WallFront', False)
    rm.light('omni', (0, -.2, 2.3), '#FFE2B8', 1.7, 5.); rm.light('omni', (1.0, -1.4, 1.7), '#FFC98A', 1.1, 3.4)
# ---------- casa su pali: il cacciatore che pesca
def p_bark_canoe(R, L=2.7, b=.36):
    """Canoa di corteccia capovolta sulle catene del tetto: pannelli cuciti e impeciati, coste di cedro, bordi legati con la radice, due pagaie infilate sotto. Origine al piano dei bordi."""
    mb = MB(); wd = lambda u: b*max(0., 1-abs(u)**2.6)**.75+.010; top = lambda u: .33-.13*abs(u)**5; rim_ = lambda u: -.10*max(0., abs(u)-.55)**2*2.5
    def f(u, v, k=1.): a = v*math.pi/2; return Vector((L/2*u*(1-.13*abs(u)**5*max(0., math.cos(a))), k*wd(u)*math.copysign(abs(math.sin(a))**.80, a), rim_(u)+(top(u)-rim_(u))*k*max(0., math.cos(a))**.72))
    def cs(u, v): x = (2*u-1+1)*3.5; k = int(x) % 3; c = hx(('#D9B07A', '#C99A5E', '#E2C08E')[k]); g = .90+.16*n3((u*30, v*5, k), 1.); return tuple(q*g for q in (c if abs(v-.5) > .10 or int(x) % 2 else hx('#C08A52')))
    dyed_sheet(mb, lambda u, v: f(2*u-1, 2*v-1), 56, 18, cs, .006)
    for i in range(1, 7): u = -1+2*i/7; tube(mb, [f(u, -1+2*j/10, 1.018)+Vector((.006*(-1)**j, 0, 0)) for j in range(11)], .011, col='#3A2A22', n=5, reg=PLASTER, k=2); [rod(mb, f(u, q, 1.03)-Vector((.035, 0, 0)), f(u, q+.02, 1.03)+Vector((.035, 0, 0)), .004, '#E6D2A6', n=4) for q in (-.8+.2*j for j in range(9))]
    for s_ in (-1, 1):
        [tube(mb, [f(-1+2*i/20, s_)+Vector((0, s_*o, .012)) for i in range(21)], .014, col=c, n=6, reg=W_PAINT[1], k=2) for o, c in ((.012, '#8E5A34'), (-.016, '#A87040'))]
        for i in range(24): p = f(-.94+1.88*i/23, s_); ring_rod(mb, tuple(p+Vector((0, -s_*.002, .012))), .026, .0045, '#D9C49A', 8, 'x')
    for i in range(15): u = -.84+1.68*i/14; tube(mb, [f(u, -.97+1.94*j/8, .955) for j in range(9)], .011, col='#B47A48', n=5, reg=W_PAINT[1], k=2)
    for u in (-.55, 0, .55): q = f(u, 1); seg(mb, R, (q.x, -q.y, q.z+.015), (q.x, q.y, q.z+.015), (.055, .022), '#8E5A34', .006)
    for i, s_ in enumerate((-1, 1)):                                                                 # pagaie
        with put(mb, .10*s_, .10*s_, .060, 90-90*s_+5*s_): rod(mb, (-.70, 0, 0), (.38, 0, 0), .014, '#A87040', reg=W_PAINT[1]); soft(mb, (.60, 0, -.010), (.52, .150, .022), ('#A04E2C', '#4E6A4A')[i], 2.6, .02, 18, 6, reg=W_PAINT[1]); soft(mb, (-.71, 0, -.016), (.036, .10, .032), '#8E5A34', 2.5, 0, 9, 6)
    return mb
def p_flesh_beam(R):
    """Cavalletto da scarnire: mezzo tronco inclinato, pelle stesa col pelo sotto, coltello a due manici, secchio."""
    mb = MB(); A, B_ = Vector((-.55, 0, .16)), Vector((.45, 0, .74)); d = (B_-A).normalized(); up = Vector((-d.z, 0, d.x)); r = .135
    with tint(mb, '#A87848'): log(mb, R, tuple(A), tuple(B_), r, r*.95, wob=.05)
    [seg(mb, R, (.33, s_*.05, .60), (.42, s_*.22, 0), (.065, .065), '#7E5432', .012) for s_ in (-1, 1)]; seg(mb, R, (.375, -.13, .26), (.375, .13, .26), (.045, .045), '#7E5432', .008); [seg(mb, R, (-.47, s_*.06, .17), (-.50, s_*.17, 0), (.060, .060), '#7E5432', .012) for s_ in (-1, 1)]
    def f(u, v):
        t = .10+.80*u; a = (v-.5)*2*(1.55+.35*math.sin(u*3.1)+.16*math.sin(u*13)); q = min(1.45, abs(a)); s_ = math.copysign(1, a); ov = max(0., abs(a)-1.45)*r*1.6; p = A.lerp(B_, t)+(up*math.cos(q)+Vector((0, s_*math.sin(q), 0)))*(r+.020)
        return p+Vector((0, s_*.02*ov, -ov-.02*abs(math.sin(u*9+v*3))*(ov > 0)))
    def cs(u, v): k = n3((u*5, v*5, 3), 1.); e = min(u, 1-u, v, 1-v); return hx('#8E5A38') if e < .05 else tuple(lerp(p, q, min(1, max(0, .5+k))) for p, q in zip(hx('#E2C6A0'), hx('#D9A98A')))
    dyed_sheet(mb, f, 26, 28, cs, .007)
    for i in range(130): u, s_ = R.uniform(.02, .98), R.choice((0., 1.)); p = f(u, s_); e = p+Vector((R.uniform(-.02, .02), (s_*2-1)*.012, -R.uniform(.03, .06))); rod(mb, p, e, .005, R.choice(('#8E5A38', '#744528', '#A8704A')), .001, n=4)
    c = A.lerp(B_, .60)+up*(r+.045); K_ = [c+Vector((0, .19*q, -.040*q*q)) for q in (-1, -.5, 0, .5, 1)]; [seg(mb, R, a, b_, (.040, .006), STEEL, .001) for a, b_ in zip(K_, K_[1:])]; [rod(mb, K_[i], K_[i]+Vector((0, s_*.115, -.015)), .015, '#6E4630', .017, reg=W_PAINT[1]) for i, s_ in ((0, -1), (4, 1))]
    merge(mb, p_bucket(R, .13, .24, '#9AA6A0'), -.12, -.24, 0); return mb
def shift_piece(rm, nome, M):
    """Sposta un arredo gia' posato (M = nuova posa, in piedi dove stava quella vecchia)."""
    for p in rm.pieces:
        if p['nome'] == nome: v = rm.g[p['g']].v; v[p['a'][0]:p['b'][0]] = [M @ Vector(q) for q in v[p['a'][0]:p['b'][0]]]; p['at'] = M @ p['at']
@enrich('cd_stilt_hut')
def _(rm, R, F):
    shift_piece(rm, 'rods', Matrix.Translation((1.05, 1.22, 2.53)) @ Matrix.Rotation(-math.pi/2, 4, 'Z') @ Matrix.Translation((3.10, .95, 0)))       # le canne erano a terra lungo il muro: ora posano sulle catene
    rm.put(p_bark_canoe(R), 1.06, -1.30, 0, 2.52, 'Ceiling', False); on_wall(rm, F, 'WallLeft', p_flesh_beam(R), 1.98, out=.42); on_wall(rm, F, 'WallLeft', p_lure_board(R, .72, .66), 2.28, 1.62, out=.09, solid=False)
    on_wall(rm, F, 'WallFront', p_net_sack(R), 2.72, 1.72, out=.05, solid=False); rm.put(p_rug_oval(R, .72, .40, ('#4E6A4A', '#E2D2B0')), 1.55, 1.38, 90, .006, solid=False); rm.put(p_bone_lantern(R), 1.48, -2.74, 15, .445, solid=False); rm.light('omni', (1.48, -2.55, .95), '#FFB968', 1.0, 3.0, True)
FURNITURE.update({'tithe_tally': p_tithe_tally, 'harvest_crown': p_harvest_crown, 'grain_heap': p_grain_heap, 'birth_bands': p_birth_bands, 'skein_wall': p_skein_wall, 'toy_spill': p_toy_spill, 'parcel_bench': p_parcel_bench, 'route_board': p_route_board, 'bell_frame': p_bell_frame, 'change_board': p_change_board, 'bark_canoe': p_bark_canoe, 'flesh_beam': p_flesh_beam})
