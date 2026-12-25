# Mulino a vento di pietra delle Pianure: piano terra (palmento, bilancia, letto) e piano alto (ruota sull'asse delle pale, casse, paranco).
# Misure gia' finali: le due stanze non passano da grow(). Tutto e' alla stessa pianta sui due piani: albero in (0, 0), scala, botola del paranco, condotto del grano.
# Forza: pale -> asse orizzontale -> ruota grande (40 denti) -> rocchetto (12) -> albero verticale -> corona (16) -> due rocchetti (8) -> due ruote (24) -> 27 pioli della macina.
B41_R, B41_H, B41_W = 3.9, 3.4, '#7A5434'                                                           # raggio interno, quota del tavolato, legno dell'ossatura
B41_A0, B41_N, B41_DA = -20., 17, 74/17                                                             # scala: angolo del piede, gradini, gradi per gradino
B41_HATCH = (1.20, 2.04, -2.27, -1.43)                                                              # botola del paranco: x0, x1, y0, y1
B41_POSTS = (15, 60, 105, 150, 195, 240, 285, 330)
B41_FLOUR, B41_GRAIN, B41_SACKC, B41_STONE = '#F6EEDC', '#E2AE48', '#C9AC7C', ('#CDBFA2', '#BFB094', '#D8CCB0', '#B4A690', '#C6B69A')
THEMES['mill'] = ('rag flour flour'.split(), 'flour straw straw'.split()); THEME_OF.update(windmill_base='mill', windmill_top='mill')
def b41_xy(r, a): a = math.radians(a); return r*math.cos(a), r*math.sin(a)
# ---------- primitive
def b41_hull(mb, V, F, col, reg=None, sh=None, scale=.9):
    """Solido convesso a facce piane: le facce si voltano da sole verso l'esterno."""
    V = [Vector(v) for v in V]; c = sum(V, Vector())/len(V); reg = reg or W_PAINT[1]
    with tint(mb, col):
        for f in F:
            p = [V[i] for i in f]; n = (p[1]-p[0]).cross(p[2]-p[0]); g = f if n.dot(sum(p, Vector())/len(p)-c) > 0 else f[::-1]; p = [V[i] for i in g]
            e = max(((p[(i+1) % len(p)]-p[i]) for i in range(len(p))), key=lambda q: q.length).normalized(); w = n.normalized().cross(e); o = (c.x*.7+c.y*.4+c.z*.3) % .5
            mb.add(p, [tuple(range(len(p)))], [uv(reg, tri_wave(o+.3+(q-p[0]).dot(e)*scale/2), tri_wave(o+.2+(q-p[0]).dot(w)*scale)) for q in p], [(sh[i] if sh else 1.) for i in g], smooth=False)
B41_BOX = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
def b41_prism(mb, lo, hi, col, reg=None, sh=None): b41_hull(mb, list(lo)+list(hi), B41_BOX, col, reg, sh)
def b41_sec(mb, r0, r1, a0, a1, z0, z1, col, n=2, reg=None, shade=(.72, 1.)):
    """Settore di corona circolare pieno, da a0 ad a1 gradi: gradini, gavelli, travi curve."""
    V = []; C_ = []; U = []; F = []; reg = reg or W_PAINT[1]; L = math.radians(a1-a0)*(r0+r1)/2; o = (a0*.137+z0) % .4
    for i in range(n+1):
        a = math.radians(lerp(a0, a1, i/n)); c, s = math.cos(a), math.sin(a)
        for q, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)): V.append((q*c, q*s, z))
    def face(ix, us, sh):
        k = len(V_); V_.extend(V[i] for i in ix); U_.extend(uv(reg, tri_wave(o+u), tri_wave(o*2+v)) for u, v in us); C_.extend(sh); F.append((k, k+1, k+2, k+3))
    V_, U_ = [], []; lo, hi = shade; H, D = z1-z0, r1-r0
    for i in range(n):
        p, q = 4*i, 4*i+4; a, b = L*i/n*.48, L*(i+1)/n*.48
        face((p+3, p+2, q+2, q+3), ((a, 0), (a, D), (b, D), (b, 0)), (hi,)*4); face((p, q, q+1, p+1), ((a, 0), (b, 0), (b, D), (a, D)), (lo,)*4)
        face((p+1, q+1, q+2, p+2), ((a, 0), (b, 0), (b, H), (a, H)), (lo, lo, hi, hi)); face((p, p+3, q+3, q), ((a, 0), (a, H), (b, H), (b, 0)), (lo, hi, hi, lo))
    k = 4*n; e = ((0, 0), (D, 0), (D, H), (0, H)); face((0, 1, 2, 3), e, (lo, lo, hi, hi)); face((k+3, k+2, k+1, k), (e[3], e[2], e[1], e[0]), (hi, hi, lo, lo))
    with tint(mb, col): mb.add(V_, F, U_, C_, smooth=False)
def b41_octo(mb, a0, a1, z0, z1, cols, k=8, off=22.5, reg=None):
    """Anello ottagonale a lati tagliati in quartabuono; a0 e a1 sono gli apotemi."""
    c = math.cos(math.pi/k)
    for i in range(k):
        q = [b41_xy(r/c, off+360*(i+s-.5)/k+e) for r, s, e in ((a0, 0, .3), (a1, 0, .2), (a1, 1, -.2), (a0, 1, -.3))]; b41_prism(mb, [(*p, z0) for p in q], [(*p, z1) for p in q], cols[i % len(cols)], reg)
def b41_nail(mb, p, s=.022, col='#54525A'): soft(mb, (p[0], p[1], p[2]-s/2), (s, s, s), col, 2, 0, 6, 4)
# ---------- ruote dentate: piano XY locale, asse Z
def b41_wheel(mb, R, r0, r1, z0, z1, col, k=12, spokes=8, hub=.16, sw=.10, long=.05):
    """Corona di due strati di gavelli sfalsati, razze incastrate, mozzo cerchiato di ferro."""
    zm = (z0+z1)/2; T = [tuple_hex(col, q) for q in (.90, 1., 1.10, .96)]
    for i in range(k): a = 360*i/k; b41_sec(mb, r0, r1, a+.25, a+360/k-.25, zm, z1, T[i % 3], 3, W_PAINT[i % len(W_PAINT)]); b41_sec(mb, r0+.012, r1-.010, a+180/k+.25, a+540/k-.25, z0, zm, T[(i+1) % 4], 3, W_PAINT[(i+1) % len(W_PAINT)])
    h = (z1-z0)*.62
    for i in range(spokes):
        with put(mb, 0, 0, 0, 360*i/spokes+360/spokes/2): box(mb, R, ((hub*.8+r0+.05)/2, 0, zm), (r0+.05-hub*.8, sw, h), T[i % 4], 0, bev=.010); [b41_nail(mb, (r0-.04, s*sw*.25, zm+h/2+.002)) for s in (-1, 1)]
    turn(mb, [(hub*.7, z0-long, .6), (hub, z0-long+.01, .9), (hub, z1+long-.01, 1), (hub*.7, z1+long, .9)], tuple_hex(col, .80), reg=W_PAINT[2 % len(W_PAINT)], n=18); [turn(mb, [(hub, z-.014, .7), (hub+.011, z-.010, 1), (hub+.011, z+.010, 1), (hub, z+.014, .7)], IRONC, reg=PLASTER, n=22) for z in (z0-long*.45, z1+long*.45)]
def b41_teeth(mb, R, n, off, r, t, a, b, w, col='#C08A4E', face=False, tip=.62):
    """n denti di melo, il primo a off gradi. Radiali: da r-a a r+b, larghi w, spessi t (z0, z1). Di faccia: larghi t attorno a r, da z = a a z = b."""
    for i in range(n):
        c = tuple_hex(col, R.uniform(.88, 1.08))
        with put(mb, 0, 0, 0, off+360*i/n):
            if face: h = t/2; b41_prism(mb, [(r-h, -w/2, a), (r+h, -w/2, a), (r+h, w/2, a), (r-h, w/2, a)], [(r-h*.86, -w/2*tip, b), (r+h*.86, -w/2*tip, b), (r+h*.86, w/2*tip, b), (r-h*.86, w/2*tip, b)], c, sh=(.7,)*4+(1.05,)*4)
            else: b41_prism(mb, [(r-a, -w/2, t[0]), (r-a, w/2, t[0]), (r-a, w/2, t[1]), (r-a, -w/2, t[1])], [(r+b, -w/2*tip, t[0]+.004), (r+b, w/2*tip, t[0]+.004), (r+b, w/2*tip, t[1]-.004), (r+b, -w/2*tip, t[1]-.004)], c, sh=(.7,)*4+(1.05,)*4)
def b41_lantern(mb, n, off, r, z0, z1, rs, over, col='#7E5230'):
    """Rocchetto a lanterna: due dischi cerchiati e n fuselli tra z0 e z1."""
    t = .045
    for z in (z0-t, z1): turn(mb, [(0, z, .7), (r+over-.008, z, .8), (r+over, z+.008, 1), (r+over, z+t-.008, 1), (r+over-.008, z+t, 1), (0, z+t, .95)], col, reg=W_PAINT[2 % len(W_PAINT)], n=26); turn(mb, [(r+over, z+.012, .8), (r+over+.007, z+.014, 1), (r+over+.007, z+t-.014, 1), (r+over, z+t-.012, .8)], IRONC, reg=PLASTER, n=26)
    for i in range(n): x, y = b41_xy(r, off+360*i/n); rod(mb, (x, y, z0-.004), (x, y, z1+.004), rs, '#C08A4E', n=10, reg=W_PAINT[1])
def b41_shaft(mb, p, q, r, col, bands=(), n=16):
    """Albero di quercia con cerchi di ferro alle frazioni bands."""
    p, q = Vector(p), Vector(q); d = (q-p); o = mb.M.copy(); mb.M = o @ Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = d.length; k = max(2, round(L/.5))
    turn(mb, [(0, 0, .6), (r*.94, 0, .7), (r, .012, .9)]+[(r*(1+.012*(-1)**i), L*i/k, .92+.08*(i % 2)) for i in range(1, k)]+[(r, L-.012, .95), (r*.94, L, .8), (0, L, .7)], col, reg=W_PAINT[3 % len(W_PAINT)], n=n, wob=.02)
    for b in bands: turn(mb, [(r, L*b-.030, .6), (r*1.03+.008, L*b-.026, 1), (r*1.03+.008, L*b+.026, 1), (r, L*b+.030, .6)], '#54525A', reg=PLASTER, n=22); [soft(mb, (*b41_xy(r*1.03+.009, 90*i+30), L*b-.011), (.022, .022, .022), '#77757C', 2, 0, 6, 4) for i in range(4)]
    mb.M = o
def b41_ropes(mb, p, r, k, col=ROPE, t=.016): [ring_rod(mb, (p[0], p[1], p[2]+t*1.8*i), r+t*.8, t, tuple_hex(col, 1-.05*(i % 2)), 22) for i in range(k)]
# ---------- muri, finestre, porte
def b41_wall(mb, R, r, z0, z1, col, a0, a1, holes=()):
    """Muro tondo intonacato con i vani veri: holes = (gradi, larghezza, z basso, z alto)."""
    H = sorted((d-math.degrees(math.asin(w/2/r)), d+math.degrees(math.asin(w/2/r)), p, q) for d, w, p, q in holes if a0 < d < a1); A = a0; rects = []
    for b0, b1, p, q in H: rects += [(A, b0, z0, z1)]+([(b0, b1, z0, p)] if p > z0+.01 else [])+([(b0, b1, q, z1)] if q < z1-.01 else []); A = b1
    for b0, b1, p, q in rects+[(A, a1, z0, z1)]:
        f = lambda u, v: (lambda a, z: Vector(((r-.03*n3((math.cos(a)*3, math.sin(a)*3, z*1.1), 1.5))*math.cos(a), (r-.03*n3((math.cos(a)*3, math.sin(a)*3, z*1.1), 1.5))*math.sin(a), z)))(math.radians(lerp(b0, b1, u)), lerp(p, q, v))
        with tint(mb, col): sheet(mb, f, max(2, round((b1-b0)/5)), max(2, round((q-p)/.28)), PLASTER, lambda u, v: lerp(.70, 1, min(1, (lerp(p, q, v)-z0)*1.4)), lambda u, v: (tri_wave(math.radians(lerp(b0, b1, u))*r/3.4), tri_wave(lerp(p, q, v)/2.6)), flip=True)
def b41_bare(mb, R, r, a0, a1, z1, n, free, cols=B41_STONE):
    """Pietre che escono dall'intonaco: una fila rotta al piede e qualche gruppo piu' in alto."""
    a = a0+1
    while a < a1-4:
        w = R.uniform(.26, .44); d = math.degrees(w/r)
        if free(a+d/2, 0):
            for z, h in ((0, R.uniform(.15, .20)),)+(((.18, R.uniform(.13, .17)),) if R.random() < .55 else ()):
                with on_in(mb, r+.03, a+d/2, z), tint(mb, R.choice(cols)): stone(mb, R, -w/2, 0, w-.01, h, .085)
        a += d
    for _ in range(n):
        a, z = R.uniform(a0+4, a1-4), R.uniform(.5, z1-.4)
        if free(a, z):
            with on_in(mb, r, a, z), put(mb, 0, 0, 0, 0, 90):
                for j in range(R.choice((3, 4, 5))): x, y, w = -.30+.27*(j % 2)+.10*(j//2), .155*(j//2), R.uniform(.23, .265); tile(mb, R, rect_poly(x, x+w, y, y+.148), R.choice(cols), S_PAINT, .050, bev=.024, h=.09, gap=.004)
def b41_reveal(mb, w, h, d, col, floor=True):
    """Spalle, cielo e soglia di un vano profondo d; origine al centro della soglia, muro su y = 0."""
    e = -.05                                                                                       # il muro e' curvo: la spalla sporge fino a coprirne il bordo
    for P, k in (([(-w/2, e, 0), (-w/2, d, 0), (-w/2, d, h), (-w/2, e, h)], .85), ([(w/2, d, 0), (w/2, e, 0), (w/2, e, h), (w/2, d, h)], .85), ([(-w/2, d, h), (w/2, d, h), (w/2, e, h), (-w/2, e, h)], .62))+((([(-w/2, e, 0), (w/2, e, 0), (w/2, d, 0), (-w/2, d, 0)], 1.),) if floor else ()):
        with tint(mb, col): quad(mb, P, PLASTER, k, [(.1, .1), (.3, .1), (.3, .7), (.1, .7)])
def b41_window(mb, R, w, h, z, lattice=True, shutter=None):
    """Finestrella nel muro spesso: architrave rozzo, davanzale di pietra, grata di listelli e lo scuro aperto."""
    c = '#8A5F3A'
    with put(mb, 0, 0, z):
        b41_reveal(mb, w, h, .26, '#E0D0AE')
        with put(mb, 0, .245, 0): view(mb, w, h, z*3+w)
        if lattice:
            n, m = max(2, round(w/.13)), max(2, round(h/.13)); [box(mb, R, (-w/2+w*i/n, .13, h/2), (.030, .024, h), c, 2, bev=.004) for i in range(1, n)]; [box(mb, R, (0, .108, h*i/m), (w, .024, .030), c, 0, bev=.004) for i in range(1, m)]
        else: box(mb, R, (0, .16, h/2), (.045, .045, h), c, 2, bev=.006); box(mb, R, (0, .15, h*.52), (w, .04, .045), c, 0, bev=.006)
        box(mb, R, (0, .02, h+.075), (w+.46, .22, .17), B41_W, 0, bev=.028)
        with tint(mb, '#D6CAB0'): stone(mb, R, -w/2-.12, -.10, w+.24, .10, .10, y=.02)
        if shutter:
            with put(mb, -w/2-.02, -.03, .01, -152):
                k = 3; [box(mb, R, (-w*.92*(i+.5)/k, 0, h/2), (w*.92/k-.005, .030, h-.02), shutter if i % 2 else tuple_hex(shutter, .92), 2, bev=.006) for i in range(k)]; [box(mb, R, (-w*.46, -.024, q*h), (w*.86, .022, .06), tuple_hex(shutter, .8), 0, bev=.005) for q in (.2, .8)]
def b41_plain(mb, w, z0, z1, r, seed, gold='#E2A93C'):
    """La pianura dietro una porta aperta: fondale curvo di cielo e nuvole, poi mesa, colline e campi a sagoma netta, uno davanti all'altro."""
    o = getattr(mb, 'sky', False); mb.sky = True; A = math.radians(74); mb.t = None
    def band(top, bot, col, dr, nu, nv=1):
        P = lambda u, z: ((r-dr)*math.sin(lerp(-A, A, u)), .30+(r-dr)*math.cos(lerp(-A, A, u))*.62, z); m = nv+1; q = [(i/nu, j/nv) for i in range(nu+1) for j in range(m)]
        mb.add([P(u, lerp(bot(u*w+seed), top(u*w+seed), v)) for u, v in q], [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nv)], [(.5, .5)]*len(q), [tuple(min(1, k) for k in col(u*w+seed, v)) for u, v in q], smooth=False)
    mix = lambda a, b, t: tuple(lerp(p, q, max(0, min(1, t))) for p, q in zip(hx(a, 1., 1.), hx(b, 1., 1.))); base = lambda x: z0
    def sky(x, v):
        z = lerp(z0, z1, v); a = mix('#F8E2AE', '#4E9EE0', (z-1.2)/.9); c = max(0, min(1, (n3((x*1.1, z*2.6, 5), 1.)+.05)*5)); return tuple(lerp(p, q, c*.85) for p, q in zip(a, hx('#FFF8EA', 1., 1.)))
    with glow(mb, '#FFFFFF'):
        mb.t = None; band(lambda x: z1, base, sky, 0, 72, 48)
        mesa = lambda x: 1.27+(.24 if .30 < (x*.62+.1) % 1.5 < .62 else .13 if .22 < (x*.62+.1) % 1.5 < .80 else 0)+.012*math.sin(x*23)
        for k, (top, a, b) in enumerate(((mesa, '#A8705E', '#D09A7E'), (lambda x: 1.23+.05*math.sin(x*2.1)+.02*math.sin(x*6.1+1), '#8E9A52', '#B4AC5E'), (lambda x: 1.10+.035*math.sin(x*1.7+2), '#D9A840', '#C08A34'), (lambda x: .92+.03*math.sin(x*2.6)+.018*abs(math.sin(x*37)), '#EBC058', gold))): band(top, base, lambda x, v, a=a, b=b: tuple(q*(1+.07*math.sin(v*24+x*1.3)) for q in mix(b, a, v**3)), .02+.02*k, 160, 14)
        for i in range(9): x = (i*.37+.13*math.sin(i*5)) % 1; c = Vector(((r-.11)*math.sin(lerp(-A, A, x)), .30+(r-.11)*math.cos(lerp(-A, A, x))*.62, 1.10+.03*math.sin(i*3))); [soft(mb, tuple(c+Vector((d, 0, h))), (q, .02, q*.8), k, 2, .15, 9, 6) for d, h, q, k in ((0, 0, .085, '#6E8438'), (.035, -.012, .06, '#8A9A44'))]
    mb.sky = o
def b41_doorway(mb, R, w, h, col, gallery, seed):
    """Porta aperta in fuori nel muro spesso; fuori la strada o il ballatoio, e la pianura."""
    d = .30; b41_reveal(mb, w, h, d, '#DCCBA8', False)
    for s in (-1, 1): box(mb, R, (s*(w/2+.055), -.02, h/2), (.17, .16, h), B41_W, 2, bev=.025)
    box(mb, R, (0, -.03, h+.10), (w+.62, .20, .21), B41_W, 0, bev=.035); [box(mb, R, (s*(w/2-.035), d-.05, h/2), (.07, .09, h), '#6A4629', 2, bev=.012) for s in (-1, 1)]; box(mb, R, (0, d-.05, h-.04), (w, .09, .08), '#6A4629', 0, bev=.012)
    S = [(-w/2, -.10), (w/2, -.10), (w/2, d+.02), (-w/2, d+.02)]; b41_prism(mb, [(*p, -.05) for p in S], [(*p, .022) for p in S], '#CFC2A6' if not gallery else '#8A6038', S_PAINT[0] if not gallery else None)
    with put(mb, w/2-.06, d-.02, .03, -104):                                                       # anta sul cardine destro, spalancata verso fuori
        L = w-.12; k = 5
        for i in range(k): box(mb, R, (-L*(i+.5)/k, .0, (h-.10)/2), (L/k-.006, .05, h-.12-.012*(i % 2)), tuple_hex(col, (1., .92, 1.06, .96, 1.02)[i]), 2, bev=.008)
        for z in (.35, 1.0, 1.65): box(mb, R, (-L/2, -.040, z), (L-.06, .032, .13), tuple_hex(col, .82), 0, bev=.008); box(mb, R, (-L*.36, .034, z), (L*.70, .012, .055), IRONC, 0, bev=.003)
        ring_rod(mb, (-L+.12, -.075, 1.02), .055, .010, IRONC, 18, 'y')
    if gallery:
        for i in range(7): box(mb, R, (0, d+.06+.125*i, -.02), (2.5, .118, .045), ('#A87A4A', '#96693C', '#B08452')[i % 3], 0, bev=.008)
        y = d+.80; [box(mb, R, (x, y, .46), (.085, .085, 1.0), '#8A6038', 2, bev=.014) for x in (-1.05, -.35, .35, 1.05)]; [box(mb, R, (0, y-.01, z), (2.4, .06, .075), '#9A6C40', 0, bev=.014) for z in (.50, .96)]
    else:
        with tint(mb, '#C9A46A'): sheet(mb, lambda u, v: Vector((lerp(-1.2, 1.2, u), d+.02+1.0*v, -.02+.02*n3((u*4, v*3, 2), 1.5))), 14, 6, PLASTER, lambda u, v: .8+.3*n3((u*6, v*5, 1), 1.6), lambda u, v: (.1+.6*u, .1+.4*v))
        for _ in range(70): x, y = R.uniform(-1.1, 1.1), d+R.uniform(.15, .95); (abs(x) > .42 or R.random() < .15) and rod(mb, (x, y, -.02), (x+R.uniform(-.05, .05), y+R.uniform(-.03, .03), R.uniform(.10, .30)), .005, R.choice(('#D9B45E', '#C9A24A', '#A8984E')), .001, 3, PLASTER)
    b41_plain(mb, 2.8, -.30 if gallery else -.04, h+.45, 1.45, seed); WINDOWS.append((mb.M @ Matrix.Translation((0, .12, .05)), w*.86, h*.92))
def b41_solid(x, y):
    """Dove il tavolato c'e': niente nel vano della scala, nella botola e attorno all'albero."""
    r = math.hypot(x, y); a = math.degrees(math.atan2(y, x)); h = B41_HATCH
    return .23 < r < B41_R+.06 and not (r > 2.96 and 8 < a < 54) and not (h[0] < x < h[1] and h[2] < y < h[3])
def b41_boards(R, w, L, piece):
    """Assi parallele a Y tagliate sui vani, con le teste oblique dove il vano e' curvo: piece(poligono antiorario)."""
    x = -B41_R-.06; st = .02
    def spans(x):
        out = []; y = -B41_R-.1; o = None
        while y < B41_R+.12:
            s = b41_solid(x, y)
            if s and o is None: o = y
            if not s and o is not None: out.append((o, y)); o = None
            y += st
        return out
    while x < B41_R+.05:
        ww = w*R.uniform(.86, 1.12); ww = next((e-x for e in B41_HATCH[:2] if x+.02 < e < x+ww+.05), ww); a, b = spans(x+.004), spans(x+ww-.004)
        if len(a) != len(b): a = b = spans(x+ww/2)
        for (y0, y1), (v0, v1) in zip(a, b):
            m = max(1, round((y1-y0)/R.uniform(*L))); T = [0]+sorted((i+R.uniform(-.18, .18))/m for i in range(1, m))+[1]
            for s, t in zip(T, T[1:]): piece([(x, lerp(y0, y1, s)), (x+ww, lerp(v0, v1, s)), (x+ww, lerp(v0, v1, t)), (x, lerp(y0, y1, t))])
        x += ww
# ---------- sacchi, farina, grano
def b41_sack(mb, R, x, y, z=0., r=.21, h=.50, fill=None, col=B41_SACKC, band=None, rz=None):
    """Sacco di tela: chiuso e legato, oppure aperto con l'orlo arrotolato e il contenuto colmo."""
    with put(mb, x, y, z, R.uniform(0, 360) if rz is None else rz):
        o = getattr(mb, 'cls', None); mb.cls = CLOTH_; sd = R.uniform(0, 30); c = tuple_hex(col, R.uniform(.93, 1.05))
        if fill: turn(mb, [(0, 0, .5), (r*.80, .002, .55), (r*1.0, h*.10, .80), (r*1.08, h*.30, .95), (r*1.0, h*.58, 1), (r*.86, h*.80, .95), (r*.93, h*.86, 1), (r*1.02, h*.93, 1.05), (r*.98, h*1.0, 1.05), (r*.86, h*.99, .85), (r*.80, h*.88, .55), (r*.78, h*.80, .5)], c, reg=PLASTER, n=22, wob=.09, seed=sd, sm=1)
        else: turn(mb, [(0, 0, .5), (r*.80, .002, .55), (r*1.0, h*.10, .80), (r*1.10, h*.30, .95), (r*1.02, h*.55, 1), (r*.70, h*.74, .95), (r*.30, h*.83, .7), (r*.27, h*.86, .75), (r*.46, h*.96, 1.05), (r*.40, h*1.0, 1), (r*.20, h*.96, .6), (0, h*.93, .5)], c, reg=PLASTER, n=20, wob=.12, seed=sd, sm=1); turn(mb, [(r*.29, h*.815, .8), (r*.35, h*.835, 1), (r*.35, h*.855, 1), (r*.29, h*.875, .8)], '#8A5A34', reg=PLASTER, n=12)
        if band: turn(mb, [(r*1.06, h*.31, .95), (r*1.135, h*.32, 1), (r*1.125, h*.42, 1), (r*1.02, h*.43, .95)], band, reg=PLASTER, n=22 if fill else 20, wob=.09 if fill else .12, seed=sd)
        mb.cls = o
        if fill: turn(mb, [(r*.84, h*.86, .75), (r*.60, h*.96, .95), (r*.28, h*1.07, 1.03), (0, h*1.11, 1.05)], fill, reg=PLASTER, n=18, wob=.06, seed=sd)
def b41_lying(mb, R, x, y, z, rz, L=.66, w=.40, h=.25, col=B41_SACKC, band=None):
    """Sacco pieno coricato, con gli angoli cuciti."""
    with put(mb, x, y, z, rz):
        o = getattr(mb, 'cls', None); mb.cls = CLOTH_; c = tuple_hex(col, R.uniform(.92, 1.06)); soft(mb, (0, 0, 0), (L, w, h), c, 3.0, .08, 18, 9)
        for sx in (-1, 1): [soft(mb, (sx*L*.455, sy*w*.36, h*.36), (.075, .055, .055), c, 2, .1, 7, 5) for sy in (-1, 1)]
        if band: soft(mb, (-L*.08, 0, -.002), (.085, w*1.012, h*1.02), band, 3.4, .06, 18, 9)
        mb.cls = o
def b41_grains(mb, R, x, y, w, d, k, z=.004, cols=('#E2BC58', '#D2A03E', '#F0D488')):
    for _ in range(k):
        px, py, b = x+R.gauss(0, w*.4), y+R.gauss(0, d*.4), R.uniform(0, 3.14); u, v = Vector((math.cos(b), math.sin(b), .15))*.013, Vector((-math.sin(b), math.cos(b), .15))*.006; p = Vector((px, py, z+.003))
        with tint(mb, R.choice(cols)): quad(mb, [p-u, p-v, p+u, p+v], PLASTER, 1.)
def b41_heap(mb, f, nu, nv, c0, c1, flip=False):
    """Superficie granulosa: farina o grano, con due toni mescolati."""
    a, b = hx(c0), hx(c1)
    sheet(mb, f, nu, nv, PLASTER, lambda u, v: tuple(lerp(p, q, min(1, max(0, .5+n3((u*nu*.8, v*nv*.8, 2), 1.))))*(.92+.12*n3((u*6, v*6, 8), 1.)) for p, q in zip(a, b)), lambda u, v: (.2+.5*u, .2+.5*v), flip=flip)
def b41_mat(R, w, d, col='#C9A862', edge='#8A5A34'):
    """Stuoia di paglia a cordoni, con l'orlo cucito e qualche filo sciolto."""
    mb = MB(); n = round(d/.045)
    for i in range(n): y = -d/2+d*(i+.5)/n; soft(mb, (R.uniform(-.008, .008), y, 0), (w*R.uniform(.98, 1.0), d/n*1.05, .020), tuple_hex(col, .92+.14*(i % 3)/2), 5, .02, 16, 4, THATCH)
    [box(mb, R, (s*w*.42, 0, .012), (.030, d*.98, .022), edge, 1, bev=.006) for s in (-1, 1)]
    for s in (-1, 1): [rod(mb, (s*w*.49, y, .010), (s*(w*.49+R.uniform(.03, .08)), y+R.uniform(-.02, .02), .006), .004, col, .002, 4, THATCH) for y in (R.uniform(-d/2, d/2) for _ in range(14))]
    return mb
def b41_scoop(m, Q, fill=None):
    """Sessola di legno scavata, col manico tornito."""
    f = lambda u, v, k=1.: Vector((.085*k*math.cos(math.pi*(1+u))*(1-.10*v), -.19+.26*v, .085-.085*k*math.sin(math.pi*u)*(1-.12*v))); c = '#A9743F'
    with tint(m, c): sheet(m, lambda u, v: f(u, v), 14, 4, W_PAINT[1], .85, flip=True); sheet(m, lambda u, v: f(u, v, .88), 14, 4, W_PAINT[1], .75)
    for v in (0, 1): tube(m, [f(i/12, v, .94) for i in range(13)], .0065, col='#8A5A30', n=6, k=1)
    b41_prism(m, [(-.066, .066, .02), (.066, .066, .02), (.066, .084, .02), (-.066, .084, .02)], [(-.075, .066, .098), (.075, .066, .098), (.075, .084, .098), (-.075, .084, .098)], '#96643A'); rod(m, (0, .08, .066), (0, .24, .085), .016, c, .013, 12, W_PAINT[1]); soft(m, (0, .25, .070), (.042, .042, .034), c, 2, 0, 10, 7)
    if fill: soft(m, (0, -.045, .014), (.135, .19, .095), fill, 2.4, .05, 14, 8)
# ---------- piano terra: il palmento
def p_b41_stones(R):
    """Il palmento: zoccolo di pietra, tino ottagonale, macina coi pioli, due ruote verticali mosse dalla corona dell'albero, scivolo della farina."""
    mb = MB(); w = B41_W
    b41_octo(mb, .70, 1.17, .02, .30, ('#A2957E', '#948872', '#AA9D86'), reg=S_PAINT[0])
    for i in range(8):
        d = 22.5+45*i; L = 2*1.13*math.tan(math.pi/8)
        with put(mb, *b41_xy(1.13, d), 0, d+90):
            for z, h in ((0, .155), (.155, .15)):
                x = -L/2; k = 3 if z else 2
                for j in range(k):
                    with tint(mb, R.choice(('#D2C4A6', '#C2B498', '#DCD0B4', '#B8AA94'))): stone(mb, R, x, z, L/k, h, .085)
                    x += L/k
            b = 2*1.0*math.tan(math.pi/8); [box(mb, R, (-b/2+b*(j+.5)/5, .13+.02, .60), (b/5-.005, .05, .64), ('#94683E', '#8A5E36', '#9E7044', '#865A34')[(i+j*3) % 4], 2, bev=.008) for j in range(5) if not (i == 6 and j in (1, 2, 3))]
            if i == 6: [box(mb, R, (0, .15, z), (b*.6-.01, .05, h), '#8A5E36', 0, bev=.008) for z, h in ((.41, .24), (.855, .11))]
            box(mb, R, (0, .112, .38), (b+.03, .035, .07), '#6E4828', 0, bev=.008)
        x, y = b41_xy(1.0/math.cos(math.pi/8)-.005, 45*i)
        with put(mb, x, y, .60, 45*i): box(mb, R, (0, 0, 0), (.09, .11, .66), '#74502F', 2, bev=.016)
    b41_octo(mb, .885, 1.075, .915, 1.0, ('#A87848', '#9C6C3E', '#B08050')); [b41_nail(mb, (*b41_xy(1.03, 45*i+q), 1.004), .026) for i in range(8) for q in (-3.4, 3.4)]
    turn(mb, [(.95, .60, .6), (.90, .66, .8), (.86, .695, 1), (.79, .70, .9)][::-1], B41_FLOUR, reg=PLASTER, n=40, wob=.02); turn(mb, [(.86, .50, .5), (.86, .62, .6), (.3, .62, .5)], '#8E8688', reg=S_PAINT[0], n=36)
    turn(mb, [(.25, .64, .5), (.795, .635, .6), (.815, .655, .85), (.815, .865, 1), (.795, .885, 1.05), (.275, .885, 1), (.25, .865, .8), (.25, .64, .35)], '#BDB6B4', reg=S_PAINT[0], n=48); turn(mb, [(.815, .72, .7), (.826, .725, 1), (.826, .775, 1), (.815, .78, .7)], '#54525A', reg=PLASTER, n=44)
    for i in range(32):                                                                              # rigature della macina, a raggi inclinati
        a = 360*i/32
        for r0, r1, q in ((.60, .795, 5), (.275, .455, 7)):
            if r0 < .5 and i % 2: continue
            p = [b41_xy(r0, a-.55), b41_xy(r1, a+q-.55), b41_xy(r1, a+q+.55), b41_xy(r0, a+.9)]
            with tint(mb, '#746C70'): quad(mb, [(*c, .8865) for c in p], PLASTER, .8)
    for i in range(9): a = 40*i; b41_sec(mb, .465, .570, a+.3, a+39.7, .882, .922, ('#8E5C34', '#7E5030', '#966438')[i % 3], 3)
    b41_teeth(mb, R, 27, 225, .517, .058, .918, 1.005, .056, face=True, tip=.7)                      # 27 pioli: dente sotto la prima ruota, vano sotto la seconda
    b41_shaft(mb, (0, 0, .50), (0, 0, B41_H+.62), .15, '#6E4A2C', (.17, .43, .72), 18); b41_ropes(mb, (0, 0, 2.06), .15, 4); b41_ropes(mb, (0, 0, 2.74), .15, 5)
    with put(mb, 0, 0, 1.672): b41_wheel(mb, R, .235, .362, -.047, .047, '#865634', 8, 4, .20, .085, .04); b41_teeth(mb, R, 16, 0, .30, .070, -.040, -.145, .052, face=True)
    for d, off in ((225, 0.), (45, 7.5)):
        with put(mb, 0, 0, 1.425, d-90, -90):                                                          # asse coricato: z locale va dal centro in fuori
            b41_shaft(mb, (0, 0, .235), (0, 0, 1.085), .045, '#5E5A5E', (), 12); b41_lantern(mb, 8, 22.5, .15, .262, .358, .0235, .036)
            with put(mb, 0, 0, .52): b41_wheel(mb, R, .305, .412, -.042, .042, '#8A5836', 8, 6, .105, .075, .05); b41_teeth(mb, R, 24, 90+off, .46, (-.036, .036), .056, .040, .066)
            for z in (.70, .985): box(mb, R, (0, .205, z), (.20, .265, .085), '#7A5030', 1, bev=.014); box(mb, R, (0, -.035, z), (.17, .065, .080), '#6A4426', 0, bev=.014); [rod(mb, (s*.066, -.075, z), (s*.066, .30, z), .010, IRONC, n=6) for s in (-1, 1)]; turn(mb, [(.045, z-.046, .7), (.062, z-.046, 1), (.062, z+.046, 1), (.045, z+.046, .7)], '#A9793C', reg=PLASTER, n=14)
            box(mb, R, (0, .372, .845), (.27, .075, .50), '#8E6038', 2, bev=.014)
    with put(mb, 0, 0, 0, 292.5):                                                                    # scivolo della farina, verso X locale
        P = lambda s, y, h: (lerp(.86, 1.47, s), y, lerp(.665, .505, s)+h)
        b41_prism(mb, [P(0, -.125, -.02), P(1, -.10, -.02), P(1, .10, -.02), P(0, .125, -.02)], [P(0, -.125, .004), P(1, -.10, .004), P(1, .10, .004), P(0, .125, .004)], '#A87848')
        for s in (-1, 1): b41_prism(mb, [P(0, s*.125, -.03), P(1, s*.10, -.03), P(1, s*.122, -.03), P(0, s*.147, -.03)], [P(0, s*.125, .155), P(1, s*.10, .095), P(1, s*.122, .095), P(0, s*.147, .155)], '#94663A')
        b41_heap(mb, lambda u, v: Vector(P(u, (v-.5)*lerp(.245, .195, u), .006+(.050+.018*math.sin(u*9))*(1-max(0, (u-.72)/.28)**2)*(1-(2*v-1)**2)**.7)), 16, 8, B41_FLOUR, '#EADFC8'); box(mb, R, (1.05, 0, .47), (.07, .26, .05), '#6E4828', 1, bev=.010); [seg(mb, R, (1.02, s*.10, .50), (1.24, s*.095, .555), (.04, .04), '#6E4828', .008) for s in (-1, 1)]
    return mb
def p_b41_hopper(R):
    """La tramoggia sul cavalletto: il grano scende dal condotto del piano alto, la scarpetta appesa lo versa nell'occhio della macina. X locale verso l'esterno."""
    mb = MB(); w = '#7A5230'; c = '#A06E40'
    for s in (-1, 1): box(mb, R, (.93, s*.42, 1.62), (.095, .095, 1.26), w, 2, bev=.016); box(mb, R, (.72, s*.42, 2.20), (.72, .085, .10), w, 0, bev=.016); seg(mb, R, (.92, s*.42, 1.66), (.50, s*.42, 2.18), (.060, .055), w, .012)
    box(mb, R, (.93, 0, 1.30), (.07, .80, .08), w, 1, bev=.014); box(mb, R, (1.0, 0, 2.20), (.085, .92, .10), w, 1, bev=.016)
    T = [(.40, -.38), (1.16, -.38), (1.16, .38), (.40, .38)]; Bq = [(.62, -.08), (.78, -.08), (.78, .08), (.62, .08)]; z0, z1 = 1.56, 2.44
    f = lambda i, t: Vector((*[lerp(Bq[i % 4][j], T[i % 4][j], t) for j in (0, 1)], lerp(z0, z1, t))); ctr = Vector((.74, 0, 0))
    for i in range(4):
        for k in range(5):
            t0, t1 = k/5+.004, (k+1)/5-.004; a, b, d, e = f(i, t0), f(i+1, t0), f(i+1, t1), f(i, t1); q = lambda p, g: Vector((lerp(.70, p.x, g), p.y*g, p.z)); s = 1-.022/max(.10, (a-Vector((.70, 0, a.z))).length)
            b41_prism(mb, [a, b, q(b, s), q(a, s)], [e, d, q(d, 1-.03/.4), q(e, 1-.03/.4)], tuple_hex(c, (1., .9, 1.06, .95, 1.02)[(k+i) % 5]))
        seg(mb, R, f(i, .02), f(i, 1.), (.045, .045), '#6E4828', .010); seg(mb, R, f(i, 1.)+Vector((0, 0, .01)), f(i+1, 1.)+Vector((0, 0, .01)), (.065, .055), '#7E5432', .012); seg(mb, R, f(i, .55), f(i+1, .55), (.030, .012), IRONC, .003)
    b41_heap(mb, lambda u, v: Vector((lerp(.455, 1.10, u), lerp(-.33, .33, v), 2.30+.10*math.exp(-((u-.6)**2+(v-.5)**2)*7)+.008*n3((u*20, v*20, 3), 1.))), 16, 16, '#DDA030', '#FFD468')
    S = lambda s, y, h: (lerp(.80, .205, s), y, lerp(1.475, 1.10, s)+h)                             # scarpetta inclinata
    b41_prism(mb, [S(0, -.10, 0), S(1, -.065, 0), S(1, .065, 0), S(0, .10, 0)], [S(0, -.10, .020), S(1, -.065, .020), S(1, .065, .020), S(0, .10, .020)], '#B0814E'); [b41_prism(mb, [S(0, s*.10, 0), S(1, s*.065, 0), S(1, s*.082, 0), S(0, s*.118, 0)], [S(0, s*.10, .10), S(1, s*.065, .065), S(1, s*.082, .065), S(0, s*.118, .10)], '#94663A') for s in (-1, 1)]
    b41_heap(mb, lambda u, v: Vector(S(lerp(.04, .97, u), (v-.5)*lerp(.19, .125, u), .024+.030*(1-(2*v-1)**2))), 12, 6, '#DDA030', '#FFD468', True)
    [tube(mb, [S(.72, s*.09, .05), (.52, s*.30, 1.78), (.50, s*.42, 2.15)], .007, col=ROPE, n=5, reg=PLASTER, k=3) for s in (-1, 1)]
    return mb
def p_b41_duct(R):
    """Condotto di assi: dal tavolato alla bocca della tramoggia. X locale verso l'esterno."""
    mb = MB(); p, q = Vector((1.86, 0, B41_H+.05)), Vector((.90, 0, 2.60)); d = (q-p).normalized(); L = (q-p).length; o = mb.M.copy(); mb.M = o @ Matrix.Translation(p) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4(); c = '#A47446'
    for s in (-1, 1): box(mb, R, (L/2, s*.105, 0), (L, .024, .22), c, 0, bev=.006); box(mb, R, (L/2, 0, s*.105), (L, .190, .024), tuple_hex(c, .94), 0, bev=.006)
    for t in (.30, .72, .985): [box(mb, R, (L*t, s*.122, 0), (.05, .020, .262), '#6E4828', 2, bev=.005) for s in (-1, 1)]; [box(mb, R, (L*t, 0, s*.122), (.05, .262, .020), '#6E4828', 1, bev=.005) for s in (-1, 1)]
    mb.M = o; [seg(mb, R, (1.24, s*.12, 2.95), (1.24, s*.12, 3.36), (.012, .035), IRONC, .003) for s in (-1, 1)]; return mb
# ---------- piano terra: chi ci vive e ci lavora
def b41_balance(mb, R, x, y, z):
    """Bilancia a due piatti d'ottone: colonna tornita, coltello, indice, catenelle; a pesi, i sassi del fiume."""
    with put(mb, x, y, z):
        box(mb, R, (0, 0, .025), (.40, .22, .05), '#5E3E28', 0, bev=.012); turn(mb, [(.085, .05, .7), (.090, .065, 1), (.045, .10, .9), (.026, .14, 1), (.032, .22, 1), (.020, .30, .9), (.018, .60, 1), (.034, .63, 1), (.030, .66, 1), (0, .70, 1)], BRASS, reg=PLASTER, n=20, sm=1)
        for s in (-1, 1): curve_seg(mb, R, (0, 0, .655), (s*.20, 0, .70), (s*.40, 0, .645), (.020, .030), BRASS, 5); ring_rod(mb, (s*.40, 0, .625), .016, .004, BRASS, 10, 'y'); [chain(mb, [(s*.40, 0, .61), (s*.40+.135*math.cos(a), .135*math.sin(a), .245)], .016, BRASS) for a in (.5, 2.6, 4.7)]; turn(mb, [(0, .185, .7), (.07, .190, .8), (.125, .215, .95), (.150, .245, 1.1), (.143, .247, 1), (.115, .220, .75), (.06, .200, .65), (0, .197, .6)], BRASS, (s*.40, 0, 0), PLASTER, 26)
        rod(mb, (0, -.012, .66), (0, -.012, .50), .004, IRONC, .002, 6); box(mb, R, (0, -.022, .49), (.12, .006, .035), '#E6D6B4', bev=.003); b41_sack(mb, R, -.40, 0, .20, .060, .15, None, '#D9C6A0'); [soft(mb, (.40+dx, dy, .200), (q, q*.8, q*.6), c, 2.2, .10, 9, 6) for dx, dy, q, c in ((-.045, .03, .080, '#8E929A'), (.045, .035, .066, '#A89C8E'), (.01, -.05, .072, '#7E8894'))]
        for i, q in enumerate((.12, .10, .085, .07, .055)): soft(mb, (.27+.105*i, -.02+.012*(-1)**i, -.0), (q, q*.85, q*.6), ('#8E929A', '#A89C8E', '#7E8894', '#B4A896', '#9A8E9C')[i], 2.2, .10, 10, 7)
def p_b41_counter(R, L=1.75):
    """Il banco della pesata: si pesa il grano di chi arriva e la farina che riparte. Sotto, i sacchi gia' pesati di ogni famiglia."""
    mb = MB(); d, h = .58, .84; [box(mb, R, (0, -d*(i+.5)/3, h), (L*R.uniform(.985, 1.), d/3-.005, .065), ('#A87646', '#9A6A3C', '#B08050')[i], 0, bev=.012) for i in range(3)]
    for s in (-1, 1): [box(mb, R, (s*(L/2-.10), y, h/2-.03), (.10, .10, h-.06), '#744C2C', 2, bev=.016) for y in (-.09, -d+.09)]; box(mb, R, (s*(L/2-.10), -d/2, .14), (.07, d-.2, .08), '#744C2C', 1, bev=.012)
    box(mb, R, (0, -d+.07, h-.09), (L-.2, .05, .11), '#7E5432', 0, bev=.012); box(mb, R, (0, -.10, .14), (L-.2, .06, .08), '#744C2C', 0, bev=.012)
    b41_lying(mb, R, -.44, -.30, 0, 86, .56, .38, .22, band='#3E5E92'); b41_lying(mb, R, -.42, -.29, .205, 94, .54, .36, .21, band='#3E5E92'); b41_lying(mb, R, -.43, -.31, .400, 88, .50, .36, .20, '#D2B88A', '#3E5E92'); b41_sack(mb, R, .02, -.28, 0, .185, .50, None, '#D6BE92', '#A8432F'); b41_sack(mb, R, .43, -.30, 0, .19, .46, B41_FLOUR, '#C2A474', '#6E8A4A')
    b41_balance(mb, R, -.32, -.27, h+.032); z = h+.032; bowl(mb, .44, -.19, z, .125, '#B4693E', B41_FLOUR); bowl(mb, .69, -.23, z, .10, '#D9C6A0', B41_GRAIN); dust(mb, R, .40, -.38, z+.001, .62, .24, ground='#A87646', k=170)
    prop(mb, 'scoop', 'b41_flour', lambda m, Q: b41_scoop(m, Q, B41_FLOUR), .30, -.42, z, 62); prop(mb, 'chart', 'b41_tally', b41_tally, .62, -.045, z, 0); return mb
def b41_tally(m, Q):
    """Le tacche dei conti: per ogni famiglia un legnetto spaccato in due, il cordone del suo colore, una tacca per sacco."""
    box(m, Q, (0, 0, .20), (.44, .022, .38), '#8A5E38', 0, bev=.008); box(m, Q, (0, -.004, .385), (.48, .038, .030), '#6E4828', 0, bev=.008); box(m, Q, (0, -.018, .012), (.46, .06, .024), '#6E4828', 0, bev=.008)
    for i, (c, k) in enumerate((('#3E5E92', 7), ('#A8432F', 4), ('#6E8A4A', 9), ('#D9A23A', 2), ('#7A4A6E', 5))):
        x = -.168+.084*i; L = (.23, .26, .245, .22, .25)[i]; rod(m, (x, -.010, .345), (x, -.030, .348), .005, '#54525A', n=6)
        for s in (-1, 1):
            with put(m, x+s*.013, -.020, .33, 0, 0, s*1.6): b41_prism(m, [(-.010, -.007, -L), (.010, -.007, -L), (.010, .007, -L), (-.010, .007, -L)], [(-.011, -.007, -.02), (.011, -.007, -.02), (.011, .007, -.02), (-.011, .007, -.02)], '#D9B27A'); [box(m, Q, (0, -.0075, -.055-.019*j), (.021, .004, .0055), '#4A2E1C', bev=.001) for j in range(k)]
        ring_rod(m, (x, -.022, .322), .017, .0045, c, 12, 'y'); rod(m, (x+.012, -.028, .315), (x+.022, -.030, .262), .0035, c, n=5)
def p_b41_ark(R, L=1.12, d=.62, h=.70):
    """Il cassone della farina: arca di assi incastrate coi piedi alti dai topi, coperchio a capanna alzato, la farina e il setaccio lasciato a meta'."""
    mb = MB(); w, c = '#6E4828', '#9C6E42'
    for sx in (-1, 1):
        for y in (-.04, -d+.04): box(mb, R, (sx*(L/2-.04), y, h/2+.01), (.085, .085, h+.02), w, 2, bev=.016)
        [box(mb, R, (sx*(L/2-.03), -d/2, .24+.155*i), (.032, d-.12, .148), tuple_hex(c, (.95, 1.03, .9)[i]), 1, bev=.007) for i in range(3)]
    for y in (-.03, -d+.03): [box(mb, R, (0, y, .24+.155*i), (L-.12, .032, .148), tuple_hex(c, (1.02, .92, 1.05)[i]), 0, bev=.007) for i in range(3)]
    box(mb, R, (0, -d/2, .155), (L-.10, d-.08, .03), w, 0, bev=.006); [box(mb, R, (0, y, h-.05), (L-.12, .05, .07), w, 0, bev=.010) for y in (-.045, -d+.045)]
    b41_heap(mb, lambda u, v: Vector((lerp(-L/2+.07, L/2-.07, u), lerp(-d+.06, -.06, v), .50+.10*math.exp(-((u-.30)**2*9+(v-.55)**2*5))-.07*math.exp(-((u-.72)**2*26+(v-.4)**2*12))+.006*n3((u*14, v*9, 1), 1.))), 22, 12, B41_FLOUR, '#EADFC8')
    with put(mb, 0, -.02, h+.02, 0, -76):                                                            # coperchio alzato contro il muro
        for i, y in enumerate((-.10, -.30, -.50)): box(mb, R, (0, y, .012+(.035 if i == 1 else 0)), (L+.06, .205, .030), tuple_hex('#A87848', (1., .93, 1.04)[i]), 0, bev=.008)
        [box(mb, R, (s*L*.36, -.30, -.022), (.07, .54, .034), w, 1, bev=.008) for s in (-1, 1)]
    with put(mb, .24, -d+.20, .615, 10, 0, 3):                                                        # setaccio posato sui bordi della farina
        turn(mb, [(.165, 0, .7), (.175, .004, .95), (.175, .085, 1), (.168, .089, 1.05), (.160, .084, .8), (.160, .012, .6)], '#D2A468', reg=W_PAINT[1], n=30); turn(mb, [(.161, .020, .85), (0, .020, 1)], '#E9DEC6', reg=PLASTER, n=24); turn(mb, [(.11, .021, .9), (.05, .040, 1), (0, .046, 1.03)], B41_FLOUR, reg=PLASTER, n=16, wob=.08); [ring_rod(mb, (0, 0, z), .177, .004, '#8E5E34', 26) for z in (.018, .070)]
    return mb
def p_b41_bed(R, L=1.95, d=.86):
    """Letto del mugnaio lungo il muro: telaio di tronchetti, pagliericcio, lenzuolo e coperta ruggine buttata di lato. Testa verso -X."""
    mb = MB(); c = '#9A6E40'; z = .36
    for sx in (-1, 1):
        for y in (-.07, -d+.03): tube(mb, [(sx*(L/2-.03), y, 0), (sx*(L/2-.03), y, .62 if sx < 0 else .46)], .040, .034, c, 12, W_PAINT[1], 2, .10); soft(mb, (sx*(L/2-.03), y, .60 if sx < 0 else .44), (.085, .085, .050), c, 2, .05, 10, 6)
        [tube(mb, [(sx*(L/2-.03), -.05, q), (sx*(L/2-.03), -d+.01, q)], .026, col=c, n=10, wob=.10, k=3) for q in ((.24, .53) if sx < 0 else (.24, .38))]; [lash(mb, (sx*(L/2-.03), y, .24), .044, (0, 0, 1), 3, .008) for y in (-.07, -d+.03)]
    [tube(mb, [(-L/2, y, .25), (L/2, y, .25)], .032, col=c, n=10, wob=.10, k=4) for y in (-.07, -d+.03)]
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; soft(mb, (0, -d/2+.01, .235), (L-.10, d-.09, .19), '#D9B45E', 7, .05, 30, 10, THATCH)
    H = lambda x, y: .418+.018*n3((x*3, y*3, 2), 1.)
    def cover(x0, x1, y0, over, h, c, ph, k):
        """Panno che copre il pagliericcio da x0 a x1 e ricade davanti di over."""
        T_ = d-.045+y0
        def f(u, v):
            s = v*(T_+over); x = lerp(x0, x1, u)+.05*math.sin(v*5+ph)*(1 if u > .5 else .5)+.03*math.sin(v*11+ph); fold = .5+.5*math.sin(u*k*6.283+ph+1.2*v)
            if s < T_: y = y0-s; z_ = H(x, y)+h+.014*fold+.012*math.sin(x*9+y*7+ph); q = max(0, (s-T_+.10)/.10); return Vector((x, y, z_-.022*q*q))
            q = (s-T_); return Vector((x+.03*math.sin(q*9+ph), -d+.015-h*.9-.045*min(1, q*7)-.030*fold*min(1, q*5), H(x, -d)+h-.02-q+.012*fold))
        with tint(mb, c): both_sheet(mb, f, max(20, int(k*9)), 26, .005)
    cover(-L/2+.10, L/2-.10, -.06, .16, .024, '#EADFC6', 0., 5); cover(-.36, .20, -.05, .30, .072, '#C9A66E', 2.1, 3); cover(-.02, L/2-.06, -.05, .38, .112, '#B4482E', .7, 4)
    soft(mb, (-L/2+.27, -d/2+.02, .425), (.36, .56, .13), '#F0E6D0', 3.2, .07, 20, 10); mb.cls = o
    for _ in range(60): x = R.uniform(-L/2+.05, L/2-.05); rod(mb, (x, -d+.055, R.uniform(.25, .36)), (x+R.uniform(-.05, .05), -d+R.uniform(-.02, .02), R.uniform(.22, .33)), .0035, STRAWC, .002, 4, THATCH)
    return mb
def b41_toy(m, Q):
    """Mulinello intagliato: torre a doghe, cappello di paglia, quattro pale di tela che girano a soffiarci sopra."""
    turn(m, [(0, 0, .5), (.052, 0, .7), (.054, .010, 1), (.036, .135, 1), (.033, .140, .9), (0, .140, .8)], '#EADFC4', reg=PLASTER, n=14); turn(m, [(.045, .136, .7), (.047, .142, 1), (.026, .175, 1), (0, .205, 1)], '#D2A24A', reg=THATCH, n=16); box(m, Q, (0, -.046, .030), (.026, .012, .048), '#7E5030', 2, bev=.004); box(m, Q, (0, -.040, .098), (.014, .010, .020), '#4E7E8A', 2, bev=.003); rod(m, (0, -.02, .138), (0, -.066, .138), .005, '#54525A', n=7)
    for i in range(4):
        with put(m, 0, -.060, .138, 0, 0, 90*i+28):
            box(m, Q, (0, 0, .062), (.008, .006, .125), '#9A6A3C', 2, bev=.002); both(m, [(.004, 0, .030), (.036, .003, .034), (.036, .003, .118), (.004, 0, .120)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [tuple(hx(('#C4503A', '#F0E6D0')[i % 2]))]*4)
def b41_bell(m, Q):
    """La campanella della tramoggia: finche' il grano la tiene su tace; quando la tramoggia si vuota, cade e suona."""
    turn(m, [(.044, 0, .6), (.050, .002, 1), (.047, .014, 1), (.034, .038, 1), (.028, .066, 1), (.018, .078, 1), (0, .082, 1)], '#A9793C', reg=PLASTER, n=20); turn(m, [(.042, .003, .5), (.028, .034, .35), (0, .060, .3)][::-1], '#5E4428', reg=PLASTER, n=16); rod(m, (0, 0, .05), (0, 0, -.004), .004, IRONC, n=6); soft(m, (0, 0, -.012), (.018, .018, .018), IRONC, 2, 0, 8, 6); ring_rod(m, (0, 0, .092), .012, .004, IRONC, 10, 'y'); seg(m, Q, (0, 0, .10), (0, .004, .22), (.020, .005), '#6E4028', .002)
def p_b41_table(R):
    """Il desco del mugnaio: pane spezzato, brocca, due tazze, il mulinello che sta finendo per il figlio."""
    mb = p_table(R, 1.20, .62, .74, '#96683C'); z = .742; crumbs(mb, R, -.20, -.06, z, .3, .1, 14); prop(mb, 'loaf', 'b41', lambda m, Q: loaf(m, Q, 0, 0, 0, .26, 0), -.26, .06, z, 14); jug(mb, R, .02, .14, z, '#8A5A3A', .24, 200); cup(mb, -.06, -.16, z, '#8E5A3A'); cup(mb, .22, -.10, z, '#4F7A86'); plate(mb, R, -.38, -.17, z, .10, '#9A6E46', 'cheese'); prop(mb, 'toy', 'b41_mill', b41_toy, .42, .02, z, -14); curls(mb, R, .40, -.17, z, .16, 9); prop(mb, 'chisel', '0', lambda m, Q: chisel(m, Q, 0, 0, 0, 0), .27, -.22, z, 24); candle(mb, R, .13, .20, z, .15); return mb
def p_b41_pegs(R):
    """Asse coi pioli: il grembiule bianco di farina, il mantello, il mazzo di spighe dell'ultimo raccolto."""
    mb = MB(); box(mb, R, (0, -.02, 0), (.92, .045, .12), '#8A5F3A', 0, bev=.014)
    for i in range(4): x = -.345+.23*i; tube(mb, [(x, -.03, 0), (x, -.11, .012), (x, -.145, .05)], .014, .011, '#6E4828', 9)
    cloak(mb, R, -.345, .02, .66, .92, '#D8CFBA'); cloak(mb, R, -.115, .02, .62, .84, '#7E6A4E'); bunch(mb, R, .115, -.12, -.02, '#D9A84A', .44, .10); return mb
def b41_hat(m, Q):
    turn(m, [(.205, .006, .75), (.212, .010, 1), (.100, .018, .95), (.094, .030, .85), (.086, .085, 1), (.058, .108, 1), (0, .114, 1)], '#DDB862', reg=THATCH, n=28, wob=.02); turn(m, [(.204, .004, .6), (.09, .012, .5), (0, .014, .4)][::-1], '#B08E46', reg=THATCH, n=20); ring_rod(m, (0, 0, .036), .094, .011, '#A8432F', 24)
def p_b41_winch(R):
    """Il verricello del paranco, sul ritto della scala: tamburo con la corda avvolta, manovella, nottolino. Asse lungo X, schiena su y = 0."""
    mb = MB(); w = '#7A5030'; [box(mb, R, (s*.235, -.13, 0), (.075, .26, .20), w, 1, bev=.016) for s in (-1, 1)]; box(mb, R, (0, -.02, 0), (.62, .05, .15), w, 0, bev=.012); c = Vector((0, -.17, 0))
    with put(mb, *c, 0, 0, 90): turn(mb, [(0, -.20, .6), (.055, -.20, .8), (.055, .20, 1), (0, .20, .9)], '#9A6C40', reg=W_PAINT[1], n=16); [ring_rod(mb, (0, 0, -.135+.0275*i), .066, .0145, tuple_hex(ROPE, .92+.08*(i % 2)), 18) for i in range(11)]; [turn(mb, [(.05, z-.012, .7), (.105, z-.010, 1), (.105, z+.010, 1), (.05, z+.012, .7)], '#6E4828', n=20) for z in (-.172, .172)]
    rod(mb, (.20, -.17, 0), (.345, -.17, 0), .015, IRONC); seg(mb, R, (.335, -.17, 0), (.335, -.30, -.12), (.030, .018), IRONC, .004); rod(mb, (.335, -.30, -.12), (.45, -.30, -.12), .019, '#B0814E', reg=W_PAINT[1]); ring_rod(mb, (.335, -.17, 0), .034, .007, IRONC, 12, 'x'); return mb
def b41_stair(rm, R):
    """Scala curva lungo il muro: pedate murate da un lato, dall'altro un cosciale su due ritti; ringhiera di corda e pioli."""
    b = rm.g['Base']; Rw = B41_R; r0 = 2.98; a = lambda s: B41_A0+B41_DA*s; pt = lambda r, s, z: Vector((*b41_xy(r, a(s)), z)); cols = ('#A87848', '#9A6A3E', '#B08050')
    for i in range(B41_N):
        z = .2*(i+1); b41_sec(b, r0, Rw+.04, a(i)-.7, a(i+1)+.1, z-.050, z, cols[i % 3], 2); b41_sec(b, r0+.02, Rw+.04, a(i)+.05, a(i)+.55, z-.2, z-.050, '#7E5432', 1, shade=(.55, .8))
        if i: x, y = b41_xy(3.44, a(i+.5)); rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a(i+.5)), 4, 'Z'), [-.46, -.132, 0], [.46, .132, .2*i]))
    for i in range(B41_N-1): p, q = pt(r0-.025, i, .2*(i+1)-.10), pt(r0-.025, i+1, .2*(i+2)-.10); d = (q-p)*.04; seg(b, R, p-d, q+d, (.055, .27), '#74502F', .012)
    H = lambda s: .2*(s+1)+.90
    for i in range(3, B41_N, 1): p = pt(r0-.02, i+.5, .2*(i+1)-.02); rod(b, p, pt(r0-.02, i+.5, H(i+.5)-.13), .017, '#A0703F', .014, 8, W_PAINT[1])
    rail = [pt(r0-.02, s, H(s)-.12) for s in range(0, B41_N)]; tube(b, rail, .034, col='#8A5C34', n=10, wob=.05, k=2)
    for s, h in ((0, 1.16), (4.2, 1.98), (8.6, 2.84), (12.8, B41_H)):
        with put(b, *b41_xy(r0-.03, a(s)), 0, a(s)): box(b, R, (0, 0, h/2), (.13, .13, h), B41_W, 2, bev=.020); (h < 3) and soft(b, (0, 0, h-.02), (.15, .15, .10), '#8A5C34', 2.4, 0, 12, 8)
        x, y = b41_xy(r0-.03, a(s)); rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a(s)), 4, 'Z'), [-.065, -.065, 0], [.065, .065, h]))
    for i in range(3, B41_N): x, y = b41_xy(2.955, a(i+.5)); rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a(i+.5)), 4, 'Z'), [-.025, -.14, .2*i], [.025, .14, .2*(i+1)+.9]))
    P = lambda s: [*b41_xy(3.45, a(s)), .2*(s+1)]; rm.info['ramp'] = [P(-1), P(8), .84]; rm.info['stair'] = [P(8), P(16), .84]
    x, y = b41_xy(3.45, a(15.6)); rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a(15.6)), 4, 'Z'), [-.5, -.04, 3.0], [.5, .04, 4.7]))
def b41_ceiling(rm, R):
    """Tavolato visto da sotto: due travi maestre, travetti a raggiera, assi; i vani della scala e della botola sono veri."""
    mc = rm.g['Ceiling']; h = B41_H; w = B41_W; pl = ('#9A6E44', '#8E633A', '#A67A4C', '#84592F')
    b41_boards(R, .23, (1.4, 2.4), lambda P: b41_prism(mc, [(*p, h) for p in P], [(*p, h+.05) for p in P], R.choice(pl), R.choice(W_PAINT)))
    for d in (15, 37.5, 60, 82.5, 105, 127.5, 150, 172.5, 195, 217.5, 240, 262.5, 285, 330, 352.5):
        e = 2.93 if 8 < d < 54 else B41_R+.02; s = .47 if abs(math.sin(math.radians(d))) < .45 else .42
        with put(mc, 0, 0, 0, d): box(mc, R, ((s+e)/2, 0, h-.075), (e-s, .12, .15), tuple_hex(w, R.uniform(.92, 1.06)), 0, bev=.020)
    for y in (-.36, .36): L = math.sqrt(B41_R**2-y*y); box(mc, R, (0, y, h-.27), (2*L, .20, .24), '#6E4A2C', 0, bev=.035)
    for x in (-.36, .36): box(mc, R, (x, 0, h-.075), (.14, .56, .15), w, 1, bev=.02)
    b41_sec(mc, 2.90, 2.985, 7, 55, h-.19, h+.05, '#6E4A2C', 10)
    for d in (7.2, 54.6):
        with put(mc, 0, 0, 0, d): box(mc, R, (3.42, 0, h-.07), (.96, .10, .24), '#6E4A2C', 0, bev=.018)
    x0, x1, y0, y1 = B41_HATCH; [box(mc, R, ((x0+x1)/2, y, h-.075), (x1-x0+.44, .12, .19), '#6E4A2C', 0, bev=.018) for y in (y0-.06, y1+.06)]; [box(mc, R, (x, (y0+y1)/2, h-.075), (.12, y1-y0, .19), '#6E4A2C', 1, bev=.018) for x in (x0-.06, x1+.06)]
    dark = '#3A2A1E'                                                                               # penombra del piano alto oltre i vani
    with tint(mc, dark):
        quad(mc, [(x0-.3, y1+.3, h+.95), (x1+.3, y1+.3, h+.95), (x1+.3, y0-.3, h+.95), (x0-.3, y0-.3, h+.95)], PLASTER, .8)
        for (ax, ay), (bx, by) in (((x0-.02, y0-.02), (x1+.02, y0-.02)), ((x1+.02, y0-.02), (x1+.02, y1+.02)), ((x1+.02, y1+.02), (x0-.02, y1+.02)), ((x0-.02, y1+.02), (x0-.02, y0-.02))): quad(mc, [(bx, by, h+.05), (ax, ay, h+.05), (ax, ay, h+.97), (bx, by, h+.97)], PLASTER, .75); quad(mc, [(ax, ay, h+.05), (bx, by, h+.05), (bx, by, h+.97), (ax, ay, h+.97)], PLASTER, .75)
        sheet(mc, lambda u, v: Vector((*b41_xy(lerp(2.5, 3.98, v), lerp(0, 66, u)), h+1.5)), 12, 2, PLASTER, .9, flip=False); sheet(mc, lambda u, v: Vector((*b41_xy(2.5, lerp(0, 66, u)), lerp(h+.04, h+1.5, v))), 12, 2, PLASTER, .8)
        for d, f in ((0, True), (66, False)): sheet(mc, lambda u, v: Vector((*b41_xy(lerp(2.5, 3.98, u), d), lerp(h+.04, h+1.5, v))), 3, 2, PLASTER, .8, flip=f)
    b41_wall(mc, R, B41_R, h, h+1.5, '#CDBD98', 0, 66)
def b41_rim(mb, R, B, col='#D2C4A6'):
    """Il corso di pietre attorno al taglio, senza il fondo pieno di rim(): sotto il tavolato i vani restano aperti."""
    for a, b in zip(B, B[1:]+B[:1]):
        an = math.atan2(b[1]-a[1], b[0]-a[0]); q = .096
        with put(mb, a[0]+math.sin(an)*q, a[1]-math.cos(an)*q, 0, math.degrees(an)), tint(mb, col): stone_field(mb, R, -.03, math.dist(a, b)+.03, -.30, .02, .16, row=(.3, .32), wd=(.25, .5))
def b41_plinth(mb, R, r, skip, w=.36):
    """Zoccolo basso di pietra al piede del muro tondo: copre lo stacco fra le lastre dritte e la curva. skip = (da, a) in gradi, i vani."""
    n = round(2*math.pi*r/w)
    for i in range(n):
        a, b = 360*i/n, 360*(i+1)/n
        if any(p < (a+b)/2 < q for p, q in skip): continue
        k = r-R.uniform(.095, .115); z = R.uniform(.105, .150); tile(mb, R, [b41_xy(k, a+.12), b41_xy(r+.07, a+.12), b41_xy(r+.07, b-.12), b41_xy(k, b-.12)], R.choice(B41_STONE), S_PAINT[0], z, bev=.022, h=z+.045, gap=.002)
def b41_shell(rm, R, h, holes, doors, lime):
    """Muro tondo coi ritti, le saette curve e la trave ad anello."""
    for g, a0, a1 in (('WallBack', 0, 180), ('WallFront', 180, 360)):
        mb = rm.g[g]; b41_wall(mb, R, B41_R, 0, h, lime, a0, a1, holes)
        b41_bare(mb, R, B41_R, a0, a1, h, 5, lambda a, z: all(abs(a-d) > math.degrees(w/2/B41_R)+(5 if z else 2) for d, w, p, q in holes if z or p < .4) and all(abs(a-d) > 5 for d in B41_POSTS))
        for d in B41_POSTS:
            if a0 < d < a1:
                with on_in(mb, B41_R-.02, d): box(mb, R, (0, -.02, h/2), (.17, .18, h), B41_W, 2, bev=.026); stone_box(mb, R, (0, -.03, .06), (.25, .25, .12), '#B8AA90')
        n = 16
        for i in range(n):
            with on_in(mb, B41_R-.03, lerp(a0, a1, (i+.5)/n), h-.08): box(mb, R, (0, -.01, 0), (math.pi*B41_R/n+.03, .19, .20), tuple_hex(B41_W, .94), 0, bev=.026)
def p_b41_plants(R):
    """Accanto alla porta: vaso di fiori di campo e l'anfora dell'acqua."""
    mb = MB(); plant(mb, R, 0, 0, 0, .95, '#8E6AA8', 1.5); jar(mb, .34, -.02, 0, '#B8653C', .40, .15, .5); return mb
def windmill_base(R):
    rm = Room('windmill_base'); r, h = B41_R, B41_H; b = rm.g['Base']; B = ngon(r, 48); at = ringer(rm, r); lime = '#D8CBB2'; poly_box(rm, B, 4.8); rm.within = r-.3; wb, wf = rm.g['WallBack'], rm.g['WallFront']
    sl = ('#A79C98', '#B8AA94', '#9A92A2', '#C6B596', '#A89A88', '#8E8A9E', '#BBAA8E'); under(b, B, '#7E6248'); fl_slabs(b, R, B, .50, sl, .34, .016, lambda x, y: math.hypot(x, y) > 1.98); rim(rm, R, B, OAK, '#D2C4A6', .24)
    a, c = hx('#B08A5C'), hx('#8E6A46')                                                             # la terra battuta dove il mugnaio gira attorno al palmento
    sheet(b, lambda u, v: Vector((*b41_xy(lerp(1.0, 2.36+.10*math.sin(u*31)+.07*math.sin(u*75), v), 360*u), -.004-.016*max(0, v-.72)/.28+.010*n3((math.cos(6.283*u)*v*3, math.sin(6.283*u)*v*3, 0), 1.6))), 72, 10, PLASTER, lambda u, v: (lambda t, g: tuple(lerp(p, q, t)*g for p, q in zip(a, c)))(min(1, max(0, .5+1.5*n3((math.cos(6.283*u)*v*2.4, math.sin(6.283*u)*v*2.4, 3), 1.))), .92+.25*n3((math.cos(6.283*u)*v*6, math.sin(6.283*u)*v*6, 5), 1.)), lambda u, v: (tri_wave(u*7), v*.8), flip=True)
    holes = [(270, 1.12, 0, 2.12), (127, .62, 1.18, 1.92), (174, .60, 1.10, 1.86)]; b41_shell(rm, R, h, holes, (270,), lime); b41_plinth(b, R, r, ((261, 279),))
    with on_in(wf, r, 270): b41_doorway(wf, R, 1.12, 2.12, '#8A6038', False, .4)
    for d, w, z, H_ in ((127, .62, 1.18, .74), (174, .60, 1.10, .76)):
        with on_in(wb, r, d): b41_window(wb, R, w, H_, z, d == 127, '#6E8E8C')
    b41_ceiling(rm, R); mc = rm.g['Ceiling']
    for d in B41_POSTS:                                                                              # saette curve dai ritti ai travetti
        if d == 15: continue
        with put(mc if d > 180 else wb, 0, 0, 0, d): curve_seg(mc if d > 180 else wb, R, (r-.12, 0, h-1.05), (r-.20, 0, h-.30), (r-1.05, 0, h-.13), (.12, .13), B41_W, 6)
    rm.put(p_b41_stones(R), 0, 0, 0, 0, 'Base', False); rm.put(p_b41_hopper(R), 0, 0, 135, 0, 'Base', False); rm.put(p_b41_duct(R), 0, 0, 135, 0, 'Ceiling', False)
    for i in range(4): rm.col.append((Matrix.Rotation(math.radians(45*i+22.5), 4, 'Z'), [-1.06, -.44, 0], [1.06, .44, 1.9]))
    b41_stair(rm, R)
    # paranco: la corda scende dalla botola, regge un sacco a mezz'aria e torna giu' al verricello
    m = MB(); x, y, z = 1.42, -1.95, 1.86; rope(m, (x, y, h+.9), (x, y, z+.95), ROPE, .017); ring_rod(m, (x, y, z+.905), .045, .011, IRONC, 16, 'y'); tube(m, [(x, y, z+.86), (x, y, z+.76), (x+.055, y, z+.70), (x+.02, y, z+.635), (x-.045, y, z+.665)], .013, .008, IRONC, 9, PLASTER); [tube(m, [(x, y, z+.655), (x+s*.05, y, z+.60), (x+s*.03, y, z+.50)], .008, col=ROPE, n=6, reg=PLASTER) for s in (-1, 1)]; b41_sack(m, R, x, y, z, .23, .62, None, B41_SACKC, '#3E5E92', 30)
    wx, wy = b41_xy(2.92, B41_A0); d_ = Vector((-math.cos(math.radians(B41_A0)), -math.sin(math.radians(B41_A0)), 0)); e = Vector((wx, wy, .92))+d_*.23; rope(m, (1.84, -1.75, h+.9), (1.84, -1.75, h-.22), ROPE, .017); rope(m, (1.84, -1.75, h-.22), tuple(e+Vector((0, 0, .05))), ROPE, .017); rm.put(m, 0, 0, 0, 0, 'Base', False); rm.put(p_b41_winch(R), wx+d_.x*.04, wy+d_.y*.04, B41_A0-90, .92, 'Base', False); rm.col.append((Matrix.Translation((wx, wy, 0)) @ Matrix.Rotation(math.radians(B41_A0), 4, 'Z'), [-.34, -.26, .6], [0, .26, 1.1]))
    rm.put(b41_mat(R, 1.05, .82), 1.52, -1.92, -42, .006, 'Base', False)
    # il sacco sotto lo scivolo e il lavoro in corso davanti al palmento
    m = MB(); b41_sack(m, R, 0, 0, 0, .225, .47, B41_FLOUR, '#C2A070'); rm.put(m, *b41_xy(1.55, 292.5)); rm.put(b41_mat(R, .92, .66, '#BE9C5A'), *b41_xy(1.72, 291), 22, .004, 'Base', False); dust(b, R, *b41_xy(1.78, 294), .030, .75, .55, ground='#A87434', k=260); dust(b, R, *b41_xy(1.6, 262), .004, 1.3, .7, ground='#9E7850', k=240)
    m = MB(); b41_sack(m, R, 0, 0, 0, .205, .44, B41_GRAIN, '#B89866', '#A8432F'); rm.put(m, *b41_xy(1.50, 247)); b41_grains(b, R, *b41_xy(1.75, 246), .55, .45, 150, .006); prop(b, 'bucket', 'b41', lambda m, Q: merge(m, p_bucket(Q, .15, .25)), *b41_xy(1.42, 226), .004, 20); rm.put(p_stool(R, .17, .40, '#96683C'), *b41_xy(1.45, 322), 12)
    # stanza: banco della pesata, desco, cassone, letto, pioli
    at(p_b41_counter(R), 82, .13); at(p_shelf(R, 1.25, 1, .24, .34, HONEY, fill_store), 78, .02, 1.62, 'WallBack', False); m = MB(); [braid(m, R, dx, -.14, 0, q, L, .092) for dx, q, L in ((-.20, '#EFE6D8', .42), (.02, '#D9A24A', .34), (.22, '#D9C2CC', .40))]; at(m, 91, .02, 1.56, 'WallBack', False)
    at(p_b41_table(R), 122, .42); at(p_bench(R, 1.05, .28, .42, '#8A5C34'), 122, .80); at(p_b41_ark(R), 147, .12); at(p_b41_bed(R), 176, .15); prop(b, 'boots', 'b41', lambda m, Q: boots(m, Q, 0, 0, 0, '#6E4430', 0), *b41_xy(2.72, 187), .010, 100)
    at(p_b41_pegs(R), 208, .03, 1.62, 'WallFront', False); at(p_crate(R, .48, .34, None, '#9A6A3E'), 216, .34, rz=6); prop(b, 'hat', 'b41', b41_hat, *b41_xy(r-.36, 215.6), .352, 15); at(p_b41_plants(R), 232, .38, solid=.7); at(p_basket(R, .21, .24, 'straw'), 200, .42)
    # sottoscala e zona dei sacchi in attesa di salire
    m = MB(); b41_sack(m, R, 0, 0, 0, .22, .54, None, B41_SACKC, '#A8432F'); b41_sack(m, R, .44, .08, 0, .21, .50, None, '#BC9C68', '#A8432F'); b41_sack(m, R, .20, -.32, 0, .20, .46, None, '#D0B688'); rm.put(m, *b41_xy(3.50, 303), 33); at(p_barrel(R, .27, .70), 40, .50); m = MB(); b41_sack(m, R, 0, 0, 0, .22, .50, None, B41_SACKC); rm.put(m, *b41_xy(3.42, 52)); at(p_rope_coils(R), 318, .03, 1.42, 'WallFront', False); prop(b, 'coil', 'b41', lambda m, Q: coil(m, Q, 0, 0, 0, .15), *b41_xy(2.62, 344), .012, 40); at(p_straw(R, 'broom'), 294, .04, 1.55, 'WallFront', False)
    with put(b, *b41_xy(1.01, 157.5), 1.62, 157.5+90): rod(b, (0, 0, .235), (0, -.10, .24), .007, IRONC); rod(b, (0, -.095, .24), (0, -.10, .215), .006, IRONC); prop(b, 'bell', 'b41', b41_bell, 0, -.10, 0, 0); tube(b, [(0, -.04, .235), (.02, .10, .50), (.10, .30, .84)], .005, col=ROPE, n=5, reg=PLASTER, k=3)
    for k, q in ((70, .5), (60, 1.)): scatter_straw(b, R, 1.6, 3.0, -2.6, -1.2, k, .012)
    scatter_straw(b, R, -3.0, -2.4, -.6, .7, 40, .012); dust(b, R, .15, 2.55, .010, 1.6, .6, ground='#A79C98', k=200)
    for d, z in ((60, 2.05), (105, 2.05), (195, 2.05), (330, 2.05)): at(p_wall_lantern(R), d, .13, z, 'WallBack' if d < 180 else 'WallFront', False)
    for d, e, l in ((330, 1.8, 4.6), (195, 1.8, 4.6), (105, 1.7, 4.4), (60, 1.5, 4.2)): x, y = b41_xy(r-.85, d); rm.light('omni', (x, y, 1.78), '#FFB968', e, l, True)
    x, y = b41_xy(3.45, 14); ax, ay = b41_xy(3.18, 332); rm.exits += [dict(to='outside', at=[0, 0, r-.12]), dict(to='windmill_top', at=[x, 1.5, -y], arrivo=[round(ax, 2), .05, round(-ay, 2)])]
    rm.info.update(size=[2*r, 2*r, 4.6], spawn=[-.15, .05, 2.95], cam='front', sky=1.5); return rm
# ---------- piano alto
def b41_dome(rm, R, h, top, wood):
    """Cupola di assi su centine curve: meta' dietro in WallBack, davanti in Ceiling."""
    z0 = h+.02; P = lambda a, v: (lambda q: Vector((*b41_xy((B41_R+.06)*math.cos(q)**.92, a), z0+(top-z0)*math.sin(q))))(v*math.pi/2); K = 13; n = 16; pl = ('#9A6E42', '#8C6036', '#A87A4A', '#7E552F', '#94683C')
    for i in range(n):
        a0, a1 = 360*i/n-3.75, 360*(i+1)/n-3.75; g = rm.g['WallBack' if 0 < (a0+a1)/2 < 180 else 'Ceiling']; am = math.radians((a0+a1)/2); t = Vector((-math.sin(am), math.cos(am), 0)); m = (a0+a1)/2
        for j in range(K):
            v0, v1 = .965*j/K, .965*(j+1)/K; A, B_, C_, D = P(a0, v0), P(a1, v0), P(a1, v1+.006), P(a0, v1+.006); N = (B_-A).cross(D-A).normalized()*.030; e = N*(.3*(j % 2)); c, q, o, L, H = R.choice(pl), R.choice(W_PAINT), R.random(), (B_-A).length, (D-A).length; b41_prism(g, [A+N+e, B_+N+e, C_+N+e, D+N+e], [k_+N*.15+e for k_ in (A, B_, C_, D)], c, q)
            with tint(g, c): sheet(g, lambda u, v: A.lerp(B_, u).lerp(D.lerp(C_, u), v)+e, 5, 1, q, 1., lambda u, v: (tri_wave(o+.45*u*L), tri_wave(o*3+.9*v*H)), flip=True)   # faccia interna suddivisa: la luce non macchia gli angoli
        for k in range(7): p, q = P(a0, .96*k/7), P(a0, .96*(k+1)/7); d = (q-p)*.03; c = Vector((*b41_xy(1, a0), 0))*-.07; seg(g, R, p-d+c, q+d+c, (.11, .17), wood, .018)
        for v in (.24, .50, .74): p, q = P(a0, v), P(a1, v); c = Vector((*b41_xy(1, m), 0))*-.035-Vector((0, 0, .03)); seg(g, R, p+c, q+c, (.085, .085), tuple_hex(wood, .92), .014)
    g = rm.g['WallBack']; turn(g, [(0, top-.26, .7), (.30, top-.26, .8), (.33, top-.22, 1), (.33, top-.06, 1), (.0, top-.04, .8)], tuple_hex(wood, .9), reg=W_PAINT[2 % len(W_PAINT)], n=20); return P
def p_b41_windshaft(R, zs=3.27, y0=-3.78):
    """Asse delle pale, ruota grande coi denti verso il rocchetto, testa dell'albero verticale, travi che li portano. Origine al centro del pavimento."""
    mb = MB(); w = '#74502F'; W = tuple_hex(w, .92)
    b41_shaft(mb, (0, y0, zs), (0, .72, zs), .175, '#5E4028', (.10, .30, .55, .92), 20); b41_shaft(mb, (0, .70, zs), (0, 1.02, zs), .085, '#54525A', (), 16)
    with put(mb, 0, -.51, zs, 0, -90): b41_wheel(mb, R, .90, 1.15, -.09, .09, '#8E5C36', 16, 8, .30, .135, .10); b41_teeth(mb, R, 40, 90, 1.13, .135, -.115, .214, .092, face=True, tip=.66); [box(mb, R, (*b41_xy(.255, 45*i+22.5), .16), (.10, .055, .20), '#B0814E', 0, Matrix.Rotation(math.radians(45*i+22.5), 4, 'Z'), .008) for i in range(8)]
    z = zs-1.12; b41_lantern(mb, 12, 105, .336, z-.17, z+.17, .034, .050); b41_shaft(mb, (0, 0, -.55), (0, 0, z+.20), .15, '#6E4A2C', (.30, .62), 18); b41_shaft(mb, (0, 0, z+.18), (0, 0, z+.42), .055, '#54525A', (), 12); b41_ropes(mb, (0, 0, .92), .15, 4); turn(mb, [(.155, 0, .6), (.29, 0, .8), (.29, .055, 1), (.27, .075, 1), (.165, .080, .8)], '#8A5C36', reg=W_PAINT[1], n=22)
    zb = z+.44; Lx = 3.95; box(mb, R, (0, 0, zb), (2*Lx, .23, .25), w, 0, bev=.035); turn(mb, [(.055, zb-.16, .7), (.10, zb-.155, 1), (.10, zb-.125, 1), (.055, zb-.12, .8)], '#A9793C', reg=PLASTER, n=18)                      # trave del ponte
    zt = zs-.085-.05-.13; box(mb, R, (0, .88, zt), (7.58, .25, .26), w, 0, bev=.035); [box(mb, R, (s*.145, .88, zs-.06), (.12, .23, .22), '#5E4028', 2, bev=.016) for s in (-1, 1)]; box(mb, R, (0, .88, zs+.105), (.44, .21, .07), '#5E4028', 0, bev=.014); [rod(mb, (s*.17, .88, zs-.40), (s*.17, .88, zs+.175), .014, IRONC, n=7) for s in (-1, 1)]; turn_y_at(mb, (0, .88, zs), .112, .16, '#A9793C')
    zf = zs-.175-.05-.13; box(mb, R, (0, -3.12, zf), (4.64, .26, .26), w, 0, bev=.035); [box(mb, R, (s*.24, -3.12, zs-.10), (.14, .24, .34), '#5E4028', 2, bev=.016) for s in (-1, 1)]; box(mb, R, (0, -3.12, zs-.20), (.36, .24, .06), '#A9793C', 0, bev=.010); box(mb, R, (0, -3.12, zs+.215), (.70, .22, .075), '#5E4028', 0, bev=.014)
    for s in (-1, 1): box(mb, R, (s*1.52, -1.12, zf+.0), (.19, 4.2, .22), W, 1, bev=.030)
    xo = -2.62; box(mb, R, (xo, -.60, zf), (.15, 2.72, .22), W, 1, bev=.025); box(mb, R, (xo, -1.87, zf-.18), (.16, .17, .15), W, 0, bev=.012)   # ballatoio dove si sale a ungere i denti
    for i in range(6): box(mb, R, (-2.07, -.42+.205*i, zf+.131), (1.34+.05*(i % 3), .197, .042), ('#A87848', '#96683C', '#B08050')[i % 3], 0, bev=.010)
    merge(mb, p_bucket(R, .11, .19), -1.72, .36, zf+.152); b41_lying(mb, R, -2.25, .28, zf+.150, 70, .46, .30, .16)
    for s in (-1, 1):                                                                                # telaio della bocca nel tetto
        box(mb, R, (s*.33, -3.62, zs), (.13, .14, .80), '#5E4028', 2, bev=.02); box(mb, R, (0, -3.62, zs+s*.33), (.78, .14, .13), '#5E4028', 0, bev=.02)
    p1, p2 = Vector((.66, -.64, zs-.27)), Vector((1.44, -.92, zf+.14)); tube(mb, [p1, p1.lerp(p2, .5)-Vector((0, 0, .05)), p2], .017, col=ROPE, n=7, reg=PLASTER); lash(mb, (.62, -.51, zs-.257), .085, (.92, 0, -.38), 4, .015); lash(mb, (1.52, -.92, zf), .155, (0, 1, 0), 5, .015)            # il fermo: una razza legata alla trave finche' il vento non serve
    return mb
def b41_mortar(mb, x0, x1, z0, z1): b41_prism(mb, [(x0, -.030, z0), (x1, -.030, z0), (x1, .036, z0), (x0, .036, z0)], [(x0, -.030, z1), (x1, -.030, z1), (x1, .036, z1), (x0, .036, z1)], '#A89A80', PLASTER)
def p_b41_bins(R):
    """Tre casse del grano in muratura lungo il muro tondo, su pilastri: farro, frumento, orzo. Quella verso la porta ha la saracinesca e la doccia che porta al condotto."""
    mb = MB(); rf, rb = 2.93, 3.88; A = (92, 109.5, 127, 144.5); zb, zt = .50, .96; st = ('#E0D6C0', '#D2C7B0', '#E8DECA', '#C8BCA6')
    for i in range(3):
        a0, a1 = A[i], A[i+1]; m = (a0+a1)/2; ap = rf*math.cos(math.radians((a1-a0)/2)); L = 2*rf*math.sin(math.radians((a1-a0)/2))
        with put(mb, *b41_xy(ap, m), 0, m-90):
            with put(mb, -L/2, 0, 0), tint(mb, st[i]): [(stone_field(mb, R, *q, zb+.07, zt, .075, y=.0, row=(.17, .22), wd=wd), b41_mortar(mb, *q, zb+.07, zt)) for q, wd in ((((0, L/2-.22), (.13, .16)), ((L/2+.22, L), (.13, .16))) if i == 2 else (((0, L), (.24, .42)),))]
            box(mb, R, (0, -.03, zb), (L+.04, .17, .16), '#74502F', 0, bev=.025); box(mb, R, (0, .035, zt+.02), (L+.02, .17, .05), '#A87848', 0, bev=.012); box(mb, R, (0, .055, (zb+zt)/2), (L, .035, zt-zb), '#8A5E38', 0, bev=.004) if i != 2 else [box(mb, R, (s*(L/4+.085), .055, (zb+zt)/2), (L/2-.17, .035, zt-zb), '#8A5E38', 0, bev=.004) for s in (-1, 1)]
            if i == 2:
                [box(mb, R, (s*.19, -.095, zb+.24), (.055, .05, .56), '#6E4828', 2, bev=.010) for s in (-1, 1)]; box(mb, R, (0, -.085, zb+.33), (.33, .026, .30), '#A87848', 2, bev=.006); box(mb, R, (0, -.115, zb+.53), (.06, .05, .19), '#6E4828', 2, bev=.010); rod(mb, (-.10, -.12, zb+.60), (.10, -.12, zb+.60), .015, '#C08A4E', reg=W_PAINT[1])
        for a, e in ((a0, 1), (a1, -1)):
            if e < 0 and i < 2: continue
            for k, z in enumerate((.02, .20)):
                with put(mb, *b41_xy(rf, a), z, a-90), tint(mb, st[(i+k) % 4]): stone(mb, R, -.17, 0, .34, .20 if k else .18, .13, y=.03)
                b41_sec(mb, rf+.02, rb, a-3.0, a+3.0, z, z+.18, st[(i+k+1) % 4], 1, PLASTER)
            b41_sec(mb, rf+.01, rb, a-.55, a+.55, zb, zt+.13, '#96683C', 1)
        if i != 1:                                                                                    # fianchi in vista: muratura anche di lato
            a, t = (a0, -1) if i == 0 else (a1, 1); q = math.radians(a)
            e = a+3.1*t; b41_sec(mb, rf+.035, rb, min(a, e), max(a, e), 0, zt, '#A89A80', 1, PLASTER); b41_sec(mb, rf-.045, rb, min(a, e+.5*t), max(a, e+.5*t), zt, zt+.050, '#A87848', 1)       # spalla piena da terra al bordo, col suo cappello di legno
            with put(mb, *b41_xy(rb if t > 0 else rf+.01, e), 0, e+(180 if t > 0 else 0)), tint(mb, st[i]): stone_field(mb, R, 0, rb-rf-.02, .02, zt-.005, .055, y=.0, row=(.17, .22), wd=(.22, .36))
            with put(mb, *b41_xy(rf+.035, a+1.6*t), 0, a+1.6*t-90), tint(mb, st[(i+1) % 4]): [stone(mb, R, -.088, .40+.186*j, .176, .184, .075) for j in range(3)]
        b41_sec(mb, rf+.02, rb, a0, a1, zb-.05, zb, '#74502F', 4, shade=(.4, 1.)); fill, c0, c1 = ((.62, '#B8743A', '#D99A58'), (.86, '#DDA030', '#FFD468'), (.80, '#D8BE84', '#F2E2B0'))[i]
        g = lambda u, v, a0=a0, a1=a1, fill=fill, i=i: (lambda a, q: Vector((*b41_xy(q, a), fill+.15*v*math.sin(math.pi*u)**.7-(.18*math.exp(-((u-.5)**2*22+v*v*7)) if i == 2 else .10*math.exp(-((u-.3)**2*18+(v-.2)**2*14)))+.008*n3((u*17, v*17, i), 1.))))(lerp(a0+.6, a1-.6, u), lerp(rf+.06, rb-.01, v)); b41_heap(mb, g, 24, 14, c0, c1, True)
    m = (A[2]+A[3])/2
    with put(mb, 0, 0, 0, m):                                                                       # doccia dalla saracinesca alla bocca nel pavimento
        P = lambda s, y, q: (lerp(2.90, 1.90, s), y, lerp(.545, .16, s)+q); b41_prism(mb, [P(0, -.14, -.02), P(1, -.10, -.02), P(1, .10, -.02), P(0, .14, -.02)], [P(0, -.14, 0), P(1, -.10, 0), P(1, .10, 0), P(0, .14, 0)], '#B0814E')
        [b41_prism(mb, [P(0, s*.14, -.02), P(1, s*.10, -.02), P(1, s*.122, -.02), P(0, s*.162, -.02)], [P(0, s*.14, .13), P(1, s*.10, .10), P(1, s*.122, .10), P(0, s*.162, .13)], '#94663A') for s in (-1, 1)]; b41_heap(mb, lambda u, v: Vector(P(u, (v-.5)*lerp(.27, .19, u), .004+.035*(1-(2*v-1)**2))), 14, 6, '#D8BE84', '#F2E2B0', True)
        for x, zz in ((2.52, .36),): [seg(mb, R, (x+s*.03, s*.20, 0), (x, s*.13, zz), (.05, .05), '#6E4828', .010) for s in (-1, 1)]; box(mb, R, (x, 0, zz-.01), (.06, .32, .05), '#6E4828', 1, bev=.010)
        x = 1.84; [box(mb, R, (x+s*.17, 0, .085), (.04, .38, .17), '#8A5C36', 1, bev=.010) for s in (-1, 1)]; [box(mb, R, (x, s*.17, .085), (.30, .04, .17), '#8A5C36', 0, bev=.010) for s in (-1, 1)]; b41_heap(mb, lambda u, v: Vector((x+.30*(u-.5), .30*(v-.5), .115-.075*math.exp(-((u-.5)**2+(v-.5)**2)*14))), 10, 10, '#D8BE84', '#F2E2B0')
    return mb
def b41_topstair(rm, R):
    """Il vano della scala visto dall'alto: gradini che scendono nella penombra, travi di bordo e ringhiera."""
    b = rm.g['Base']; a = lambda s: B41_A0+B41_DA*s; h = B41_H; r0 = 2.98
    for i in range(6, B41_N): z = .2*(i+1)-h; (z < -.01) and (b41_sec(b, r0, B41_R+.03, a(i)-.7, a(i+1)+.1, z-.05, z, ('#A87848', '#9A6A3E', '#B08050')[i % 3], 2, shade=(.5, max(.35, 1+z*.45))), b41_sec(b, r0+.02, B41_R+.03, a(i)+.05, a(i)+.55, z-.2, z-.05, '#6E4828', 1, shade=(.35, .6)))
    with tint(b, '#4A3626'): sheet(b, lambda u, v: Vector((*b41_xy(B41_R, lerp(4, 58, u)), lerp(-2.1, .02, v))), 14, 8, PLASTER, lambda u, v: .25+.6*v*v, flip=True); sheet(b, lambda u, v: Vector((*b41_xy(2.72, lerp(4, 58, u)), lerp(-2.1, -.28, v))), 14, 6, PLASTER, lambda u, v: .16+.35*v); sheet(b, lambda u, v: Vector((*b41_xy(lerp(2.6, 3.95, v), lerp(4, 58, u)), -2.05)), 14, 3, PLASTER, .22, flip=True); [sheet(b, lambda u, v, d=d: Vector((*b41_xy(lerp(2.7, 3.95, u), d), lerp(-2.1, -.04, v))), 3, 6, PLASTER, lambda u, v: .16+.4*v, flip=f) for d, f in ((8.2, True), (56, False))]
    b41_sec(b, 2.89, 2.985, 7, 55, -.26, .030, '#6E4A2C', 10)
    for d in (7.4, 54.6):
        with put(b, 0, 0, 0, d): box(b, R, (3.42, 0, -.11), (.95, .11, .275), '#6E4A2C', 0, bev=.016)
    P = lambda d, z, r=2.90: Vector((*b41_xy(r, d), z)); [tube(b, [P(lerp(7.5, 49.5, i/8), z) for i in range(9)], q, col='#8A5C34', n=9, wob=.05, k=2) for z, q in ((.94, .034), (.50, .024))]; [tube(b, [P(7.4, z), P(7.4, z, 3.84)], q, col='#8A5C34', n=9, wob=.05) for z, q in ((.94, .034), (.50, .024))]
    for d, r in ((7.4, 2.90), (21.5, 2.90), (35.5, 2.90), (49.5, 2.90), (7.4, 3.80)):
        with put(b, *b41_xy(r, d), 0, d): box(b, R, (0, 0, .51), (.10, .10, 1.06), B41_W, 2, bev=.016); soft(b, (0, 0, 1.03), (.12, .12, .08), '#8A5C34', 2.4, 0, 10, 7)
    for i in range(11): d = lerp(9.5, 47.5, i/10); x, y = b41_xy(3.40, d); rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(d), 4, 'Z'), [-.52, -.13, 0], [.52, .13, 1.0]))
def p_b41_hoist(R):
    """Il paranco: trave, bozzello doppio, le due cime che passano dalla botola; cornice rialzata e coperchio aperto, legato alla trave."""
    mb = MB(); x0, x1, y0, y1 = B41_HATCH; xc, yc = (x0+x1)/2, (y0+y1)/2; w = '#74502F'; zb = 2.56; Y = -1.87; L = math.sqrt(3.96**2-Y*Y); box(mb, R, (0, Y, zb), (2*L, .19, .22), w, 0, bev=.03)
    for s in (-1, 1): box(mb, R, (xc, yc+s*(y1-y0+.10)/2, .015), (x1-x0+.20, .10, .17), '#6E4A2C', 0, bev=.016); box(mb, R, (xc+s*(x1-x0+.10)/2, yc, .015), (.10, y1-y0, .17), '#6E4A2C', 1, bev=.016)
    with tint(mb, '#33231A'):
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): sheet(mb, lambda u, v: Vector((lerp(ax, bx, u), lerp(ay, by, u), lerp(-2.0, .0, v))), 3, 6, PLASTER, lambda u, v: .12+.7*v**2, flip=False); sheet(mb, lambda u, v: Vector((lerp(ax, bx, u), lerp(ay, by, u), lerp(-2.0, .0, v))), 3, 6, PLASTER, lambda u, v: .12+.7*v**2, flip=True)
        quad(mb, [(x0, y0, -2.), (x1, y0, -2.), (x1, y1, -2.), (x0, y1, -2.)], PLASTER, .10)
    b41_sack(mb, R, 1.42, -1.95, -1.54, .23, .62, None, tuple_hex(B41_SACKC, .5), '#2A3E60', 30); tube(mb, [(1.42, -1.95, -.54), (1.42, -1.95, -.64), (1.475, -1.95, -.70), (1.44, -1.95, -.765), (1.375, -1.95, -.735)], .013, .008, IRONC, 9, PLASTER); [tube(mb, [(1.42, -1.95, -.745), (1.42+s*.05, -1.95, -.80), (1.42+s*.03, -1.95, -.90)], .008, col=ROPE, n=6, reg=PLASTER) for s in (-1, 1)]   # lo stesso sacco che si vede dal piano terra
    with put(mb, xc, y0-.10, .10, 180, 99):                                                           # coperchio ribaltato verso il muro
        W = x1-x0+.02; [box(mb, R, (-W/2+W*(i+.5)/4, .42, 0), (W/4-.006, .84, .045), ('#9A6C40', '#8C5F36', '#A6784A', '#94663A')[i], 1, bev=.010) for i in range(4)]; [box(mb, R, (0, y, s*.037), (W-.10, .10, .028), '#74502F', 0, bev=.008) for y in (.16, .68) for s in (-1, 1)]; ring_rod(mb, (0, .60, -.065), .055, .010, IRONC, 16)
    xa, xb = 1.42, 1.84; xm = (xa+xb)/2; tube(mb, [(xm+.02, Y-.115, zb-.02), (xm+.02, Y-.05, zb+.135), (xm+.02, Y+.10, zb+.10), (xm+.02, Y+.105, zb-.08), (xm, Y, zb-.17), (xm+.02, Y-.10, zb-.10), (xm+.02, Y-.115, zb-.02)], .014, col=ROPE, n=7, reg=PLASTER); ring_rod(mb, (xm, Y, zb-.20), .045, .011, IRONC, 16, 'y')
    zc = zb-.46; q = .21
    for s in (-1, 1): b41_hull(mb, [(xm+x, Y+s*.075+e, z) for e in (-.014, .014) for x, z in ((-.10, zc+.23), (.10, zc+.23), (.17, zc+.02), (.10, zc-.19), (-.10, zc-.19), (-.17, zc+.02))], ((0, 1, 2, 3, 4, 5), (6, 7, 8, 9, 10, 11), (0, 1, 7, 6), (1, 2, 8, 7), (2, 3, 9, 8), (3, 4, 10, 9), (4, 5, 11, 10), (5, 0, 6, 11)), '#9A6C40')
    with put(mb, xm, Y, zc, 0, 90): turn(mb, [(0, -.055, .7), (q, -.055, .9), (q, -.045, 1), (q-.03, -.015, .8), (q-.03, .015, .8), (q, .045, 1), (q, .055, .9), (0, .055, .7)], '#B0814E', reg=W_PAINT[1], n=26)
    rod(mb, (xm, Y-.11, zc), (xm, Y+.11, zc), .020, IRONC); box(mb, R, (xm, Y, zc+.215), (.17, .17, .05), '#6E4828', 0, bev=.010); ra = (q-.012)
    rope(mb, (xm-ra, Y, zc), (xa, -1.95, -.52), ROPE, .017); rope(mb, (xm+ra, Y, zc), (xb, -1.75, -1.98), ROPE, .017); tube(mb, [(xm+ra*math.cos(t), Y, zc+ra*math.sin(t)) for t in (math.pi*i/12 for i in range(13))], .020, col=ROPE, n=8, reg=PLASTER, k=1); return mb
def b41_cogs(m, Q):
    """I denti consumati, in fila dal piu' vecchio: melo, corniolo, sorbo. Il mugnaio li tiene per ricordare quale legno dura."""
    box(m, Q, (0, 0, .012), (.46, .085, .024), '#6E4828', 0, bev=.006)
    for i, (c, k, t) in enumerate((('#A87040', .55, .010), ('#C08A4E', .70, -.012), ('#8E5230', .80, .008), ('#D2A060', .92, -.004), ('#C9945A', 1.0, 0.))):
        with put(m, -.176+.088*i, 0, .024): b41_prism(m, [(-.026, -.030, 0), (.026, -.030, 0), (.026, .030, 0), (-.026, .030, 0)], [(-.024, -.030, .060), (.024, -.030, .060), (.024, .030, .060), (-.024, .030, .060)], c); b41_prism(m, [(-.024, -.027, .060), (.024, -.027, .060), (.024, .027, .060), (-.024, .027, .060)], [(-.020*k+t, -.026, .060+.075*k), (.016*k+t, -.026, .060+.082*k), (.016*k+t, .026, .060+.080*k), (-.020*k+t, .026, .060+.070*k)], tuple_hex(c, 1.12))
def p_b41_bench(R):
    """Banco dove si rifanno i denti: ceppo che serve da morsa, un dente a meta', trucioli, il cero col quale si ungono."""
    mb = p_table(R, 1.15, .52, .76, '#8E6038', 'square', True); z = .762; box(mb, R, (.34, -.08, z+.055), (.30, .17, .11), '#6E4828', 0, bev=.014); b41_prism(mb, [(.31, -.115, z+.10), (.37, -.115, z+.10), (.37, -.045, z+.10), (.31, -.045, z+.10)], [(.318, -.110, z+.21), (.365, -.110, z+.20), (.365, -.05, z+.20), (.318, -.05, z+.21)], '#C9945A'); curls(mb, R, .28, -.18, z, .24, 14); curls(mb, R, .05, -.44, 0, .5, 16)
    prop(mb, 'keepsake', 'b41_cogs', b41_cogs, -.24, .13, z, 4); prop(mb, 'mallet', '0', lambda m, Q: mallet(m, Q, 0, 0, 0, 0), .05, -.12, z, 28); prop(mb, 'chisel', '0', lambda m, Q: chisel(m, Q, 0, 0, 0, 0), -.10, -.17, z, -12); stub(mb, R, -.44, -.10, z, .10); [b41_prism(mb, [(x-.03, y-.035, q), (x+.03, y-.035, q), (x+.03, y+.035, q), (x-.03, y+.035, q)], [(x-.03, y-.035, q+.17), (x+.03, y-.035, q+.17), (x+.03, y+.035, q+.17), (x-.03, y+.035, q+.17)], c) for x, y, q, c in ((-.38, .02, .17, '#C08A4E'), (-.29, .05, .17, '#B47E44'), (-.33, -.06, .17, '#CC9A5E'), (-.20, 0, .17, '#C08A4E'))]; return mb
def b41_vane(m, Q):
    """Il segnavento da banco: quattro mezzi gusci di noce che girano, un ago su un quarto di cerchio. Se l'ago passa la tacca rossa, si lega la ruota."""
    box(m, Q, (0, 0, .012), (.15, .11, .024), '#6E4828', 0, bev=.006); rod(m, (0, .01, .02), (0, .01, .22), .006, BRASS, n=8); turn(m, [(0, .215, .8), (.012, .218, 1), (.012, .230, 1), (0, .236, 1)], BRASS, (0, .01, 0), PLASTER, 12)
    for i in range(4): a = 1.571*i+.4; c = Vector((.085*math.cos(a), .01+.085*math.sin(a), .226)); rod(m, (0, .01, .226), c, .003, BRASS, n=5); t = Vector((-math.sin(a), math.cos(a), 0)); soft(m, tuple(c-Vector((0, 0, .018))+t*.006), (.036, .036, .036), '#A9743F', 2, .10, 10, 7); soft(m, tuple(c-Vector((0, 0, .014))-t*.007), (.028, .028, .028), '#4A2E1C', 2, 0, 9, 6)
    P = [(.07*math.cos(t), -.034, .030+.07*math.sin(t)) for t in (math.pi*i/10 for i in range(11))]; tube(m, P, .004, col=BRASS, n=5, k=1, reg=PLASTER); [rod(m, (.062*math.cos(t), -.034, .030+.062*math.sin(t)), (.078*math.cos(t), -.034, .030+.078*math.sin(t)), .0026, '#C4402E' if j == 4 else '#54525A', n=5) for j, t in enumerate((.4, .9, 1.4, 1.9, 2.5))]; rod(m, (0, -.036, .030), (.030, -.036, .086), .0034, '#C4402E', .001, 6)
def b41_chest(m, Q):
    """La cassetta nascosta: la prima spiga del campo, legata con un filo rosso, in un letto di grano."""
    c = '#7A4E30'; box(m, Q, (0, 0, .085), (.36, .23, .17), c, 0, bev=.010); [box(m, Q, (x, 0, .087), (.030, .238, .180), IRONC, 1, bev=.004) for x in (-.13, .13)]
    with put(m, 0, .115, .172, 0, 38): box(m, Q, (0, -.115, .030), (.37, .235, .055), '#8A5A38', 0, bev=.012); [box(m, Q, (x, -.115, .031), (.030, .243, .060), IRONC, 1, bev=.004) for x in (-.13, .13)]
    b41_heap(m, lambda u, v: Vector((.32*(u-.5), .19*(v-.5), .172+.022*math.sin(math.pi*u)*math.sin(math.pi*v)+.004*n3((u*14, v*9, 1), 1.))), 12, 8, '#DDA030', '#FFD468'); rod(m, (-.12, -.03, .20), (.02, -.02, .205), .003, '#D9B45E', n=5)
    for i in range(16): t = i/16; s = (-1)**i; p = Vector((.02+.10*t, -.02+s*.007, .205+.004*(i % 3))); soft(m, tuple(p), (.019, .009, .009), '#EFC25A', 2, 0, 6, 4); (i % 2) and rod(m, p, p+Vector((.045, s*.018, .012)), .0009, '#E8CC78', .0004, 3)
    ring_rod(m, (-.045, -.026, .203), .008, .0035, '#C4402E', 10, 'x'); box(m, Q, (0, -.122, .115), (.045, .016, .055), BRASS, 2, bev=.004)
def windmill_top(R):
    rm = Room('windmill_top'); r, h, zt = B41_R, 2.10, 5.0; b = rm.g['Base']; B = ngon(r, 48); at = ringer(rm, r); lime = '#D4C8B0'; poly_box(rm, B, 3.4); rm.within = r-.3; wb, wf = rm.g['WallBack'], rm.g['WallFront']; pl = ('#B48450', '#A67644', '#C0925C', '#9A6C3E', '#AE7E4C')
    b41_boards(R, .20, (1.3, 2.4), lambda P: tile(b, R, P, R.choice(pl), W_PAINT, 0, bev=.010, gap=.003, wood=True, var=.16)); b41_rim(b, R, B)
    for x0, x1, y0, y1 in ((-r, 1.14, -r, r), (2.1, r, -r, .34), (1.14, 2.1, -r, -2.34)): under(b, clip(rect_poly(x0, x1, y0, y1), B), '#3A2A20', -.032)   # sottofondo scuro, aperto sui due vani
    arc = lambda d0, d1: [b41_xy(2.92, lerp(d0, d1, i/6)) for i in range(7)]
    for P in ([(2.1, .34)]+arc(6.8, 44), [(1.14, -1.36), (2.1, -1.36)]+arc(44, 55.5)+[(1.14, 2.41)], [(1.14, 2.41), (1.65, 2.41), b41_xy(3.87, 55.6), b41_xy(3.87, 64), (1.14, 3.70)]): under(b, P, '#3A2A20', -.032)
    holes = [(168, 1.02, 0, 1.98), (77, .52, .98, 1.62), (303, .56, .96, 1.62), (213, .78, .20, .82)]; b41_shell(rm, R, h, holes, (168,), lime)
    with on_in(wb, r, 168): b41_doorway(wb, R, 1.02, 1.98, '#9A6E42', True, 1.7)
    for d, w, z, H_ in ((77, .52, .98, .64), (303, .56, .96, .66)):
        mb = wb if d < 180 else wf
        with on_in(mb, r, d): b41_window(mb, R, w, H_, z)
    b41_dome(rm, R, h, zt, '#74502F')
    rm.put(p_b41_windshaft(R), 0, 0, 0, 0, 'Base', False); rm.box((-.29, -.29, 0), (.29, .29, 1.9)); b41_topstair(rm, R)
    rm.put(p_b41_bins(R), 0, 0, 0, 0, 'Base', False)
    for d in (96.4, 105.1, 113.9, 122.6, 131.4, 140.1): x, y = b41_xy(3.40, d); rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(d), 4, 'Z'), [-.50, -.27, 0], [.50, .27, 1.0]))
    rm.col.append((Matrix.Rotation(math.radians(135.75), 4, 'Z'), [1.64, -.21, 0], [2.92, .21, .60]))
    m = MB(); [b41_lying(m, R, *b41_xy(3.36, d), z, d+q, .56, .36, .22, band=k) for d, z, q, k in ((97.6, 0, 4, None), (103.6, 0, -5, '#3E5E92'), (100.6, .20, 6, None), (115.2, 0, -4, '#A8432F'), (121.4, 0, 5, None))]; rm.put(m, 0, 0, 0, 0, 'Base', False)
    rm.put(p_b41_hoist(R), 0, 0, 0, 0, 'Base', False); x0, x1, y0, y1 = B41_HATCH; rm.box((x0-.08, y0-.18, 0), (x1+.08, y1+.08, .95))
    m = MB(); [b41_lying(m, R, *p, band=k) for *p, k in ((-.24, -.24, 0, 84, '#3E5E92'), (.20, -.26, 0, 95, '#3E5E92'), (-.03, -.25, .235, 88, '#A8432F'))]; at(m, 333, .16); b41_grains(b, R, *b41_xy(2.45, 112), .8, .35, 220, .004); b41_grains(b, R, *b41_xy(1.75, 143), .3, .3, 90, .004)
    at(p_b41_bench(R), 262, .36, rz=0); rm.put(p_stool(R, .17, .42, '#96683C'), *b41_xy(2.72, 258), 20)
    with on_in(wf, r, 213):                                                                          # nicchia dietro l'asse smossa
        with put(wf, 0, 0, .20): b41_reveal(wf, .78, .62, .30, '#CDBD98')
        with put(wf, 0, .30, .20), tint(wf, '#8E7A5C'): quad(wf, [(-.39, 0, 0), (.39, 0, 0), (.39, 0, .62), (-.39, 0, .62)], PLASTER, .6)
        box(wf, R, (0, .0, .86), (1.02, .16, .11), B41_W, 0, bev=.02); prop(wf, 'keepsake', 'b41_chest', b41_chest, -.12, .14, .202, 6)
        with put(wf, .47, -.20, .0, 0, -11, 17): [box(wf, R, (-.12+.155*i, 0, .42), (.150, .030, .84), ('#8A6038', '#9A6E42', '#80562F')[i], 2, bev=.007) for i in range(3)]; [box(wf, R, (.03, -.028, z), (.42, .024, .07), '#6E4828', 0, bev=.006) for z in (.20, .66)]
    m = p_ladder(R, 3.10, .42, .52, '#8A5C36'); rm.put(m, -2.735, -.27, -90, 0, 'Base', False); rm.box((-3.30, -.52, 0), (-2.90, -.02, 1.5))       # sale al ballatoio da fuori: lontana dai denti e da chi arriva
    m = MB()                                                                                        # dal paranco alle casse: i sacchi in fila aspettano, e il grano perso segna la strada
    for x, y, a, k in ((1.43, -.72, 86, '#3E5E92'), (1.40, -.02, 94, '#A8432F')): b41_lying(m, R, x, y, 0, a, .64, .38, .24, band=k); rm.box((x-.19, y-.31, 0), (x+.19, y+.31, .24))
    b41_lying(m, R, 1.41, -.38, .225, 92, .60, .36, .22, band='#A8432F'); b41_sack(m, R, 1.36, .54, 0, .20, .46, B41_GRAIN, '#BC9C68', '#3E5E92'); rm.box((1.20, .38, 0), (1.52, .70, .5)); rm.put(m, 0, 0, 0, 0, 'Base', False)
    P = [(1.24, .78), (1.14, 1.22), (.94, 1.60), (.62, 1.94), (.30, 2.18), (-.06, 2.38), (-.40, 2.60)]; [b41_grains(b, R, *p, .34-.03*i, .34-.03*i, 60, .004) for i, p in enumerate(P)]
    def scia(u, v): t = u*(len(P)-1)*.9999; k = int(t); x, y = (lerp(P[k][e], P[k+1][e], t-k) for e in (0, 1)); g = 2*v-1; w = (.17-.09*u)*(1+.45*math.sin(u*17)+.30*math.sin(u*41))*min(1, u*9+.3)*min(1, (1-u)*5+.05); return Vector((x+.83*g*w+.05*math.sin(u*11), y+.55*g*w, .003+.034*(1-g*g)*(1-.6*u)))
    b41_heap(b, scia, 44, 6, '#D09428', '#FFD87A', True)
    m = MB(); pole(m, R, (-.62, -.10, 0), (.62, -.10, 0), .024, '#8A5C36', .08); [bunch(m, R, x, -.10, -.02, c, L, .10) for x, c, L in ((-.44, '#8E9A4E', .46), (-.14, '#D9A84A', .42), (.16, '#C98A3E', .44), (.44, '#E0B85E', .40))]; [rod(m, (s*.55, 0, .02), (s*.55, -.12, .02), .012, IRONC, n=7) for s in (-1, 1)]; at(m, 233, .02, 1.88, 'WallFront', False)
    m = MB(); box(m, R, (0, -.10, 0), (.34, .20, .035), '#8A5F3A', 0, bev=.010); seg(m, R, (0, -.02, -.18), (0, -.17, -.015), (.04, .04), '#6E4828', .008); prop(m, 'instrument', 'b41_vane', b41_vane, 0, -.10, .0175, 0); at(m, 201, .02, 1.22, 'WallFront', False)
    prop(b, 'basket', 'b41_ears', lambda m, Q: merge(m, p_basket(Q, .20, .26, 'straw')), *b41_xy(3.42, 153), .004, 30); at(p_straw(R, 'broom'), 60, .13, 1.55, 'WallBack', False); at(p_rope_coils(R), 318, .03, 1.62, 'WallFront', False); prop(b, 'coil', 'b41', lambda m, Q: coil(m, Q, 0, 0, 0, .15), .55, -2.55, .004, 10); at(p_crate(R, .42, .32, None, '#9A6A3E'), 351, .40, rz=8)
    prop(b, 'scoop', 'b41_grain', lambda m, Q: b41_scoop(m, Q, B41_GRAIN), *b41_xy(2.98, 96), .982, 200); prop(b, 'sack', 'b41', lambda m, Q: b41_sack(m, Q, 0, 0, 0, .19, .44, B41_GRAIN, B41_SACKC, None, 0), *b41_xy(2.66, 90), .004, 0); scatter_straw(b, R, -2.2, 0, -2.6, -1.0, 80, .006); scatter_straw(b, R, .6, 2.6, -1.2, -.6, 50, .006); b41_grains(b, R, .2, 1.1, .9, .6, 200, .004)
    # verso le casse e il paranco: barile, cesta larga del grano da vagliare, stuoia, mucchio caduto da un sacco
    at(p_barrel(R, .24, .62), 84, .36); m = MB(); merge(m, p_basket(R, .30, .24)); turn(m, [(.275, .19, .8), (.17, .255, 1), (0, .315, 1.05)], B41_GRAIN, reg=PLASTER, n=22, wob=.05); at(m, 199, .42); rm.put(b41_mat(R, 1.05, .72, '#C08A56'), *b41_xy(2.38, 108), 18, .006, 'Base', False)
    hx_, hy_ = b41_xy(2.84, 341); b41_heap(b, lambda u, v: (lambda a, q: Vector((hx_+.42*q*math.cos(a), hy_+.36*q*math.sin(a), .003+.21*(1-min(1, q))**1.25+.010*n3((math.cos(a)*q*7, math.sin(a)*q*7, 1), 1.)*(1-min(1, q)))))(6.2832*u, (1-v)*(1+.07*math.sin(18.85*u))), 34, 10, '#D09428', '#FFD87A'); b41_grains(b, R, *b41_xy(2.62, 346), .7, .45, 260, .004)
    for d, z in ((150, 1.86), (60, 1.86), (240, 1.86), (330, 1.86)): at(p_wall_lantern(R), d, .13, z, 'WallBack' if d < 180 else 'WallFront', False)
    for d, e, l in ((60, 1.8, 4.8), (150, 1.7, 4.6), (330, 1.8, 4.8), (240, 1.7, 4.6)): x, y = b41_xy(r-.85, d); rm.light('omni', (x, y, 1.60), '#FFB968', e, l, True)
    x, y = b41_xy(3.45, 50); gx, gy = b41_xy(r-.12, 168); rm.exits += [dict(to='windmill_base', at=[x, 0, -y], arrivo=[.85, .05, -2.62]), dict(to='outside_gallery', at=[gx, 0, -gy])]
    rm.info.update(size=[2*r, 2*r, zt], spawn=[.85, .05, -2.62], cam='front', sky=1.5); return rm
ROOMS.update(windmill_base=windmill_base, windmill_top=windmill_top)
