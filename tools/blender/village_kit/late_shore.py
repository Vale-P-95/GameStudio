# ---------- riva dei Narrows, difetti visti da Valerio: scogli marini scolpiti al posto dei sassi verdi a facce piatte, battigia che rompe il bordo dritto dell'acqua,
# botteghe di Ponente con tinte che restano calde anche in ombra piena (l'ambiente di Narrows e' viola: una pietra grigio-sabbia li' diventa blu).
SHO_ROCK, SHO_WET, SHO_WEED, SHO_OCHRE, SHO_GUANO = ('#C0987E', '#A87F6C', '#D2AE8E', '#B48A74'), '#5E4C40', '#8A7434', '#B8A24C', '#E8D8B4'

def _sho_col(h, k=1.): return tuple(min(1., q*k) for q in hx(h))

def _sho_mix(a, b, t): t = max(0., min(1., t)); return tuple(p+(q-p)*t for p, q in zip(a, b))

def _sho_crag(mb, R, cx, cy, z0, top, rx, ry, lean=(0, 0), tide=.38, flat=0, beds=None):
    """Scoglio spaccato: un solido tagliato da piani inclinati (facce larghe, spigoli consumati), cenge orizzontali e crepe; nero e alghe fino alla marea, roccia calda sopra. Con `beds` (tinte) e' roccia asciutta a strati."""
    n, m = (L3(40, 24, 12), L3(32, 16, 8)) if beds else (L3(40, 22, 11), L3(26, 13, 7)) if not flat else (L3(24, 14, 8), L3(12, 8, 5)); sd = R.uniform(0, 90); hh = (top-z0)/2; cz = (top+z0)/2; cell = R.choice(S_PAINT); base = [_sho_col(c) for c in R.sample(SHO_ROCK, 2)]
    if flat: P_ = [(Vector((math.cos(a), math.sin(a), R.uniform(.1, .5))).normalized(), R.uniform(.72, .98)) for a in (6.2832*(i+R.uniform(-.3, .3))/7 for i in range(7))]+[(Vector((R.gauss(0, .06), R.gauss(0, .06), 1)).normalized(), .97)]
    else:
        P_ = [(Vector((math.cos(a), math.sin(a), R.uniform(.0, .55))).normalized(), R.uniform(.60, .95)) for a in (6.2832*(i+R.uniform(-.38, .38))/6 for i in range(6))]
        P_ += [(Vector((math.cos(a)*q, math.sin(a)*q, 1)).normalized(), R.uniform(.62, .86)) for a, q in ((R.uniform(0, 6.28), R.uniform(.35, 1.1)) for _ in range(5))]
    P_ += [(Vector((0, 0, -1)), 1.)]
    def rad(d):                                                                                 # minimo morbido fra i piani: spigoli vivi ma consumati
        q = sum(max(0., d.dot(nr)/h)**34 for nr, h in P_); return q**(-1/34)
    V, cs, us = [], [], []; wet, weed, och, gua = (_sho_col(c) for c in (SHO_WET, SHO_WEED, SHO_OCHRE, SHO_GUANO))
    for j in range(m+1):
        ph = math.pi*(1-j/m)
        for i in range(n):
            a = 6.2832*i/n; d = Vector((math.sin(ph)*math.cos(a), math.sin(ph)*math.sin(a), math.cos(ph))); r = rad(d); q = d*r
            w = q.z*hh*(3.1 if beds else 2.1)+(.12 if beds else .5)*q.x+.35*n3((q.x*1.5, q.y*1.5, sd), 1.); led = w-math.floor(w); led = led if led < .8 else (1-led)*4      # strati: sporgono piano, poi un gradino
            crack = max(0, .10-abs(n3((q.x*1.7, q.y*1.7, sd+q.z*.4), 1.)))/.10; side = 1-abs(d.z)**4
            k = 1+side*((.24 if beds else .11)*(led-.4)-.10*crack)+.06*n3((q.x*3.4, q.y*3.4, q.z*3.4+sd), 1.)+.03*n3((q.x*9, q.y*9, q.z*9+sd), 1.)
            t = (q.z+1)/2; p = Vector((cx+q.x*rx*k+lean[0]*t, cy+q.y*ry*k+lean[1]*t, cz+q.z*hh*(1+.05*n3((q.x*2.5, q.y*2.5, sd), 1.)))); V.append(p)
            g = _sho_mix(base[0], base[1], .5+1.5*n3((p.x*1.1, p.y*1.1, p.z*3.6), 1., 3)); g = _sho_mix(_sho_col(beds[math.floor(w) % len(beds)]), g, .30) if beds else g; q_ = (1-.38*crack)*(.86+.26*led); g = tuple(c*q_ for c in g)
            edge = tide+.22*n3((p.x*1.3, p.y*1.3, sd), 1.); hi = (p.z-tide)/max(.2, top-tide)
            if not beds and d.z > .35 and hi > .45: g = _sho_mix(g, och, min(.75, max(0, n3((p.x*1.7, p.y*1.7, sd+20), 1.)*4))); g = _sho_mix(g, gua, .8*max(0, min(1, (hi-.80)*6+n3((p.x*4, p.y*4, sd+31), 1.)*1.5)))
            if not beds: g = _sho_mix(weed if n3((p.x*2.2, p.y*2.2, p.z*4), 1., 5) > .10 else wet, g, (p.z-edge+.10)/.16)
            cs.append(g); f_ = .95 if flat else .42; us.append(uv(cell, tri_wave((p.x+p.y*.7)*f_+sd), tri_wave((p.z+p.y*.5-p.x*.2)*f_)))
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)]; mb.add(V, F, us, cs, smooth=True)
    for _ in range(L3(3, 1, 0) if top > .3 and not beds else 0):                                              # poche colonie di balani, fitte e piccole
        a0, z_ = R.randrange(n), tide*R.uniform(.35, .9); j = min(range(3, m-2), key=lambda q: abs(V[q*n+a0].z-z_)); c0 = V[j*n+a0]
        near = [v for v in V if (v-c0).length < .30]
        for _ in range(8):
            p = R.choice(near).lerp(c0, R.random()*.4); s_ = R.uniform(.45, .8)
            with put(mb, p.x, p.y, p.z, R.uniform(0, 360), R.uniform(-40, 40), 0, s_), tint(mb, R.choice(('#D8C6A4', '#C8B490'))): lathe(mb, [(.055, -.02, .8), (.036, .036, 1.1), (.016, .042, .6), (0, .02, .4)], PLASTER, n=6)
    return V

def _sho_ribbon(mb, p, a, l, w, col, dip=.10):
    """Nastro d'alga a pelo d'acqua, a due facce separate."""
    d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); P_ = [p+d*l*t+s*.10*math.sin(t*5+a)+Vector((0, 0, -dip*t+.03*math.sin(t*7+a))) for t in (0, .2, .4, .6, .8, 1)]
    for i, (q, r) in enumerate(zip(P_, P_[1:])):
        w0, w1 = w*(1-.03*i*i), w*(1-.03*(i+1)**2); vs = [q-s*w0, q+s*w0, r+s*w1, r-s*w1]
        with tint(mb, col): mb.add(vs, [(0, 1, 2, 3)], [uv(PLASTER, .3, .4)]*4, [.9, 1.05, 1.1, .95], smooth=False); mb.add(vs, [(3, 2, 1, 0)], [uv(PLASTER, .3, .4)]*4, [.7]*4, smooth=False)

def _sho_one_blade(mb, R): blade(mb, R, (0, 0, -.3), .05, .01, .1, 0, 1, 1.)                   # il kit vuole la superficie dell'erba in ogni pezzo

def _sho_reef(kind):
    def go(R):
        """Scogli marini. Quota 0 = pelo dell'acqua, il corpo scende di 3,2 m. a: denti alti 2,2 m; b: scoglio basso e largo, 0,8 m; c: coppia affusolata."""
        mb = MB(); _sho_one_blade(mb, R)
        L_ = dict(a=((-.2, .15, 2.25, 1.35, 1.10, (.18, 0)), (1.15, -.35, 1.25, .85, .75, (.12, -.1)), (-1.25, -.55, .85, .80, .70, (-.1, -.08)), (.25, -1.0, .42, .70, .55, (0, 0))),
                  b=((0, 0, .85, 1.35, .95, (.1, 0)), (1.25, .35, .42, .75, .60, (0, 0)), (-1.15, -.4, .30, .70, .50, (0, 0))),
                  c=((-.35, 0, 1.65, .85, .95, (-.22, .05)), (.80, .25, 1.05, .70, .65, (.16, 0)), (.35, -.85, .45, .75, .50, (0, 0))))[kind]
        for x, y, t, rx, ry, le in L_: _sho_crag(mb, R, x, y, -3.2 if t > .8 else -1.6, t, rx*1.12, ry*1.12, le)
        for _ in range(L3(16, 9, 4)):
            x, y, t, rx, ry, le = R.choice(L_); a = R.uniform(0, 6.28); _sho_ribbon(mb, Vector((x+math.cos(a)*rx*.92, y+math.sin(a)*ry*.92, .10)), a+R.gauss(0, .5), R.uniform(.2, .42), R.uniform(.03, .05), R.choice(('#A08438', '#B89A44', '#8C8040')))
        t = L_[0]; u = L_[1]
        return mb, [((t[0]-t[3]*.8, t[1]-t[4]*.8, -3), (t[0]+t[3]*.8, t[1]+t[4]*.8, t[2]*.85)), ((u[0]-u[3]*.75, u[1]-u[4]*.75, -3), (u[0]+u[3]*.75, u[1]+u[4]*.75, u[2]*.8))]
    return go

def coast_late_tideline(R):
    """Tratto di battigia di 5,5 m lungo X: lastre di scoglio basse a cavallo della riva, massi, ghiaia, un legno e alghe portate dall'onda. Quota 0 = pelo dell'acqua, terra verso -Y."""
    mb = MB(); _sho_one_blade(mb, R)
    for x, y, t, rx, ry in ((-2.3, .10, .24, .50, .36), (-1.45, .55, .12, .44, .40), (-.65, .15, .30, .42, .33), (.35, .60, .10, .46, .34), (1.0, -.05, .34, .48, .36), (1.75, .50, .16, .40, .32), (2.45, .10, .22, .42, .34), (-.2, 1.15, .02, .40, .30)):
        _sho_crag(mb, R, x, y, -.7, t+.06, rx*1.15, ry*1.15, tide=.13, flat=1)
    for _ in range(L3(16, 9, 4)):
        s = R.uniform(.14, .38); x = R.uniform(-2.7, 2.7); y = R.gauss(.1, .5)
        with tint(mb, R.choice(SHO_ROCK+('#8C7466', '#CBB79A'))): boulder(mb, R, (x, y, -.06-s*.1), (s*1.4, s*1.1, s*.75), .24)
    for _ in range(L3(46, 18, 0)):
        s = R.uniform(.035, .10); x = R.uniform(-2.8, 2.8); y = R.gauss(-.35, .28)+.18*math.sin(x*1.7)
        with tint(mb, R.choice(('#D8C2A0', '#B99A80', '#A88672', '#E6D8BC'))), put(mb, x, y, .02-y*.10, R.uniform(0, 360)): lathe(mb, [(s, 0, .7), (s*.9, s*.35, 1.), (0, s*.55, 1.1)], PLASTER, n=6)
    silver_log(mb, R, [(-1.9, -.75, .13), (-.8, -.52, .20), (.2, -.62, .10)], .085, .045, '#C9B08E')
    with tint(mb, '#C9B08E'): log(mb, R, (-.9, -.55, .20), (-.72, -.98, .34), .036, .012, wob=.2, seg=2)
    for _ in range(L3(34, 16, 6)):                                                               # riga d'alghe lasciata dall'onda
        x = R.uniform(-2.7, 2.7); y = -.30+.22*math.sin(x*1.7+.4)+R.gauss(0, .10); _sho_ribbon(mb, Vector((x, y, .07-y*.10)), R.uniform(0, 6.28), R.uniform(.18, .42), R.uniform(.02, .045), R.choice(('#9A7E38', '#B4963F', '#7C7034')), .02)
    shells_at(mb, R, -2.5, 2.5, -.75, -.35, L3(7, 3, 0))
    return mb, [((-2.7, -.2, -.8), (-1.9, .4, .2)), ((-1., -.1, -.8), (-.3, .4, .25)), ((.6, -.35, -.8), (1.4, .25, .3))]

# ---------- botteghe e soglia di Ponente: stessi modelli, tinte riscaldate
def _sho_warm_colour(c):
    r, g, b = c; l = .3*r+.59*g+.11*b
    if b >= g and b > r*1.02: q = tuple(min(1., l*1.9*k) for k in (1.40, 1.02, .58))             # ardesia e pietra blu: bruno caldo, non piu' inchiostro
    elif g > r*1.12: q = (r*1.30+.02, g*1.32, b*1.05)                                            # verde acqua di porte e teli: solo piu' chiaro
    elif r > g*1.9 and l < .5: q = (min(1., r*1.45), g*1.62, b*1.25)                             # intonaco rosa e corallo
    elif b > r*.42: q = tuple(min(1., l*1.30*k) for k in (1.80, 1.08, .40))                       # pietra e tela grigie: ocra chiara
    else: q = (r*1.40, g*1.34, b*1.05)                                                           # legni
    return tuple(min(1., max(0., v)) for v in q)

def _sho_warmed(name, fn):
    seed = SEED_AT.get(name, list(ALL).index(name))
    def go(_R):
        mb, boxes = fn(random.Random(900+seed*31)); glow = {i for f, u in zip(mb.f, mb.uv) if any(LITC[0] <= q[0] <= LITC[0]+LITC[2] and LITC[1] <= q[1] <= LITC[1]+LITC[3] for q in u) for i in f}
        mb.c = [c if i in glow else _sho_warm_colour(c) for i, c in enumerate(mb.c)]
        return mb, boxes
    return lit_blades(go)

LATE.update({"coast_late_reef_"+k: _sho_reef(k) for k in 'abc'}); LATE["coast_late_tideline"] = coast_late_tideline
for _sho_n in ('coast_shop_charts', 'coast_shop_sails'): LATE[_sho_n] = _sho_warmed(_sho_n, ALL[_sho_n])
# il vicolo di Ponente: case intere del porto, chiuse, con le stesse tinte riscaldate
for _sho_n, _sho_k in (('coast_late_lane_long', 'coast_house_pink_long'), ('coast_late_lane_gable', 'coast_house_pink'), ('coast_late_lane_loft', 'coast_loft_house')): LATE[_sho_n] = _sho_warmed(_sho_k, ALL[_sho_k])

def coast_late_lamp_post(R):
    """Il palo da lanterna di Stillmere senza i ciuffi al piede, neri in controluce: sassi e sabbia riportata. La lanterna sporge verso -Y."""
    mb, boxes = ALL['marsh_lamp_post'](R); keep = [i for i, m in enumerate(mb.m) if m != 1]
    for A_ in ('f', 'uv', 'm', 'sm'): L = getattr(mb, A_); setattr(mb, A_, [L[i] for i in keep])
    _sho_one_blade(mb, R)
    for i in range(L3(9, 6, 3)):
        a = .7*i+R.uniform(-.2, .2); s = R.uniform(.05, .11); r = .11+s*.8
        with tint(mb, R.choice(('#D8B488', '#C49A74', '#E2CBA4'))): boulder(mb, R, (math.cos(a)*r, math.sin(a)*r, .01), (s*1.3, s*1.1, s*.8), .22)
    return mb, boxes
LATE['coast_late_lamp_post'] = coast_late_lamp_post
BARE |= {'coast_late_lamp_post', 'coast_late_tideline', 'coast_late_reef_a', 'coast_late_reef_b', 'coast_late_reef_c'}    # niente erba di build.py al piede
