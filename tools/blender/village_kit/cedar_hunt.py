# ---------- Cedar Deep, nucleo dei cacciatori (cedar_hunt): cibo e punto di vedetta
# Rastrelliera di essiccazione (tavola "cedar-deep-estensione-5-moduli"), telai delle pelli (tavola "1-mappa"), vedetta su quattro pali, banco della selvaggina.
# Fronte verso -Y, origine al centro a terra, metri, eroe di riferimento 1,70 m. Prefisso hn_ per non pestare gli altri moduli.
HN_WOOD, HN_POLE, HN_DARK, HN_PALE = '#99562E', '#86502C', '#5E3420', '#C98C52'
HN_ROPE, HN_IRON, HN_STEEL = '#B48C50', '#4A4848', '#98A0AA'

def hn_pole(mb, R, a, b, r0, r1=None, col=HN_POLE, wob=.09, seg=None):
    with tint(mb, col): log(mb, R, a, b, r0, r1 or r0*.9, wob=wob, seg=seg)

def hn_wrap(mb, p, axis, r, turns=5, th=.022, gap=.040, col=HN_ROPE, twist=False, lite=False):
    """Legatura grossa: giri di corda attorno a un palo di raggio r lungo axis. twist = corda a trefoli (costa il triplo: solo dove si guarda da vicino);
    lite = anello a sezione quadra (80 triangoli al giro invece di 120), per le legature viste da lontano."""
    if not twist: th = min(th, .0165)
    if C.lod == 2:
        turns, gap = 1, .0; th *= 2.2
    elif C.lod == 1:
        turns, gap, th = 2, gap*2.2, th*1.5
    p, d = Vector(p), Vector(axis).normalized()
    s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .2 else Vector((1, 0, 0)); t = d.cross(s_); n = L3(10, 7, 5)
    for i in range(turns):
        c = p+d*(i-(turns-1)/2)*gap
        if lite and C.lod == 0: hn_ring(mb, c, d, s_, t, r+th*.5, th*1.08, col)
        else: cord(mb, [c+(s_*math.cos(a)+t*math.sin(a))*(r+th*.5)+d*.012*math.sin(a) for a in (6.2832*k/n for k in range(n+1))], th, col)

def hn_ring(mb, c, d, s_, t, r, th, col, n=10):
    V, Q = [], []
    for i in range(n):
        a = 6.2832*i/n; o = s_*math.cos(a)+t*math.sin(a); q = c+o*r+d*.012*math.sin(a)
        V += [q+o*th, q+d*th, q-o*th, q-d*th]; Q += [1.12, 1., .55, .72]
    cp_flat(mb, V, [(i*4+k, ((i+1) % n)*4+k, ((i+1) % n)*4+(k+1) % 4, i*4+(k+1) % 4) for i in range(n) for k in range(4)], col, Q, smooth=True)

def hn_knot(mb, R, p, r, twist=False, lite=False):
    """Croce di corda diagonale sopra un incrocio di pali."""
    if C.lod == 2: return
    for ax in ((.7, 0, .7), (.7, 0, -.7)): hn_wrap(mb, p, ax, r, 3, .020, .036, twist=twist, lite=lite)

def hn_disc(mb, R, x, y, rx, ry, col, z=.012, edge=None, scatter=0):
    """Chiazza di terra o cenere: orlo sfrangiato su piu' frequenze, anelli che schiariscono verso edge e schizzi staccati che ne rompono il contorno."""
    n = L3(52, 24, 9); sd = R.uniform(0, 90); base = hx(col); out = hx(edge or col)
    rings = ((.42, .012, 0.), (.66, .008, .12), (.86, .002, .48), (1., -.006, 1.))
    def rim(a): c, s_ = math.cos(a), math.sin(a); return 1+.19*n3((c*1.6, s_*1.6, sd), 1.2)+.15*n3((c*4.5, s_*4.5, sd+7), 1.3)
    def shade(px, py, t): m = 1+.34*n3((px*4.2, py*4.2, sd+3), 1.)+.16*n3((px*11, py*11, sd+5), 1.); return tuple(q*m for q in hn_mix(base, out, t))
    V = [Vector((x, y, z+.014))]; Cc = [shade(x, y, 0)]; F = []
    for j, (k, dz, t) in enumerate(rings):
        for i in range(n):
            a = 6.2832*i/n; q = k*(rim(a)+(R.uniform(-.075, .075) if k == 1. and C.lod == 0 else 0)); p = Vector((x+math.cos(a)*rx*q, y+math.sin(a)*ry*q, z+dz))
            V.append(p); Cc.append(shade(p.x, p.y, t))
        o = 1+j*n
        F += [(0, o+i, o+(i+1) % n) for i in range(n)] if j == 0 else [(o-n+i, o+i, o+(i+1) % n, o-n+(i+1) % n) for i in range(n)]
    hn_paint(mb, V, F, Cc)
    for _ in range(L3(scatter, scatter//3, 0)):
        a = R.uniform(0, 6.2832); d = rim(a)+R.uniform(-.03, .24); cx, cy = x+math.cos(a)*rx*d, y+math.sin(a)*ry*d; w = R.uniform(.012, .070)*(1.3-d*.4)
        V = [Vector((cx+math.cos(b)*w*R.uniform(.5, 1.5), cy+math.sin(b)*w*R.uniform(.4, 1.1), z-.003)) for b in (6.2832*i/5 for i in range(5))]
        m = R.uniform(.82, 1.12); hn_paint(mb, V, [tuple(range(5))], [tuple(q*m for q in out)]*5)

def hn_blade(mb, p, h, w, lean, az, col):
    d = Vector((math.cos(az), math.sin(az), 0)); s_ = Vector((-d.y, d.x, 0))*w/2; p = Vector(p)
    m = p+d*lean*h*.30+Vector((0, 0, h*.58)); t = p+d*lean*h+Vector((0, 0, h*(1-.25*lean)))
    V = [p-s_, p+s_, m+s_*.8, m-s_*.8, t]; F = [(0, 1, 2, 3), (3, 2, 4)]
    if C.lod: V, F = [p-s_, p+s_, t], [(0, 1, 2)]
    x0, x1, y0, y1 = HN_CLIP; V = [Vector((min(x1, max(x0, v.x)), min(y1, max(y0, v.y)), v.z)) for v in V]
    c = hx(col); o = getattr(mb, 't', None); mb.t = None
    mb.add(V, F, [uv(PLASTER, .5, .5)]*len(V), [tuple(min(1, v*k) for v in c) for k in ((.55, .55, 1., 1., 1.35) if not C.lod else (.55, .55, 1.3))], mat=2, smooth=False); mb.t = o

def hn_tufts(mb, R, pts, s=1.):
    """Ciuffi verdi della tavola (l'erba dell'atlante del kit e' paglierina): stessa sagoma dei ciuffi comuni, a colori di vertice."""
    cp_seed(mb)                                                                                  # la superficie dell'erba resta per prima nel file
    for x, y in pts:
        for _ in range((12, 6, 3)[C.lod]):
            hn_blade(mb, (x+R.gauss(0, .07), y+R.gauss(0, .06), -.03), R.uniform(.15, .42)*s, R.uniform(.030, .048)*(1, 1.8, 2.8)[C.lod], R.uniform(.2, .7), R.uniform(0, 6.28),
                     R.choice(('#688A2E', '#7C9C36', '#56762C', '#98A842')))

# ingombro in pianta di ogni pezzo (x0, x1, y0, y1): l'erba non lo allarga
HN_BOX = {'forest_drying_rack': (-1.876, 1.997, -.972, 1.017), 'forest_hide_frame': (-1.51, 1.422, -.522, 1.082), 'forest_hide_frame_b': (-1.222, 1.024, -.684, 1.156),
          'forest_hunter_lookout': (-1.921, 1.948, -3.857, 3.776), 'forest_game_table': (-1.188, 1.834, -.892, .921)}
HN_CLIP = (-9., 9., -9., 9.)

_hn_skirt0 = skirt
def skirt(mb, R, boxes, *a, **k):
    """L'erba ai piedi che aggiunge build.py: verde solo per i pezzi di questo modulo (segnati con mb.hn), identica per tutti gli altri."""
    global tufts
    if not getattr(mb, 'hn', False): return _hn_skirt0(mb, R, boxes, *a, **k)
    old, tufts = tufts, hn_tufts
    try: return _hn_skirt0(mb, R, boxes, *a, **k)
    finally: tufts = old

def hn_pebbles(mb, R, pts, s=.05):
    if C.lod == 2: return
    for x, y in pts:
        with tint(mb, R.choice(('#77726E', '#8C8580', '#6A6462'))), put(mb, x, y, 0, R.uniform(0, 360)):
            k = s*R.uniform(.7, 1.5); chunk(mb, R, (0, 0, k*.22), (k*1.5, k, k*.65), rot=False, fine=False)

# ---------- rastrelliera di essiccazione
def hn_embers(mb, R, x, y, rr):
    """Letto di brace: crepe accese a scaglie irregolari e tizzoni spezzati, neri sopra e rossi alla base."""
    o = getattr(mb, 't', None)
    for i in range(L3(46, 20, 7)):
        a = R.uniform(0, 6.2832); d = rr*R.random()**.6; cx, cy = x+math.cos(a)*d, y+math.sin(a)*d; w = R.uniform(.022, .050)*L3(1, 1.5, 2.6); g = R.uniform(0, 6.28); m = R.choice((3, 4, 4, 5))
        V = [Vector((cx+math.cos(g+6.2832*j/m)*w*R.uniform(.35, 1.4), cy+math.sin(g+6.2832*j/m)*w*R.uniform(.25, .9), .0455+R.uniform(0, .006))) for j in range(m)]
        mb.t = hx(R.choice(('#B82810', '#E0481A', '#FF7A20', '#8A1C0E') if d > rr*.45 else ('#FF7A20', '#FFB030', '#E0481A')))
        mb.add(V, [tuple(range(m))], [uv(FIRE, .5+.3*math.cos(j*2.1), .4+.3*math.sin(j*2.1)) for j in range(m)], [1.]*m, smooth=False)
    mb.t = o
    for i in range(L3(24, 11, 4)):
        a = R.uniform(0, 6.2832); d = rr*.95*math.sqrt(R.random()); p = Vector((x+math.cos(a)*d, y+math.sin(a)*d, .038))
        g = R.uniform(0, 3.14); u = Vector((math.cos(g), math.sin(g), 0))*R.uniform(.030, .075); v = Vector((-u.y, u.x, 0))*R.uniform(.28, .55); h = R.uniform(.022, .055)
        V = [p-u-v*.6, p+u*.7-v, p+u+v*.5, p-u*.5+v, p-u*.6+Vector((0, 0, h)), p+u*.3-v*.3+Vector((0, 0, h*1.3)), p+u*.4+v*.4+Vector((0, 0, h*.7))]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 6), (3, 0, 4), (3, 4, 6), (4, 5, 6)]
        k = R.choice(('#1E1614', '#2C201C', '#463632')); hot = hx('#C8381A' if R.random() < .55 else k); dk = hx(k)
        hn_paint(mb, V, F, [hot]*4+[dk, hn_mix(dk, hx('#8A807A'), R.uniform(0, .5)), dk], smooth=False)

def hn_hook(mb, x, zp, rp):
    """Anello sul palo e gancio a S; restituisce la quota della punta."""
    z = zp-rp
    if C.lod == 2:
        cord(mb, [Vector((x, 0, z)), Vector((x, 0, z-.22))], .014, HN_IRON); return z-.22
    cp_loop(mb, (x, 0, zp), rp+.018, rp+.018, .014, HN_IRON, k=L3(12, 8, 5), plane='yz')
    pts = [(0, z+.01), (0, z-.06), (.035, z-.105), (.055, z-.155), (.03, z-.20), (-.012, z-.205), (-.038, z-.17)]
    cord(mb, [Vector((x+dx, 0, qz)) for dx, qz in pts], .012, HN_IRON)
    return z-.19

def hn_paint(mb, V, F, C_, smooth=True):
    """Facce con un colore per vertice (colore gia' convertito con hx)."""
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, F, [uv(PLASTER, .45+.03*math.cos(i), .5+.03*math.sin(i)) for i in range(len(V))], [tuple(min(1., q) for q in c) for c in C_], smooth=smooth); mb.t = o

def hn_mix(a, b, t): t = min(1, max(0, t)); return tuple(p+(q-p)*t for p, q in zip(a, b))

def hn_fish(mb, R, x, z, L, sw=1):
    """Pesce intero appeso per la bocca: dorso blu lucido a sinistra, ventre chiaro a destra, corpo appena curvo (sw = verso), coda a forca."""
    n, m = L3(16, 9, 4), L3(14, 9, 5); tw = sw*.22; B = L*.90
    prof = ((0, .012), (.05, .046), (.14, .090), (.30, .120), (.46, .114), (.62, .082), (.78, .040), (.90, .022), (1., .030))
    def wd(t):
        for (a, ra), (b, rb) in zip(prof, prof[1:]):
            if t <= b: return lerp(ra, rb, (t-a)/(b-a))*L
        return prof[-1][1]*L
    def bend(t): return sw*L*.050*math.sin(t*3.6)-sw*L*.012
    def pt(t, a, k=1.):
        w = wd(t)*k; return Vector((x+math.cos(a)*w+bend(t), math.sin(a)*w*.56, z-t*B))
    # colore attorno alla sezione: c = -1 dorso, +1 ventre; il filo chiaro sul fianco fa il lucido
    stops = [(c, hx(h)) for c, h in ((-1., '#1F3242'), (-.66, '#34566E'), (-.44, '#C4DAE4'), (-.22, '#5E7E90'), (.10, '#98AAB0'), (.42, '#E6DEC8'), (1., '#FBF0D4'))]
    def shade(c, t):
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if c <= b: col = hn_mix(ca, cb, (c-a)/(b-a)); break
        col = hn_mix(col, hx('#2C4254'), (.10-t)*9)                                                # muso scuro
        if sw < 0 and c > -.2: col = hn_mix(col, hx('#D07A48'), (n3((t*6, c*2, 4), 1.3)-.12)*2.2)   # arrossatura sul fianco del secondo
        return tuple(q*(1+.07*n3((t*17, c*7, 9), 1.)) for q in col)
    V, Cc = [], []
    for i in range(n+1):
        t = i/n
        for k in range(m):
            a = 6.2832*k/m; V.append(pt(t, a+tw)); Cc.append(shade(math.cos(a), t))
    F = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n) for j in range(m)]+[tuple(range(m))[::-1], tuple(range(n*m, n*m+m))]
    hn_paint(mb, V, F, Cc)
    bx = x+bend(1.)
    def fin(p, col, q=(1., .72, .72)): cp_flat(mb, [Vector(v) for v in p], [tuple(range(len(p)))], col, list(q[:len(p)]), both=True)
    for sg in (-1, 1): fin(((bx, 0, z-B+.025), (bx+sg*L*.145+sw*L*.02, 0, z-L*1.11), (bx+sg*L*.010, 0, z-L*.985)), '#7A7C74', (1., 1.2, .7))
    xc = lambda t, c: x+bend(t)+c*wd(t)
    fin(((xc(.34, -.9), 0, z-L*.31), (xc(.46, -1)-L*.085, 0, z-L*.50), (xc(.54, -.9), 0, z-L*.49)), '#3C5262')
    fin(((xc(.64, -.9), 0, z-L*.58), (xc(.70, -1)-L*.050, 0, z-L*.70), (xc(.76, -.9), 0, z-L*.68)), '#3C5262')
    fin(((xc(.28, .6), -wd(.28)*.50, z-L*.26), (xc(.40, 1)+L*.075, -wd(.4)*.45, z-L*.43), (xc(.38, .4), -wd(.38)*.55-.006, z-L*.38)), '#B4A480')
    fin(((xc(.62, .9), 0, z-L*.56), (xc(.70, 1)+L*.060, 0, z-L*.69), (xc(.74, .9), 0, z-L*.66)), '#B4A480')
    if C.lod == 0:
        front = lambda t, c: pt(t, -math.acos(c))+Vector((0, -.004, 0))
        for sg in (1, -1):
            f = lambda t, c: (lambda p: Vector((p.x, -sg*abs(p.y), p.z)) if sg < 0 else p)(front(t, c))
            e = f(.125, -.10); cp_bead(mb, e, .027, '#F0C848'); cp_bead(mb, e+Vector((0, -sg*.021, 0)), .015, '#181410')
            cord(mb, [f(t, c) for t, c in ((.15, -.72), (.225, -.40), (.255, .05), (.225, .50), (.17, .82))], .0065, '#34485A')   # opercolo
            cord(mb, [f(t, c) for t, c in ((.015, .10), (.055, .50), (.10, .62))], .0045, '#243440')                             # bocca
            cord(mb, [f(t, -.20) for t in (.27, .40, .52, .64, .76, .86)], .0035, '#3E5866')                                     # linea laterale

def hn_meat(mb, R, x, z, L, w, col, sd, fat=True):
    """Trancio di carne secca: lembo grinzoso dai bordi irregolari e scuri, venature di grasso e colpi di lucido."""
    nu, nv = L3(6, 5, 2), L3(15, 8, 4)
    def half(t): return w/2*(.34+.66*min(1, t*4.5))*(1-.34*max(0, t-.82)/.18)*(1+.24*n3((t*5, sd, 0), 1.3)+.10*n3((t*15, sd, 4), 1.))
    def surf(u, t, sg):
        e = max(0, 1-abs(2*u-1)**3); xx = x+(2*u-1)*half(t)+.025*math.sin(t*5+sd)
        zz = z-L*t*(1+(.15*n3((u*4.5, sd, 3), 1.5) if t > .99 else 0))
        fold = .011*math.sin(t*19+u*4+sd)*e
        return Vector((xx, .018*math.sin(t*6+sd)+fold+sg*(.008+.028*e*(1+.4*n3((u*5, t*9, sd), 1.))), zz))
    base = hx(col); dark = hx('#3E120A' if fat else '#5A3A22'); lite = hx('#C8482A' if fat else '#C8A070')
    def shade(u, t, i, j):
        k = n3((u*3.2+t*2.0, t*8, sd), 1.5); c = hn_mix(base, lite, k*1.8) if k > 0 else hn_mix(base, dark, -k*1.6)
        c = tuple(q*(1+(.20 if fat else .05)*math.cos(t*19+u*4+sd)) for q in c)                                      # grinze
        if i in (0, nu) or j in (0, nv): return hn_mix(c, dark, .88)
        if i in (1, nu-1) or j in (1, nv-1): return hn_mix(c, dark, .30)
        return c
    m = nv+1
    for sg in (-1, 1):
        V = [surf(i/nu, j/nv, sg) for i in range(nu+1) for j in range(m)]; Cc = [shade(i/nu, j/nv, i, j) for i in range(nu+1) for j in range(m)]
        F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(nu) for j in range(nv)]
        if sg > 0: F = [f[::-1] for f in F]
        hn_paint(mb, V, F, Cc)
    rim = [(0, j) for j in range(m)]+[(i, nv) for i in range(1, nu+1)]+[(nu, j) for j in range(nv-1, -1, -1)]+[(i, 0) for i in range(nu-1, 0, -1)]   # costa: chiude lo spessore
    V = [surf(i/nu, j/nv, sg) for i, j in rim for sg in (-1, 1)]; k = len(rim)
    hn_paint(mb, V, [(2*q, 2*q+1, (2*q+3) % (2*k), (2*q+2) % (2*k)) for q in range(k)], [hn_mix(base, dark, .7)]*len(V), smooth=False)
    if not fat or C.lod == 2: return
    def vein(sg, u0, u1, t0, t1, wid, col_, ph):
        p_ = L3(6, 4, 2); V = []
        for q in range(p_+1):
            a = q/p_; u = lerp(u0, u1, a)+.060*math.sin(a*7+ph); t = lerp(t0, t1, a)+.010*math.sin(a*11+ph)
            h_ = wid*math.sin(math.pi*(.06+.88*a))*(1+.5*math.sin(a*17+ph))
            for o in (-1, 1): V.append(surf(min(.93, max(.07, u+o*h_/w)), t, sg)+Vector((0, sg*.0065, 0)))
        F = [(2*q, 2*q+1, 2*q+3, 2*q+2) for q in range(p_)]
        if sg > 0: F = [f[::-1] for f in F]
        hn_paint(mb, V, F, [hx(col_)]*len(V))
    for sg in (-1, 1):
        for q, (u0, u1, t0, t1, wid) in enumerate(((.20, .52, .12, .44, .010), (.80, .46, .34, .64, .008), (.24, .70, .60, .88, .010), (.66, .82, .08, .28, .005))):
            vein(sg, u0, u1, t0, t1, wid, ('#D8906C', '#E8B490', '#C87658')[q % 3], sd*3+q*1.9+sg)
        for q, (u, t) in enumerate(((.34, .28), (.66, .50), (.40, .72))):                              # lucido
            vein(sg, u-.04, u+.07, t, t+.11, .006, '#EE7A48', sd+q*4)

def hn_crate(mb, R, s=.55, h=.46):
    """Cassa di legno: tavole, montanti, saetta e coperchio."""
    cp_box(mb, R, (0, 0, h*.5), (s-.07, s-.07, h-.06), '#5A3018', long=0)
    for rz in (0, 90, 180, 270):
        with put(mb, 0, 0, 0, rz):
            if C.lod < 2:
                for i in range(3): cp_box(mb, R, (0, -s/2+.028, h*(.17+.31*i)), (s-.05, .024, h*.29), '#8A4C28', long=0, bev=.006)
                for z in (.05, h-.05): cp_box(mb, R, (0, -s/2+.008, z), (s+.02, .034, .085), '#A4622F', long=0)
                d = math.atan2(h-.18, s-.14)
                cp_box(mb, R, (0, -s/2+.004, h/2), (math.hypot(s-.14, h-.18), .028, .065), '#9C5A2C', long=0, rot=Matrix.Rotation(-d, 4, 'Y'))
            cp_box(mb, R, (-s/2+.035, -s/2+.035, h/2), (.075, .075, h+.015), '#70391C', long=2)
    for i in range(L3(4, 4, 1)):
        k = L3(4, 4, 1); cp_box(mb, R, (0, -s/2+s*(i+.5)/k, h+.025), (s+.05, s/k-.008, .05), '#A86834', long=0)

def forest_drying_rack(R):
    """Due cavalletti a A legati, un palo con pesci e tranci ai ganci, braciere di pietre con la brace, cassa."""
    mb = MB(); X, zc, rp = 1.42, 1.92, .060
    top = zc+rp+.035
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = Vector((sx*(X+.06), sy*.66, -.06)); c = Vector((sx*X+sy*.035, 0, zc-.02)); d = (c-a).normalized(); b = c+d*.40
            hn_pole(mb, R, a, b, .068, .055, HN_POLE, .08, seg=L3(5, 2, 1))
            hn_wrap(mb, a+d*.24, d, .066, 3, .020, .040, twist=True)
            if C.lod == 0: hn_wrap(mb, a+d*.95, d, .064, 1, .014)
        hn_wrap(mb, (sx*X, 0, zc-.11), (0, 0, 1), .108, 4, .023, .040, twist=True)
        hn_knot(mb, R, (sx*X, -.02, zc+.02), .11, True)
        hn_wrap(mb, (sx*X, 0, top), (1, 0, 0), rp+.012, 3, .022, .040)
    hn_pole(mb, R, (-X-.36, 0, top), (X+.36, 0, top+.005), rp, rp*.95, '#9A5E32', .05, seg=L3(6, 3, 1))
    for i, (x, kind) in enumerate(((-.92, 'f'), (-.54, 'f'), (-.14, 's'), (.25, 'm'), (.66, 'm'), (1.05, 'm'))):
        z = hn_hook(mb, x, top, rp)
        if kind == 'f': hn_fish(mb, R, x, z+.02, (.78, .73)[i % 2], (1, -1)[i % 2])
        elif kind == 's': hn_meat(mb, R, x, z+.02, .74, .17, '#9C3A20', 3.1)
        else: hn_meat(mb, R, x, z+.02, (.62, .66, .70)[i-3], (.29, .25, .27)[i-3], ('#8A2C18', '#7E2414', '#762016')[i-3], 7.+i*2.3)
    # braciere
    fx, fy, rr = .16, -.04, .50
    hn_disc(mb, R, fx, fy, .90, .70, '#7E5030', .008, edge='#C49A6A', scatter=44); hn_disc(mb, R, fx, fy, .47, .45, '#2A211E', .030)
    k = L3(14, 12, 8)
    for i in range(k):
        a = 6.2832*(i+R.uniform(-.1, .1))/k; s_ = 6.2832*rr/k*1.12
        with tint(mb, R.choice(('#7A767A', '#8A8486', '#68666C'))), put(mb, fx+math.cos(a)*rr, fy+math.sin(a)*rr, -.015, math.degrees(a)+90):
            boulder(mb, R, (0, 0, 0), (s_, s_*R.uniform(.82, .95), R.uniform(.14, .19)), .09)
    hn_embers(mb, R, fx, fy, .36)
    for a, b, r_ in (((-.36, -.20, .10), (.20, .08, .40), .062), ((.08, -.36, .09), (-.02, .14, .26), .055), ((.40, -.06, .09), (-.08, .12, .24), .055)):
        hn_pole(mb, R, (fx+a[0], fy+a[1], a[2]), (fx+b[0], fy+b[1], b[2]), r_, r_*.92, '#6A3A1E', .10, seg=L3(3, 2, 1))
    with put(mb, -1.12, -.02, 0, 8): hn_crate(mb, R, .54, .44)
    hn_pebbles(mb, R, ((.95, -.55), (.78, -.66), (-.45, -.68), (1.08, -.1), (-.3, .68), (.6, .66), (-.66, -.35), (1.55, -.3), (-1.7, .2)), .065)
    hn_tufts(mb, R, [(sx*(X+.10)+dx, sy*.66+dy) for sx in (-1, 1) for sy in (-1, 1) for dx, dy in ((.08, -.02), (-.07, .06))], .8)
    b = [((sx*X-.12, -.68, 0), (sx*X+.12, -.36, 1.3)) for sx in (-1, 1)]+[((sx*X-.12, .36, 0), (sx*X+.12, .68, 1.3)) for sx in (-1, 1)]
    b += [((sx*X-.14, -.36, .9), (sx*X+.14, .36, 2.0)) for sx in (-1, 1)]
    b += [((fx-.62, fy-.62, 0), (fx+.62, fy+.62, .2)), ((-1.40, -.30, 0), (-.85, .26, .49))]
    return mb, b

# ---------- telai delle pelli
HN_HIDE_PTS = ((0, .98), (.13, .94), (.17, .76), (.34, .70), (.66, .88), (.86, .92), (.93, .74), (.72, .56), (.55, .36), (.50, .08), (.58, -.22), (.74, -.52), (.98, -.70), (.93, -.90), (.70, -.86), (.44, -.66), (.20, -.70), (.08, -.84), (.04, -1.02))

def hn_hide_outline(sd):
    half = [Vector((x, z, 0)) for x, z in HN_HIDE_PTS]
    loop = half+[Vector((-p.x, p.y, 0)) for p in half[::-1][:-1]]
    step = L3(3, 2, 1); out = []
    for i, a in enumerate(loop):
        b = loop[(i+1) % len(loop)]
        for k in range(step):
            p = a.lerp(b, k/step); j = 1+.05*n3((p.x*3+sd, p.y*3, 0), 1.6)
            out.append((p.x*j, p.y*j))
    if C.lod == 2: out = out[::2]
    return out

def hn_hide(mb, R, cz, sx, sz, W, z0, z1, col, rim, sd):
    """Pelle tesa: contorno di animale, orlo col pelo, lacci fino al telaio (semi larghezza W, traverse a z0 e z1)."""
    O = hn_hide_outline(sd); n = len(O); c = Vector((0, 0, cz))
    P_ = [Vector((x*sx, 0, cz+z*sz)) for x, z in O]
    rings = (.34, .62, .86, 1.)
    for side in (-1, 1):
        V = [c+Vector((0, side*.006+.045, 0))]; Q = [1.06]
        for k in rings:
            for p in P_:
                q = c.lerp(p, k); sag_ = .045*(1-k*k)
                V.append(q+Vector((0, side*.006+sag_+.006*n3((q.x*5, q.z*5, sd), 1.), 0)))
                Q.append((1.04-.06*k)*(1+.16*n3((q.x*3, q.z*3, sd), 1.4)))
        for j in range(len(rings)):
            if j == 0: F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]
            else: F = [(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for i in range(n)]
            # normale verso -side
            a_, b_, c_ = V[F[0][0]], V[F[0][1]], V[F[0][2]]
            if (b_-a_).cross(c_-a_).y*side < 0: F = [f[::-1] for f in F]
            used = sorted({i for f in F for i in f}); mp = {v: i for i, v in enumerate(used)}
            cp_flat(mb, [V[i] for i in used], [tuple(mp[i] for i in f) for f in F], rim if j == len(rings)-1 else col, [Q[i] for i in used], smooth=True)
    cord(mb, [p+Vector((0, 0, 0)) for p in P_+P_[:1]], L3(.013, .013, .018), rim)
    if C.lod == 2: P_ = P_[::2]
    for i in range(0, len(P_), L3(5, 3, 2)):
        p = P_[i]; dx, dz = p.x, p.z-cz
        kx = W/abs(dx) if abs(dx) > .02 else 99.; zz = z1-cz if dz > 0 else cz-z0; kz = zz/abs(dz) if abs(dz) > .02 else 99.
        k = min(kx, kz); q = Vector((dx*k, -.005, cz+dz*k))
        cord(mb, [p, q], .0095, '#E0CC9C')
        if C.lod == 0:
            ax = (0, 0, 1) if kx < kz else (1, 0, 0)
            hn_wrap(mb, (q.x, .012, q.z), ax, .052, 1, .010, 0, '#D4BC8A')

def hn_frame(mb, R, W, H, z0, z1, hide, rim, sd, sx, sz):
    """Telaio di pali nel piano XZ (y = 0): due montanti, due traverse legate, pelle tesa."""
    for s_ in (-1, 1):
        hn_pole(mb, R, (s_*(W+.04), .055, -.10), (s_*(W-.01), .055, H), .070, .056, HN_POLE, .10, seg=L3(5, 2, 1))
    for z, r_ in ((z0, .050), (z1, .058)):
        hn_pole(mb, R, (-W-.24, -.02, z+R.uniform(-.015, .015)), (W+.24, -.02, z+R.uniform(-.015, .015)), r_, r_*.93, '#946034', .07, seg=L3(4, 2, 1))
        for s_ in (-1, 1):
            hn_wrap(mb, (s_*W, .03, z), (0, 0, 1), .095, 3, .019, .034, twist=True); hn_knot(mb, R, (s_*W, -.04, z), .072)
    hn_hide(mb, R, (z0+z1)/2, sx, sz, W, z0, z1, hide, rim, sd)

def forest_hide_frame(R):
    """Telaio grande con la pelle chiara raschiata, puntelli dietro, secchio e raschiatoio."""
    mb = MB(); W, H, z0, z1 = .94, 2.12, .34, 1.94
    hn_frame(mb, R, W, H, z0, z1, '#E2CCA0', '#9A6C44', 4.2, .78, .66)
    for s_ in (-1, 1):
        hn_pole(mb, R, (s_*(W+.02), .80, -.08), (s_*W, .10, 1.55), .050, .042)
        hn_wrap(mb, (s_*W, .09, 1.52), (0, 0, 1), .085, 3, .018, .033)
    with put(mb, .62, -.34, 0):
        cp_turn(mb, '#7A4626', [(0, 0, .5), (.14, 0, .7), (.175, .30, 1.), (.15, .30, .7), (.14, .22, .4), (0, .22, .35)], n=L3(12, 8, 5))
        if C.lod < 2:
            for z, r_ in ((.06, .152), (.25, .175)): cp_loop(mb, (0, 0, z), r_, r_, .012, HN_IRON, k=L3(14, 8, 6))
            cp_loop(mb, (0, 0, .30), .165, .08, .010, HN_ROPE, a0=0, a1=3.1416, plane='xz')
    if C.lod < 2:
        a, b = Vector((-.52, -.30, .03)), Vector((-.86, -.06, .62))
        hn_pole(mb, R, a, b, .028, .026, HN_PALE, .05, seg=1)
        with tint(mb, HN_STEEL): plank(mb, R, a+Vector((.02, -.015, .03)), (.20, .022, .075), Matrix.Rotation(.55, 4, 'Y'))
    hn_pebbles(mb, R, ((-1.1, -.2), (1.12, .1), (-.2, -.35), (.95, -.3)), .08)
    hn_tufts(mb, R, [(s_*(W+.1), y) for s_ in (-1, 1) for y in (-.05, .14, .78)], .8)
    return mb, [((-W-.1, -.09, 0), (W+.1, .12, 2.1)), ((-W-.08, .12, 0), (-W+.12, .82, 1.2)), ((W-.12, .12, 0), (W+.08, .82, 1.2)), ((.44, -.52, 0), (.80, -.16, .31))]

def forest_hide_frame_b(R):
    """Telaio piccolo inclinato all'indietro, pelle scura col pelo, appoggiato a due puntelli."""
    mb = MB(); W, H, z0, z1 = .66, 1.56, .24, 1.40; tilt = 17.
    with put(mb, 0, -.22, 0, 0, -tilt):
        hn_frame(mb, R, W, H, z0, z1, '#A88A70', '#5C3E2C', 11.3, .55, .47)
    t = math.radians(tilt); yy, zz = -.22+1.30*math.sin(t)+.07, 1.30*math.cos(t)
    for s_ in (-1, 1):
        hn_pole(mb, R, (s_*(W+.05), .80, -.08), (s_*(W-.01), yy, zz+.12), .048, .040)
        hn_wrap(mb, (s_*W, yy+.02, zz), (0, 0, 1), .082, 3, .018, .033)
    if C.lod < 2:
        with put(mb, -.62, -.50, 0, 20): hide_roll(mb, R, (0, 0, 0), .46, .11, '#8C6848')
    hn_pebbles(mb, R, ((.82, -.3), (-.1, -.45), (.4, -.5)), .08)
    hn_tufts(mb, R, [(s_*(W+.08), y) for s_ in (-1, 1) for y in (-.22, .80)], .75)
    return mb, [((-W-.1, -.28, 0), (W+.1, -.02, .75)), ((-W-.1, -.06, .5), (W+.1, .26, 1.55)), ((-W-.1, .26, 0), (-W+.1, .84, .8)), ((W-.1, .26, 0), (W+.1, .84, .8))]

# ---------- armi da caccia
def hn_bow(mb, R, a, b, bow=.17, out=(0, -1, 0)):
    """Arco da a a b: flettenti curvi, impugnatura fasciata, corda."""
    a, b, o = Vector(a), Vector(b), Vector(out).normalized(); d = b-a
    pts = [a+d*t+o*bow*math.sin(math.pi*t)-o*.05*(abs(2*t-1)**6) for t in (0, .08, .2, .35, .5, .65, .8, .92, 1)]
    cp_curve(mb, R, pts[:5], .014, '#8A4A22', r1=.028); cp_curve(mb, R, pts[4:], .028, '#8A4A22', r1=.014)
    if C.lod < 2:
        cord(mb, [a, b], .006, '#E8DCC0')
        hn_wrap(mb, a+d*.5+o*bow, d, .026, 4, .010, .020, '#4A2A1A')

def hn_arrow(mb, R, a, b, col):
    """Freccia da a (punta) a b (cocca)."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized()
    s_ = d.cross(Vector((0, 1, 0))).normalized(); t = d.cross(s_)
    cord(mb, [a, b], .009, '#C89A60')
    if C.lod == 2: return
    for q in (s_, t):
        cp_flat(mb, [a-d*.07, a+q*.022, a-q*.022], [(0, 1, 2)], HN_STEEL, [1.2, .8, .8], both=True)
    for k in range(3):
        an = 2.094*k; q = s_*math.cos(an)+t*math.sin(an)
        cp_flat(mb, [b-d*.17, b-d*.13+q*.045, b-d*.025+q*.040, b-d*.01], [(0, 1, 2, 3)], col, [.9, 1.1, 1.1, .9], both=True)

def hn_arrow_basket(mb, R, r=.16, h=.42, k=11):
    """Cesto di vimini con le frecce in piedi, cocche in alto."""
    cp_turn(mb, '#B48448', [(0, 0, .4), (r*.72, 0, .6), (r*.98, h*.45, .9), (r*.90, h*.85, .8), (r*1.06, h, 1.15), (r*.88, h, .7), (r*.80, h*.7, .3), (0, h*.66, .2)], rect_=WICK, rep=3, n=L3(14, 9, 6))
    if C.lod < 2:
        for i in range(L3(6, 3, 0)):
            z = h*(.12+.14*i); rr = r*(.80+.19*math.sin(math.pi*min(1, z/h*1.1)))
            cp_loop(mb, (0, 0, z), rr, rr, .011, ('#8A5A2A', '#C89A58')[i % 2], k=L3(16, 10, 6))
        cp_loop(mb, (0, 0, h), r*1.02, r*1.02, .022, '#9A6A34', k=L3(18, 10, 6))
    for i in range(L3(k, 6, 3)):
        an = 2.4*i; d = r*.6*math.sqrt((i+.5)/k); p = Vector((math.cos(an)*d, math.sin(an)*d, h*.6))
        tip = p+Vector((math.cos(an)*d*.9+R.uniform(-.03, .03), math.sin(an)*d*.9+R.uniform(-.03, .03), h*.62+R.uniform(-.04, .12)))
        hn_arrow(mb, R, p, tip, R.choice(('#E4D8BC', '#A82E1C', '#D9A63C', '#E4D8BC')))

# ---------- vedetta
def forest_hunter_lookout(R):
    """Vedetta su quattro pali: piano a 4 m col parapetto, tetto di scandole, scala a pioli larga a 44 gradi."""
    mb = MB(); yc = 1.9; F = 4.0; E = 6.18; S = 1.45; lw = .58; y0 = -S-4.12
    def lean(z): return lerp(1.46, 1.20, z/E)
    def P(sx, sy, z): return Vector((sx*lean(z), yc+sy*lean(z), z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            hn_pole(mb, R, P(sx, sy, -.25), P(sx, sy, E+.08), .150, .105, '#80482A', .08, seg=L3(9, 4, 2))
            for z in (.42, 3.62, F+1.02): hn_wrap(mb, P(sx, sy, z), (0, 0, 1), lerp(.148, .108, z/E), 3, .024, .046, lite=True)
    # controventi: fianchi e retro a croce, davanti solo le saette sotto il piano (la scala passa in mezzo)
    sides = (((-1, -1), (-1, 1)), ((1, -1), (1, 1)), ((-1, 1), (1, 1)))
    for (a, b) in sides:
        n_ = Vector((a[0]+b[0], a[1]+b[1], 0)).normalized()*.10
        for i, (za, zb) in enumerate(((.45, 3.55), (3.55, .45))):
            hn_pole(mb, R, P(*a, za)+n_*(1 if i else .2), P(*b, zb)+n_*(1 if i else .2), .060, .054, seg=L3(5, 2, 1))
        if C.lod < 2: hn_knot(mb, R, (P(*a, 2.0)+P(*b, 2.0))/2+n_*.9, .08, lite=True)
        hn_pole(mb, R, P(*a, 2.02)+n_, P(*b, 2.02)+n_, .052, .050, seg=L3(3, 2, 1))
    for sx in (-1, 1):
        hn_pole(mb, R, P(sx, -1, 2.95), Vector((sx*.66, yc-lean(3.7), 3.74)), .058, .052, seg=1)
    # travi e tavolato
    z = F-.19
    for s_ in (-1, 1):
        hn_pole(mb, R, (-S-.14, yc+s_*lean(z), z-.02), (S+.14, yc+s_*lean(z), z-.02), .10, .095, '#7A4426', .05)
        hn_pole(mb, R, (s_*lean(z), yc-S-.12, z), (s_*lean(z), yc+S+.12, z), .09, .085, '#7A4426', .05)
    hn_pole(mb, R, (0, yc-S, z+.04), (0, yc+S, z+.04), .07, .066, seg=L3(3, 2, 1))
    k = L3(12, 9, 3)
    for i in range(k):
        cp_box(mb, R, (-S+2*S*(i+.5)/k, yc+R.uniform(-.02, .02), F-.045), (2*S/k-.012, 2*S+R.uniform(-.03, .06), .09), R.choice(('#A4622F', '#965628', '#AE6C36')), long=1)
    # parapetto: tavole in piedi e corrimano
    def panel(a, b):
        a, b = Vector(a), Vector(b); d = b-a; L = d.length; rz = math.degrees(math.atan2(d.y, d.x)); m = max(1, round(L/L3(.24, .30, 1.2)))
        for i in range(m):
            p = a+d*(i+.5)/m; h = R.uniform(.56, .66)
            cp_box(mb, R, (p.x, p.y, F+h/2-.04), (L/m-.022, .045, h), R.choice(('#96562C', '#86481F', '#A05E30')), rz=rz, long=2)
        for z_, r_ in ((F+.17, .032), (F+.98, .058)): hn_pole(mb, R, a+Vector((0, 0, z_)), b+Vector((0, 0, z_)), r_, r_*.95, '#8E5830', .06, seg=L3(4, 2, 1))
    q = S-.08
    panel((-q, yc+q, 0), (q, yc+q, 0)); panel((-q, yc-q, 0), (-q, yc+q, 0)); panel((q, yc-q, 0), (q, yc+q, 0))
    for sx in (-1, 1):
        panel((sx*.68, yc-q, 0), (sx*q, yc-q, 0))
        hn_pole(mb, R, (sx*.66, yc-q, F-.15), (sx*.66, yc-q, F+1.12), .075, .068, seg=1)
        hn_wrap(mb, (sx*.66, yc-q, F+.96), (0, 0, 1), .072, 4, .018, .033, lite=True)
    # travi di gronda, saette e tetto
    for s_ in (-1, 1):
        hn_pole(mb, R, (-1.55, yc+s_*lean(E), E), (1.55, yc+s_*lean(E), E), .085, .080, '#86502C', .05)
        hn_pole(mb, R, (s_*lean(E), yc-1.45, E+.09), (s_*lean(E), yc+1.45, E+.09), .075, .072, seg=L3(4, 2, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            hn_pole(mb, R, P(sx, sy, E-.55), Vector((sx*(lean(E)-.48), yc+sy*lean(E), E)), .048, .044, seg=1)
            hn_pole(mb, R, P(sx, sy, E-.55), Vector((sx*lean(E), yc+sy*(lean(E)-.48), E+.08)), .048, .044, seg=1)
    with put(mb, 0, yc, 0):
        cp_roof(mb, R, 1.64, -1.72, 1.72, E+.02, E+.02, E+1.24, 0., ex=L3(.42, .44, .5), w=L3(.40, .44, .55))
        for sx in (-1, 1):                                                                        # timpani: monaco, saette e forcella al colmo
            x = sx*1.40
            cp_box(mb, R, (x, 0, E+.62), (.11, .11, 1.0), HN_WOOD, long=2)
            for sy in (-1, 1):
                cp_stick(mb, R, (x, sy*.95, E+.12), (x, 0, E+.80), .048, col=HN_WOOD, seg=1)
                cp_stick(mb, R, (sx*1.72, -sy*.20, E+1.14), (sx*1.72, sy*.26, E+1.62), .052, col='#8E4E28', seg=1)
    # scala
    a = Vector((0, yc+y0, 0)); b = Vector((0, yc-S, F)); d = b-a; u = d.normalized()
    for sx in (-1, 1):
        o = Vector((sx*lw, 0, -.07))
        hn_pole(mb, R, a+o-u*.12, b+o+u*.10, .092, .086, '#86502C', .06, seg=L3(9, 4, 2))
        for t in (.06, .5, .95): hn_wrap(mb, a+o+d*t, u, .092, 3, .020, .038, lite=True)
        hn_pole(mb, R, (sx*lw, a.y+d.y*.55, -.15), (sx*lw, a.y+d.y*.55, d.z*.55-.08), .070, .064, seg=L3(3, 2, 1))
    m = L3(17, 17, 8)
    for i in range(m):
        p = a+d*(i+.75)/(m+.25)
        cp_box(mb, R, (0, p.y, p.z-.035), (2*lw+.20, .20 if C.lod < 2 else .30, .07), R.choice(('#B0703A', '#9E5E2E', '#BA7A40')), long=0, bev=.016)
        if C.lod == 0:
            for sx in (-1, 1): cp_flat(mb, [Vector((sx*lw+dx, p.y+dy, p.z+.002)) for dx, dy in ((-.014, -.10), (.014, -.10), (.014, .10), (-.014, .10))], [(0, 1, 2, 3)], HN_ROPE, [.8, 1.1, 1.1, .8])   # legatura sul gradino
    for sx in (-1, 1):                                                                            # corrimano: tre paletti e corda lenta
        tops = []
        for t in (.04, .36, .69):
            p = a+d*t+Vector((sx*(lw+.04), 0, 0))
            hn_pole(mb, R, p-Vector((0, 0, .12)), p+Vector((0, 0, .95)), .052, .044, seg=1)
            hn_wrap(mb, p+Vector((0, 0, .86)), (0, 0, 1), .048, 3, .015, .028, lite=True)
            tops.append(p+Vector((0, 0, .88)))
        tops.append(Vector((sx*.66, yc-q, F+.96)))
        for p0, p1 in zip(tops, tops[1:]):
            cord(mb, [p0.lerp(p1, t/6)-Vector((0, 0, .10*math.sin(math.pi*t/6))) for t in range(7)], .0165, HN_ROPE)
    # sul piano: cesto di frecce, arco, pelle arrotolata, sgabello; lanterna davanti
    with put(mb, 1.02, yc+.98, F): hn_arrow_basket(mb, R, .15, .40, 9)
    hn_bow(mb, R, (-1.20, yc+1.02, F+.03), (-1.30, yc+1.10, F+1.55), .16, (1, -.4, 0))
    with put(mb, -.45, yc+1.02, F): hide_roll(mb, R, (0, 0, 0), .66, .12, '#9A7450')
    with put(mb, .62, yc+.20, F): cp_block(mb, R, 0, 0, .17, .42)
    cp_stick(mb, R, (-1.22, yc-1.20, 5.86), (-1.22, yc-1.72, 5.90), .035, col=HN_DARK, seg=1)
    cord(mb, [Vector((-1.22, yc-1.66, 5.89)), Vector((-1.22, yc-1.66, 5.66))], .012, HN_ROPE)
    lantern(mb, R, -1.22, yc-1.66, 5.66)
    hn_tufts(mb, R, [(sx*1.55+dx, yc+sy*1.50) for sx in (-1, 1) for sy in (-1, 1) for dx in (-.12, .14)]+[(sx*.78, yc+y0+.05) for sx in (-1, 1)], .9)
    hn_pebbles(mb, R, ((-.9, yc+y0-.1), (.85, yc+y0+.2), (1.7, yc-1.3), (-1.75, yc+.6), (1.6, yc+1.6)), .10)
    # collisioni: rampa piena (44 gradi), fianchi della rampa, piano, parapetto, pali
    b_ = [((-lw-.02, yc+y0, 0), (lw+.02, yc-S, 0), .02, F)]
    b_ += [((sx*(lw+.04)-.05, yc+y0, 0), (sx*(lw+.04)+.05, yc-S, 0), .90, F+.98) for sx in (-1, 1)]
    b_ += [((-S, yc-S, F-.16), (S, yc+S, F))]
    b_ += [((-S, yc+q-.06, F), (S, yc+q+.08, F+1.04)), ((-q-.08, yc-S, F), (-q+.06, yc+q, F+1.04)), ((q-.06, yc-S, F), (q+.08, yc+q, F+1.04))]
    b_ += [((-q, yc-q-.07, F), (-.64, yc-q+.07, F+1.04)), ((.64, yc-q-.07, F), (q, yc-q+.07, F+1.04))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*1.37, yc+sy*1.37
            b_ += [((x-.16, y-.16, 0), (x+.16, y+.16, F-.16)), ((sx*1.26-.12, yc+sy*1.26-.12, F), (sx*1.26+.12, yc+sy*1.26+.12, E))]
    return mb, b_

# ---------- banco della selvaggina
def hn_knife(mb, R, p, L, rz, cleaver=False):
    with put(mb, p[0], p[1], p[2], rz):
        cp_box(mb, R, (-L*.30, 0, .022), (L*.42, .045, .036), '#6A3418', long=0)
        w = .105 if cleaver else .050; l = L*(.55 if cleaver else .70)
        V = [(-L*.08, -w*.35, .016), (l, -w*.35 if cleaver else 0, .016), (l*(1 if cleaver else .72), w*.65, .016), (-L*.08, w*.65 if cleaver else w*.45, .016)]
        cp_flat(mb, [Vector(v) for v in V], [(0, 1, 2, 3)], HN_STEEL, [.95, 1.25, 1.1, .85], both=True)
        cp_flat(mb, [Vector((v[0], v[1], .004)) for v in V], [(3, 2, 1, 0)], '#5E646E', 1.)
        if C.lod == 0:
            for x in (-L*.42, -L*.22): cp_bead(mb, (x, 0, .043), .009, '#D8B060')

def forest_game_table(R):
    """Banco da macellazione e concia: piano spesso, coltelli, tagliere, corde, pelle stesa, rastrello dietro; cesto di frecce e arco appoggiato."""
    mb = MB(); X, Y, H = .95, .42, .90
    for sx in (-1, 1):
        cp_box(mb, R, (sx*(X-.11), -Y+.09, (H-.08)/2), (.13, .13, H-.08), '#7A4426', long=2, bev=.022)
        hn_pole(mb, R, (sx*(X-.07), Y-.06, -.05), (sx*(X-.07), Y-.06, 1.88), .072, .062, '#80482A', .06, seg=L3(5, 2, 1))
        for z in (.30, H-.14): cp_box(mb, R, (sx*(X-.10), 0, z), (.09, 2*Y-.10, .11), '#70401F', long=1)
        if C.lod < 2:
            cp_cross_lash(mb, (sx*(X-.11), -Y+.02, H-.15), .075)
            hn_wrap(mb, (sx*(X-.07), Y-.06, 1.70), (0, 0, 1), .068, 4, .018, .034)
    for y in (-Y+.09, Y-.08): cp_box(mb, R, (0, y, H-.15), (2*X-.16, .07, .12), '#70401F', long=0)
    for i in range(L3(4, 4, 1)):
        k = L3(4, 4, 1); cp_box(mb, R, (0, -Y+2*Y*(i+.5)/k, H-.045), (2*X+.04+R.uniform(-.03, .03), 2*Y/k-.008, .09), R.choice(('#B0703A', '#A06030', '#B87A42')), long=0, bev=.018)
    for i in range(L3(6, 5, 1)):
        k = L3(6, 5, 1); cp_box(mb, R, (-X+.15+(2*X-.30)*(i+.5)/k, 0, .34), ((2*X-.30)/k-.02, 2*Y-.14, .05), '#8A5028', long=1)
    hn_pole(mb, R, (-X-.20, Y-.06, 1.76), (X+.20, Y-.06, 1.76), .055, .052, '#945C32', .05)
    for sx in (-1, 1): hn_knot(mb, R, (sx*(X-.07), Y-.13, 1.76), .065)
    # appesi al palo: matassa di corda, mazzo di lacci, pelliccia piccola, erbe
    for i in range(L3(4, 3, 1)): cp_loop(mb, (-.55+i*.014, Y-.13-i*.012, 1.53), .13-i*.006, .19-i*.008, .020, '#C09050', k=L3(18, 11, 7), plane='xz')
    cord(mb, [Vector((-.55, Y-.13, 1.72)), Vector((-.55, Y-.06, 1.82))], .014, HN_ROPE)
    hn_meat(mb, R, .02, 1.66, .46, .24, '#A87A4C', 21., fat=False)
    cord(mb, [Vector((.02, Y-.06, 1.76)), Vector((.02, .02, 1.64))], .012, HN_ROPE)
    with put(mb, .48, Y-.09, 0):
        cord(mb, [Vector((0, 0, 1.76)), Vector((0, 0, 1.56))], .012, HN_ROPE)
        for i in range(L3(7, 4, 2)): cp_sprig(mb, R, (0, 0, 1.58), (R.uniform(-.09, .09), R.uniform(-.06, .03), 1.24+R.uniform(-.05, .08)), .06, '#5E6E30')
    # sul piano
    z = H
    cp_box(mb, R, (-.30, -.08, z+.028), (.60, .40, .056), '#D09A5C', rz=5, long=0, bev=.02)
    cp_puff(mb, R, (-.34, -.05, z+.11), (.30, .20, .11), '#8E2A1C', p=2.4, rough=.14, rz=20)
    cp_puff(mb, R, (-.17, -.13, z+.08), (.14, .11, .07), '#A43A24', p=2.4, rough=.16, rz=-30)
    if C.lod < 2: hn_pole(mb, R, (-.48, -.08, z+.11), (-.58, -.14, z+.11), .024, .030, '#E8D8B8', .03, seg=1)
    hn_knife(mb, R, (.10, -.22, z), .34, 72); hn_knife(mb, R, (.24, -.18, z), .28, 96); hn_knife(mb, R, (-.62, -.20, z+.056), .36, 35, True)
    for i in range(L3(3, 2, 1)): cp_loop(mb, (.55+i*.012, .12, z+.024+i*.038), .17-i*.016, .15-i*.016, .022, '#C09050', k=L3(20, 12, 8))
    if C.lod < 2: cord(mb, [Vector((.70, .09, z+.024)), Vector((.80, -.12, z+.018)), Vector((.90, -.30, z+.018)), Vector((.97, -.45, z-.04)), Vector((.99, -.46, z-.36))], .018, '#C09050')
    cp_pot(mb, R, .68, .28, z, .085, .17, '#8E4426', lid='#6A3418')
    with put(mb, -.66, .22, z): hide_roll(mb, R, (0, 0, 0), .40, .085, '#94704C', 8)
    # pelle stesa sul capo sinistro del banco
    def drape(u, v):
        s_ = v*.82; y = lerp(-.24, .28, u)
        if s_ < .34: x, zz = -X+.34-s_, H+.012
        else: x, zz = -X-.02-.04*math.sin((s_-.34)*3), H+.012-(s_-.34)
        return Vector((x, y*(1-.25*max(0, v-.6)/.4)+.012*math.sin(v*9), zz+.008*math.sin(u*11)*(v > .45)))
    cp_cloth(mb, drape, L3(8, 5, 2), L3(12, 7, 3), '#B08654', out=1 if cp_surface_n(drape, .5, .1).z > 0 else -1, under=.62, thick_=.010, q=lambda u, v: .96+.18*n3((u*4, v*6, 2), 1.4))
    # sotto il piano
    with put(mb, -.45, .02, .365): hide_roll(mb, R, (0, 0, 0), .52, .11, '#7A5838', -6)
    cp_sack(mb, R, .28, .06, .365, .17, .36, '#B99A66')
    # cesto delle frecce, arco, faretra
    with put(mb, X+.24, -.34, 0): hn_arrow_basket(mb, R, .175, .46, 11)
    hn_bow(mb, R, (-.30, -Y-.30, .035), (-.86, -Y-.02, 1.46), .18, (.25, -1, .2))
    with put(mb, .48, -Y-.08, 0, 0, -14):
        cp_turn(mb, '#6E3418', [(0, 0, .5), (.072, 0, .7), (.095, .55, 1.), (.104, .56, .7), (.085, .55, .4), (0, .50, .3)], n=L3(10, 7, 5))
        if C.lod < 2:
            for zz, r_ in ((.10, .078), (.46, .094)): cp_loop(mb, (0, 0, zz), r_, r_, .012, '#D9A63C', k=L3(12, 8, 5))
        for i in range(L3(6, 4, 2)): hn_arrow(mb, R, (0, 0, .32), (R.uniform(-.09, .09), R.uniform(-.06, .06), .80+R.uniform(-.03, .06)), R.choice(('#E4D8BC', '#A82E1C')))
    hn_pebbles(mb, R, ((-1.15, -.3), (.8, -.66), (-.7, -.72), (.1, .55)), .08)
    hn_tufts(mb, R, [(sx*(X-.06), y) for sx in (-1, 1) for y in (-Y+.02, Y)]+[(X+.36, -.2)], .75)
    return mb, [((-X-.1, -Y, 0), (X+.03, Y, H)), ((-X-.01, Y-.14, H), (-X+.15, Y+.02, 1.85)), ((X-.15, Y-.14, H), (X+.01, Y+.02, 1.85)), ((X+.06, -.53, 0), (X+.43, -.16, .47))]

def hn_marked(n_, f):
    def go(R):
        global HN_CLIP
        HN_CLIP = HN_BOX[n_]; mb, boxes = f(R); mb.hn = True; return mb, boxes      # HN_CLIP vale anche per l'erba aggiunta subito dopo da build.py
    return go

HUNT = {n_: ch_seeded(hn_marked(n_, f_), 7900+k_*17) for k_, (n_, f_) in enumerate((("forest_drying_rack", forest_drying_rack), ("forest_hide_frame", forest_hide_frame), ("forest_hide_frame_b", forest_hide_frame_b),
    ("forest_hunter_lookout", forest_hunter_lookout), ("forest_game_table", forest_game_table)))}
