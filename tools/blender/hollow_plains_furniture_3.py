"""Arredi delle strutture comuni di Hollow Plains (D-055, zero crediti), dai concept assets/art/concept/environments/hollow-plains-interni-9..12.
Eseguito da hollow_plains_interiors.py dopo gli altri arredi: stesse convenzioni (origine al centro a terra, fronte verso -Y, schiena dei
pezzi da parete su y = 0)."""
REDCORD, GOLDC, NAVY, BRONZE, STONEG = '#B0463A', '#D8A840', '#34487A', '#A9793C', '#8A7F72'
def seg(mb, R, p, q, s, col, bev=.02):
    """Trave squadrata tra due punti qualsiasi; s = (larghezza, spessore)."""
    p, q = Vector(p), Vector(q); v = q-p; o = mb.M.copy(); mb.M = o @ Matrix.Translation((p+q)/2) @ v.to_track_quat('X', 'Z').to_matrix().to_4x4(); box(mb, R, (0, 0, 0), (v.length, *s), col, 0, None, bev); mb.M = o
def ring_rod(mb, c, r, t, col=IRONC, n=18, ax='z', reg=None):
    """Anello sottile: cerchi, corde arrotolate, maniglie."""
    P = {'z': lambda a: (r*math.cos(a), r*math.sin(a), 0), 'y': lambda a: (r*math.cos(a), 0, r*math.sin(a)), 'x': lambda a: (0, r*math.cos(a), r*math.sin(a))}[ax]
    p = [Vector(c)+Vector(P(2*math.pi*i/n)) for i in range(n)]; [rod(mb, p[i], p[(i+1) % n], t, col, n=6, reg=reg) for i in range(n)]
def rope(mb, a, b, col, r=.022, turns=9):
    """Corda ritorta tra due punti: due capi a elica."""
    a, b = Vector(a), Vector(b); v = b-a; L = v.length; N = v.orthogonal().normalized(); B = v.normalized().cross(N); m = max(8, int(L*turns))
    for ph in (0, math.pi): tube(mb, [a+v*(i/m)+(N*math.cos(ph+i*1.3)+B*math.sin(ph+i*1.3))*r*.55 for i in range(m+1)], r*.72, col=col, n=6, k=1, reg=PLASTER)
def chain(mb, pts, s=.035, col=IRONC):
    """Catena lungo una spezzata: maglie alternate."""
    P = [Vector(p) for p in pts]; k = 0
    for a, b in zip(P, P[1:]):
        v = b-a; n = max(1, round(v.length/(s*1.5)))
        for i in range(n):
            o = mb.M.copy(); mb.M = o @ Matrix.Translation(a+v*(i+.5)/n) @ v.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.pi/2*(k % 2), 4, 'X') @ Matrix.Diagonal((1.35, .8, 1, 1)); ring_rod(mb, (0, 0, 0), s*.62, s*.17, col, 8); mb.M = o; k += 1
def bell(mb, r=.30, h=.52, col=BRONZE, crack=False, up=False):
    """Campana di bronzo con corona; up = capovolta, bocca in alto e scura dentro."""
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, 0, h if up else 0)) @ (Matrix.Rotation(math.pi, 4, 'X') if up else Matrix())
    turn(mb, [(r*.93, 0, .6), (r, .01, .8), (r*.97, .05*h, 1), (r*.80, .22*h, .9), (r*.68, .5*h, 1), (r*.62, .78*h, 1), (r*.50, .92*h, .95), (r*.22, h, .9), (0, h*1.005, .9)], col, reg=PLASTER, n=22)
    for z in (.10, .16, .74): turn(mb, [(r*lerp(.97, .62, min(1, z*1.35))+.004, z*h-.012, .7), (r*lerp(.97, .62, min(1, z*1.35))+.020, z*h, 1), (r*lerp(.97, .62, min(1, z*1.35))+.004, z*h+.012, .8)], col, reg=PLASTER, n=22)
    [ring_rod(mb, (0, 0, h+.035), .055, .016, col, 10, ax) for ax in 'xy']
    if up: turn(mb, [(r*.93, 0, .5), (r*.72, .22*h, .28), (r*.5, .5*h, .12), (0, .6*h, .1)][::-1], '#5A4630', reg=PLASTER, n=22)
    if crack: tube(mb, [(r*.985*math.cos(a), r*.985*math.sin(a)*1., z*h) for a, z in ((-1.7, .0), (-1.62, .10), (-1.72, .20))]+[(r*.80*math.cos(-1.6), r*.80*math.sin(-1.6), .30*h), (r*.74*math.cos(-1.66), r*.74*math.sin(-1.66), .46*h)], .011, .004, '#3A2C22', 5, PLASTER)
    mb.M = o
def flowers(mb, R, z, k=9, spread=.28, h=.42):
    for i in range(k):
        a, q = R.uniform(0, 6.28), R.uniform(.05, 1)*spread; p = Vector((q*math.cos(a), q*math.sin(a), z+h*R.uniform(.7, 1.1))); tube(mb, [(p.x*.25, p.y*.25, z-.05), (p.x*.6, p.y*.6, lerp(z, p.z, .55)), p], .008, .006, '#5F8A44', 5, PLASTER, 3)
        for j in range(8): t = 2*math.pi*j/8; soft(mb, (p.x+.040*math.cos(t), p.y+.040*math.sin(t), p.z), (.050, .050, .014), '#F6F0E2', 2, 0, 6, 4)
        soft(mb, (p.x, p.y, p.z+.004), (.040, .040, .026), '#E2AE3A', 2, 0, 7, 4)
def hay(mb, R, w, d, h, k=260, col='#D6AC4C'):
    """Mucchio di fieno: cupola morbida con steli che sporgono."""
    top = lambda x, y: h*max(0, 1-(2*x/w)**2)**.7*max(0, 1-(2*y/d)**2)**.7*(1+.35*n3((x, y, 1), 1.8))
    with tint(mb, col, False): sheet(mb, lambda u, v: Vector((w*(u-.5), d*(v-.5), top(w*(u-.5), d*(v-.5)))), 16, 12, THATCH, lambda u, v: .72+.35*top(w*(u-.5), d*(v-.5))/h, lambda u, v: (tri_wave(u*1.6), .1+.8*v))
    for _ in range(k):
        x, y = R.uniform(-.48, .48)*w, R.uniform(-.48, .48)*d; a = R.uniform(0, 6.28); L = R.uniform(.10, .26); z = top(x, y)
        with tint(mb, R.choice((col, '#E6C468', '#BE9238'))): quad(mb, [(x, y, z), (x+.014*math.sin(a), y-.014*math.cos(a), z), (x+L*math.cos(a)+.01, y+L*math.sin(a), z+R.uniform(.0, .12)), (x+L*math.cos(a), y+L*math.sin(a), z+R.uniform(.01, .12))][::R.choice((1, -1))], PLASTER, R.uniform(.8, 1.05))
def sheaf(mb, R, x, y, z=0., s=1., rx=0., ry=0.):
    """Covone di grano in piedi, stretto da un cordone rosso, con le spighe aperte."""
    with put(mb, x, y, z, R.uniform(0, 360), rx, ry, s):
        turn(mb, [(0, 0, .6), (.13, 0, .65), (.105, .16, .85), (.070, .40, 1), (.11, .62, .9), (.17, .80, .85), (0, .84, .6)], '#D2A645', reg=THATCH, n=11); turn(mb, [(.078, .375, .7), (.092, .40, 1), (.078, .425, .8)], REDCORD, reg=PLASTER, n=11)
        for i in range(26): a, q = R.uniform(0, 6.28), R.uniform(.02, .17); e = Vector((q*1.7*math.cos(a), q*1.7*math.sin(a), R.uniform(.92, 1.12))); b_ = Vector((q*math.cos(a), q*math.sin(a), .76)); rod(mb, b_, e, .005, GOLDC, n=4); rod(mb, e, e+(e-b_).normalized()*.10, .018, '#E2BC58', .006, n=5)
def pumpkin(mb, R, x, y, z, s=.17, col='#D6762C'):
    n = 9
    for i in range(n): a = 2*math.pi*i/n; soft(mb, (x+s*.42*math.cos(a), y+s*.42*math.sin(a), z), (s*.95, s*.95, s*1.35), col, 2.2, .0, 8, 6)
    rod(mb, (x, y, z+s*1.25), (x+.02, y, z+s*1.62), .018, '#6E7A3A', .012, 5)
# ---------- granaio
def p_big_scale(R):
    mb = MB(); w = '#6E4A30'; box(mb, R, (0, 0, .06), (1.35, .62, .12), w, 1, bev=.025); box(mb, R, (0, 0, 1.05), (.17, .17, 1.95), w, 2, bev=.025)
    for s_ in (-1, 1): seg(mb, R, (s_*.42, 0, .12), (s_*.07, 0, .62), (.09, .09), w); 
    with put(mb, 0, 0, 1.92, 0, 0, 5): box(mb, R, (0, 0, 0), (1.75, .10, .15), w, 0, bev=.03); [box(mb, R, (s_*.80, 0, 0), (.06, .115, .165), IRONC) for s_ in (-1, 1)]; box(mb, R, (0, 0, 0), (.16, .13, .19), IRONC)
    for s_, dz in ((-1, .07), (1, -.07)):
        z = 1.90+dz; zp = z-1.18
        for k in range(3): a = 2*math.pi*k/3+.5; chain(mb, [(s_*.80, 0, z-.06), (s_*.80+.27*math.cos(a), .27*math.sin(a), zp+.05)], .040)
        turn(mb, [(0, zp-.02, .6), (.27, zp-.02, .7), (.33, zp+.07, 1), (.30, zp+.07, .9), (.26, zp+.015, .7), (0, zp+.012, .75)], '#9A6E46', c=(s_*.80, 0, 0), reg=W_PAINT[1], n=16)
        if s_ < 0:
            with put(mb, s_*.80, 0, zp+.01): sack(mb, R, 0, 0, .52, '#D3BC8E')
    for i, (x, s_) in enumerate(((-.45, .16), (-.18, .13), (.22, .15), (.46, .11), (.60, .08))): turn(mb, [(0, 0, .6), (s_*.55, 0, .7), (s_*.62, s_*.5, 1), (s_*.42, s_*.95, .95), (0, s_, .9)], '#77746E', c=(x, -.21-.03*(i % 2), .12), reg=S_PAINT[0], n=10); ring_rod(mb, (x, -.21-.03*(i % 2), .12+s_*1.15), s_*.22, .010, IRONC, 8, 'y')
    return mb
def solid_wheel(mb, R, x, y, r=.30, col='#7E5434'):
    """Ruota piena di tre tavole con cerchio di ferro, asse lungo Y."""
    with put(mb, x, y, r, 0, 90): turn(mb, [(0, -.045, .8), (r-.02, -.045, .9), (r-.02, .045, .9), (0, .045, .95)], col, reg=W_PAINT[1], n=20); turn(mb, [(r-.03, -.052, .6), (r, -.052, .9), (r, .052, 1), (r-.03, .052, .7)], IRONC, reg=PLASTER, n=20); turn(mb, [(0, -.12, .8), (.07, -.12, 1), (.07, .12, 1), (0, .12, .9)], '#5E4030', reg=W_PAINT[1], n=10)
    for q in (-.11, .11): box(mb, R, (x+q, y, r), (.012, .096, r*1.75), '#4A3020', 2, bev=.003)
def p_harvest_wagon(R):
    mb = MB(); w = '#8E6040'; box(mb, R, (0, 0, .50), (1.75, .86, .08), w, 1)
    for x in (-.55, .55): box(mb, R, (x, 0, .36), (.12, 1.0, .12), '#5E4030', 0); [solid_wheel(mb, R, x, s_*.55, .31) for s_ in (-1, 1)]
    for s_ in (-1, 1):
        for k in range(2): box(mb, R, (0, s_*.43, .64+.17*k), (1.75, .05, .15), w, 1)
        for x in (-.80, 0, .80): box(mb, R, (x, s_*.475, .68), (.08, .06, .46), '#6E4A30', 2)
    for x in (-.86, .86): [box(mb, R, (x, 0, .64+.17*k), (.05, .86, .15), w, 0) for k in range(2)]
    seg(mb, R, (.80, 0, .42), (1.75, 0, .20), (.09, .09), '#6E4A30'); box(mb, R, (1.75, 0, .20), (.07, .52, .07), '#6E4A30')
    for x, y, s_, c in ((-.58, -.16, .19, '#D6762C'), (-.22, .15, .17, '#DE8A34'), (-.60, .22, .15, '#C96426'), (-.20, -.20, .14, '#E09A3E'), (-.40, .0, .15, '#D6762C')): pumpkin(mb, R, x, y, .54+(.17 if (x, y) == (-.40, .0) else 0), s_, c)
    for i in range(20): x, y = R.uniform(.12, .74), R.uniform(-.30, .30); z = .54+.10*R.randrange(3)*max(0, 1-abs(x-.42)*2); soft(mb, (x, y, z), (.17, .17, .15), R.choice(('#EFE4D2', '#E4C6CE', '#C98AA2')), 2, .03, 9, 6); i % 2 or bunch(mb, R, x, y, z+.14, '#7E9A4A', .12, .10)
    return mb
def p_grain_bay(R, w=2.6, d=.95):
    """Tre stalli di assi con covoni in piedi."""
    mb = MB(); c = '#7E5636'
    for i in range(4): x = lerp(-w/2, w/2, i/3); box(mb, R, (x, -d+.06, .58), (.11, .11, 1.16), c, 2); [box(mb, R, (x, -d/2, .18+.26*k), (.05, d, .22), c, 0) for k in range(3)]
    for k in range(2): box(mb, R, (0, -d+.03, .16+.25*k), (w, .05, .21), '#8E6444', 1)
    for i in range(3): [sheaf(mb, R, lerp(-w/2, w/2, (i+.5)/3)+x, y, .02, R.uniform(.95, 1.15), R.uniform(-5, 5), R.uniform(-6, 6)) for x in (-.24, .02, .27) for y in (-.25, -.60)]
    return mb
def p_winnower(R):
    """Vaglio a ventola: tamburo di legno, tramoggia, manovella, scivolo."""
    mb = MB(); w = '#8A5F3C'
    for x in (-.55, .62):
        for y in (-.30, .30): box(mb, R, (x, y, .36), (.09, .09, .72), '#6E4A30', 2)
    for y in (-.30, .30): box(mb, R, (.03, y, .30), (1.2, .06, .09), '#6E4A30', 1)
    r = .46; n = 14
    for i in range(n):
        a = 2*math.pi*i/n
        with put(mb, -.28+r*math.cos(a), 0, .80+r*math.sin(a), 0, 0, 90-math.degrees(a)): box(mb, R, (0, 0, 0), (2*math.pi*r/n+.02, .60, .04), w if i % 2 else '#9A6E48', 0, bev=.006)
    for s_ in (-1, 1):
        with put(mb, -.28, s_*.29, .80, 0, 90): turn(mb, [(0, -.02, .8), (r-.02, -.02, .75), (r-.02, .02, .75), (0, .02, .8)], '#A67A50', reg=W_PAINT[0], n=20); turn(mb, [(r-.05, -.03, .6), (r+.02, -.03, .9), (r+.02, .03, .9), (r-.05, .03, .7)], '#6E4A30', reg=W_PAINT[1], n=20)
        with put(mb, -.28, s_*.315, .80, 0, 90): turn(mb, [(0, -.004*s_, .3), (.16, -.004, .25), (.16, .004, .25), (0, .004*s_, .3)], '#3A2A20', reg=PLASTER, n=14)
    box(mb, R, (.42, 0, .84), (.85, .56, .50), w, 1); box(mb, R, (.42, 0, 1.11), (.92, .62, .05), '#6E4A30', 1)
    for s_, q in ((-1, 0), (1, 0)): seg(mb, R, (.42+s_*.17, 0, 1.12), (.42+s_*.36, 0, 1.46), (.54, .035), '#9A6E48')
    for s_ in (-1, 1): seg(mb, R, (.42, s_*.20, 1.12), (.42, s_*.31, 1.46), (.62, .035), '#9A6E48')
    soft(mb, (.42, 0, 1.22), (.52, .44, .20), '#DDB45A', 3, .05, 14, 6); seg(mb, R, (.80, 0, .66), (1.20, 0, .30), (.46, .04), '#9A6E48'); [soft(mb, (1.22+R.gauss(0, .10), R.gauss(0, .14), 0), (.03, .04, .015), '#D9B45E', 2, 0, 5, 3) for _ in range(60)]
    rod(mb, (-.28, -.30, .80), (-.28, -.44, .80), .022); rod(mb, (-.28, -.43, .80), (-.10, -.43, .98), .018); rod(mb, (-.10, -.42, .98), (-.10, -.60, .98), .026, OAK, reg=W_PAINT[1]); return mb
def p_barn_tools(R, w=2.2):
    """Correggiati, forcone, rastrello e tre vagli di vimini appesi."""
    mb = MB(); box(mb, R, (0, -.04, 1.5), (w, .07, .10), '#6E4A30', 1)
    for i in range(7): rod(mb, (lerp(-w/2+.12, w/2-.12, i/6), -.05, 1.50), (lerp(-w/2+.12, w/2-.12, i/6), -.15, 1.53), .016, HONEY)
    for i, x in enumerate((-.85, -.52, -.18)):
        with put(mb, x*w/2.2, -.13, 1.16, 0, 90): turn(mb, [(0, .04, .7), (.17, .04, .8), (.235, -.03, 1), (.245, -.03, .9), (.255, -.01, 1), (.18, .07, .8), (0, .07, .7)], ('#C99A5A', '#B9854A', '#D0A668')[i], reg=THATCH, n=18); [ring_rod(mb, (0, 0, .034), q, .006, '#8A5F3C', 16) for q in (.06, .12)]
    for x in (.22, .46): x *= w/2.2; rod(mb, (x, -.12, .30), (x+.02, -.12, 1.50), .018, '#9A6E46', reg=W_PAINT[1]); chain(mb, [(x+.02, -.13, 1.50), (x+.07, -.14, 1.42)], .03); rod(mb, (x+.07, -.14, 1.42), (x+.13, -.14, .80), .030, '#7E5434', reg=W_PAINT[1])
    x = .82*w/2.2; rod(mb, (x, -.12, .05), (x, -.12, 1.62), .017, '#A67A50', reg=W_PAINT[1]); [tube(mb, [(x, -.12, 1.50), (x+q*.7, -.12, 1.58), (x+q, -.13, 1.70), (x+q, -.17, 1.88)], .011, .006, IRONC, 6, PLASTER) for q in (-.10, 0, .10)]; return mb
# ---------- cantina del granaio
def p_wicker_cage(R, h=.95, r=.30, fill='#B98A5A'):
    mb = MB(); merge(mb, p_basket(R, r, h, None))
    for z in (.32, .62): turn(mb, [(r*.98, h*z-.03, .7), (r*1.07, h*z, 1), (r*.98, h*z+.03, .8)], '#8A5F3C', reg=THATCH, n=16)
    for i in range(16): a, q = R.uniform(0, 6.28), r*.72*math.sqrt(R.random()); soft(mb, (q*math.cos(a), q*math.sin(a), h-.12), (.13, .10, .10), fill, 2, .06, 8, 5)
    return mb
def p_salt_trough(R):
    """Tronco scavato pieno di sale, con paletta."""
    mb = MB(); L, r = 1.55, .27; n = 12
    f = lambda q: lambda u, v: Vector((L*(u-.5), q*math.cos(math.pi*(1+v)), .52+q*math.sin(math.pi*(1+v))*(1.05 if q == r else .9)))
    with tint(mb, '#8E6240'): sheet(mb, f(r), 6, n, W_PAINT[1], lambda u, v: .75+.25*abs(v-.5)*2, lambda u, v: (.1+.7*u, v))
    with tint(mb, '#A87C54'):
        sheet(mb, f(r-.06), 6, n, W_PAINT[0], .7, lambda u, v: (.1+.7*u, v), flip=True); [quad(mb, [(-L/2, y0, .52), (L/2, y0, .52), (L/2, y0+.06, .52), (-L/2, y0+.06, .52)], W_PAINT[0], 1.) for y0 in (-r, r-.06)]
        for s_ in (-1, 1): P = [(s_*L/2, r*math.cos(math.pi*(1+i/n)), .52+r*1.05*math.sin(math.pi*(1+i/n))) for i in range(n+1)]; mb.add(P, [tuple(range(n+1))[::s_]], [uv(W_PAINT[0], .5+p[1], p[2]) for p in P], [.9]*(n+1), smooth=False)
    soft(mb, (0, 0, .36), (L-.12, .40, .20), '#F3EEE6', 4, .05, 20, 8, dark=.85); [soft(mb, (R.uniform(-.6, .6), R.uniform(-.13, .13), .53), (.09, .07, .05), '#FBF7F0', 2, .1, 7, 4, dark=.85) for _ in range(16)]
    for x in (-.5, .5): [seg(mb, R, (x, 0, .30), (x, s_*.32, 0), (.09, .10), '#6E4A30') for s_ in (-1, 1)]
    seg(mb, R, (.30, -.02, .56), (.62, -.16, .92), (.035, .035), OAK); return mb
def p_milk_bench(R):
    mb = MB()
    with tint(mb, '#D9D0BC'): 
        for x in (-.55, .55):
            with put(mb, x, -.12, 0): stone(mb, R, -.13, 0, .26, .40, .30)
    wedge(mb, R, rect_poly(-.85, .85, -.32, .32), .38, .50, ('#E0D8C6', '#D3C9B4'), course=.2)
    with put(mb, -.38, .02, .50): merge(mb, p_barrel(R, .21, .42)); turn(mb, [(0, .42, .7), (.20, .42, .9), (.20, .455, 1), (0, .46, 1)], '#9A6E46', reg=W_PAINT[1], n=14); soft(mb, (0, 0, .455), (.07, .07, .05), OAK, 2, 0, 8, 5)
    jar(mb, .30, .02, .50, CREAM, .34, .15); soft(mb, (.30, .02, .80), (.27, .27, .10), '#4F6FA8', 3, .04, 14, 6); rod(mb, (.58, -.12, .53), (.80, .10, .55), .013, OAK); bowl(mb, .56, -.14, .50, .07, OAK); return mb
def p_veg_rail(R, w=1.7):
    """Trecce di cipolle, pannocchie e sacchetti azzurri appesi a un'asta."""
    mb = MB(); box(mb, R, (0, -.05, 0), (w, .08, .09), HONEY, 1)
    for i in range(6):
        x = lerp(-w/2+.14, w/2-.14, i/5); rod(mb, (x, -.05, -.01), (x, -.14, .02), .015, IRONC)
        if i in (0,): soft(mb, (x, -.14, -.42), (.20, .16, .34), '#4F6FA8', 2.3, .05, 10, 7); turn(mb, [(.03, -.10, .8), (.055, -.03, 1)], '#4F6FA8', c=(x, -.14, 0), reg=PLASTER, n=8); rod(mb, (x-.03, -.14, -.09), (x+.03, -.14, -.09), .022, REDCORD)
        elif i in (1, 2): braid(mb, R, x, -.13, .0, ('#A8527E', '#D9B06A')[i-1], .62)
        else:
            for k in range(5): a = -.35+.17*k; e = (x+.30*math.sin(a), -.14-.03*(k % 2), -.36*math.cos(a)); rod(mb, (x, -.13, -.02), (x+.13*math.sin(a), -.14, -.14*math.cos(a)), .020, '#D9C48A', .012); rod(mb, (x+.13*math.sin(a), -.14, -.13*math.cos(a)), e, .030, '#E0A93A', .016, 7)
    return mb
def niche_store(mb, R, w, h, kind):
    """Riempie una nicchia con due ripiani: mele, formaggi, vasi con telo azzurro, favi."""
    for z in (.02, h*.44):
        box(mb, R, (0, -.13, z), (w, .26, .035), HONEY, 1, bev=.006); z += .02
        if kind == 'apples': box(mb, R, (0, -.24, z+.04), (w-.06, .025, .08), OAK, 1, bev=.005); [soft(mb, (lerp(-w/2+.09, w/2-.09, i/6)+R.uniform(-.01, .01), y, z+.015*k), (.095, .095, .088), R.choice(('#C23A2A', '#D25A30', '#B8322E', '#DB8A3A')), 2, .03, 8, 5) for i in range(7) for k, y in ((0, -.19), (2, -.11))]
        if kind == 'cheese': [turn(mb, [(0, 0, .7), (.095, 0, .8), (.102, .035, 1), (.095, .075, 1), (0, .078, 1)], R.choice(('#E6B548', '#DB9A3E', '#EAD9A8', '#7E9AB8')), c=(x, -.13, z+.08*k), reg=PLASTER, n=14) for x in (-w/2+.14, 0, w/2-.14) for k in range(R.choice((2, 3)))]
        if kind == 'jars':
            for x in (-w/2+.12, 0, w/2-.12): jar(mb, x, -.13, z, R.choice(('#C98A5A', '#DDC79C', '#B9673F')), .20, .075); soft(mb, (x, -.13, z+.175), (.135, .135, .07), '#4F6FA8', 3, .05, 10, 5); turn(mb, [(.052, .172, .8), (.066, .182, 1), (.052, .192, .8)], REDCORD, c=(x, -.13, z), reg=PLASTER, n=10)
        if kind == 'honey': box(mb, R, (0, -.24, z+.04), (w-.06, .025, .09), OAK, 1, bev=.005); [turn(mb, [(0, 0, .6), (.043, 0, .7), (.043, .05, 1), (.028, .052, .55), (0, .040, .5)], R.choice(('#E6A92E', '#D8942A', '#EDBC4A')), c=(-w/2+.08+.078*i+(.039 if j % 2 else 0), -.20+.066*j, z+.02), reg=PLASTER, n=6) for j in range(3) for i in range(int((w-.16)/.078))]
# ---------- bottaio
def p_cooper_fire(R, col='#A8563E', copper='#B8683A'):
    """Focolare tondo di mattoni: cesta di ferro, botte a mezzo giro aperta come un fiore, cappa di rame."""
    mb = MB(); r = .66
    for j in range(3):
        n = 18
        for i in range(n):
            a = 360*(i+.5*(j % 2))/n
            with put(mb, r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), .07+.125*j, a+90): box(mb, R, (0, .08, 0), (2*math.pi*r/n-.010, .20, .115), R.choice((col, '#B5633F', '#96492F')), 0, bev=.014)
    turn(mb, [(.62, .10, .3), (.0, .26, .35)], '#4A3A34', reg=PLASTER, n=18)
    with put(mb, 0, 0, .27): embers(mb, R, .62, .62, 46, .075, .75); flame(mb, R, .56, .54, 5)
    for z, q in ((.42, .38), (.62, .42)): ring_rod(mb, (0, 0, z), q, .018, IRONC, 20)
    for i in range(10): a = 2*math.pi*i/10; rod(mb, (.34*math.cos(a), .34*math.sin(a), .30), (.43*math.cos(a), .43*math.sin(a), .68), .013)
    n = 15
    for i in range(n):                                                                             # doghe aperte
        a = 360*(i+.3)/n
        with put(mb, 0, 0, 0, a-90):
            p = [Vector((0, .50, .40)), Vector((0, .53, .68)), Vector((0, .62, .95)), Vector((0, .78, 1.20+.03*(i % 3)))]
            for k in range(3): v = p[k+1]-p[k]; box(mb, R, tuple((p[k]+p[k+1])/2), (.155+.018*k, .030, v.length+.012), ('#B98250', '#A8703F', '#C79260')[i % 3], 2, Matrix.Rotation(math.atan2(-v.y, v.z), 4, 'X'), .006)
    ring_rod(mb, (0, 0, .56), .545, .024, IRONC, 26); ring_rod(mb, (0, 0, .72), .572, .020, IRONC, 26)
    turn(mb, [(.60, 1.62, .55), (.70, 1.60, .8), (.71, 1.66, 1), (.56, 1.80, .95), (.36, 2.02, 1), (.24, 2.30, .95), (.22, 2.44, .8), (.30, 2.47, 1), (.30, 2.52, 1), (.21, 2.55, .8), (.20, 5.0, .9)], copper, reg=PLASTER, n=24, sm=1)
    turn(mb, [(.20, 2.30, .15), (.34, 2.02, .22), (.54, 1.80, .3), (.60, 1.62, .4)], '#5E3626', reg=PLASTER, n=24)
    for i in range(16): a = 2*math.pi*i/16; soft(mb, (.705*math.cos(a), .705*math.sin(a), 1.615), (.035, .035, .035), '#D98A54', 2, 0, 6, 4)
    for a in (45, 135, 225, 315): t = math.radians(a); rod(mb, (.67*math.cos(t), .67*math.sin(t), .38), (.68*math.cos(t), .68*math.sin(t), 1.64), .022)
    return mb
def p_jointer(R):
    """Pialla lunga da bottaio rovesciata, appoggiata a un cavalletto."""
    mb = MB(); w = '#9A6A40'; p, q = Vector((-1.05, 0, .12)), Vector((.95, 0, .80)); seg(mb, R, p, q, (.24, .13), w, .02); v = (q-p).normalized(); m = p.lerp(q, .52); an = math.degrees(math.atan2(v.z, v.x))
    with put(mb, m.x, 0, m.z, 0, 0, -an): box(mb, R, (0, 0, .066), (.05, .15, .012), '#2E2420'); box(mb, R, (.03, 0, .075), (.16, .12, .010), STEEL, 0, Matrix.Rotation(-.5, 4, 'Y'), .003); box(mb, R, (-.14, 0, -.02), (.12, .28, .05), '#7A5030')
    for s_ in (-1, 1): seg(mb, R, (.62, s_*.08, .62), (.70, s_*.30, 0), (.08, .08), '#6E4A30')
    box(mb, R, (.68, 0, .30), (.06, .46, .07), '#6E4A30'); shavings(mb, R, .1, 0, .01, 1.7, 1.0, 40, '#E2BD88'); return mb
def p_stave_fan(R, w=2.0, h=2.35):
    """Ventaglio di doghe che asciugano su una rastrelliera."""
    mb = MB(); c = '#6E4A30'
    for x in (-w/2, w/2): box(mb, R, (x, -.42, .55), (.10, .10, 1.10), c, 2); seg(mb, R, (x, -.42, 1.04), (x, -.03, 1.5), (.08, .08), c); seg(mb, R, (x, -.42, .12), (x, -.02, .12), (.08, .08), c)
    box(mb, R, (0, -.42, 1.02), (w+.14, .09, .11), c, 1); box(mb, R, (0, -.42, .16), (w+.14, .10, .10), c, 1); n = 13
    for i in range(n):
        q = (i+.5)/n-.5
        with put(mb, q*w*.80, -.36, .20, 0, -9, q*26): L = h*R.uniform(.86, .98); [box(mb, R, (0, -.035*math.sin(math.pi*(k+.5)/4), L*(k+.5)/4), ((.085, .118, .118, .085)[k], .035, L/4+.012), ('#C08A54', '#AE7844', '#CB9A64', '#9E6C3E')[i % 4], 2, None, .006) for k in range(4)]
    return mb
def p_hoop_rail(R, w=2.0):
    """Cerchi di ferro di otto misure appesi in due file."""
    mb = MB()
    for j, z in enumerate((1.95, 1.25)):
        box(mb, R, (0, -.04, z), (w, .07, .11), HONEY, 1)
        for i in range(4):
            r = (.27, .24, .29, .21)[i]*(1-.12*j); x = lerp(-w/2+.27, w/2-.27, i/3); rod(mb, (x, -.05, z), (x, -.17, z+.02), .020, HONEY); [turn_y(mb, (x+dx, -.10-.03*k, z-r+.03), r*(1-.06*k), .035, IRONC if k else '#5E5A58') for k, dx in ((0, 0), (1, .02))]
    return mb
def turn_y(mb, c, r, w, col):
    """Cerchio piatto di ferro appeso, asse lungo Y."""
    with put(mb, *c, 0, 90): turn(mb, [(r-.010, -w/2, .6), (r+.004, -w/2, .9), (r+.004, w/2, 1), (r-.010, w/2, .7), (r-.010, -w/2, .5)], col, reg=PLASTER, n=26)
def p_cask_pyramid(R):
    """Piramide di botticelle in piedi."""
    mb = MB(); s = [(x, y, 0) for y in (-.28, .28) for x in (-.62, 0, .62)]+[(-.31, 0, .66), (.31, 0, .66), (0, 0, 1.32)]
    for x, y, z in s: merge(mb, p_barrel(R, .27, .64), x, y, z, R.uniform(0, 90)); turn(mb, [(0, .60, .7), (.225, .60, .8), (0, .612, .85)], '#A67A50', c=(x, y, z), reg=W_PAINT[0], n=16)
    return mb
def p_open_vat(R, r=.62, h=.95, liquid='#8FB0B8', step=True):
    mb = p_barrel(R, r, h, liquid)
    if step:
        with put(mb, 0, -r-.30, 0):
            for k in range(2): box(mb, R, (0, .20-.24*(1-k), .24*(k+1)), (.50, .24, .045), OAK, 1)
            for s_ in (-1, 1): seg(mb, R, (s_*.22, -.20, 0), (s_*.22, .30, .56), (.05, .12), '#6E4A30'); box(mb, R, (s_*.22, .28, .26), (.05, .07, .52), '#6E4A30', 2)
    return mb
def p_chop_block(R):
    mb = MB(); turn(mb, [(0, 0, .6), (.33, 0, .65), (.29, .08, .85), (.27, .46, .95), (.28, .50, 1)], '#7E5838', reg=W_PAINT[1], n=16); turn(mb, [(.28, .50, .95), (0, .505, 1)], '#D9AE78', reg=W_PAINT[0], n=16); [ring_rod(mb, (0, 0, .503), q, .004, '#A67A50', 16) for q in (.09, .16, .22)]
    with put(mb, .06, 0, .50, 35, 0, -28): rod(mb, (0, 0, .10), (.52, 0, .22), .020, '#9A6E46', reg=W_PAINT[1]); box(mb, R, (0, 0, .08), (.10, .045, .22), STEEL, 2, bev=.012); box(mb, R, (-.01, 0, -.02), (.17, .022, .10), '#B4C2CA', bev=.008)
    wood_curls(mb, R, 0, 0, 1.25, .015, 46); return mb
# ---------- portale
def p_windlass(R):
    """Argano del portone: tamburo, catena avvolta, razze e cavalletto."""
    mb = MB(); w = '#7A4E30'; z = 1.02
    for s_ in (-1, 1):
        for y in (-.40, .40): seg(mb, R, (s_*.74, y, 0), (s_*.74, y*.25, z+.12), (.14, .13), w)
        box(mb, R, (s_*.74, 0, .10), (.16, 1.1, .16), w); box(mb, R, (s_*.74, 0, z), (.20, .32, .30), '#5E3E28', bev=.03)
    box(mb, R, (0, .42, .12), (1.5, .12, .12), w, 1); o = mb.M.copy(); mb.M = o @ Matrix.Translation((-.62, 0, z)) @ Matrix.Rotation(math.pi/2, 4, 'Y')
    turn(mb, [(0, 0, .8), (.46, 0, .9), (.46, .07, 1), (.33, .07, .7), (.33, 1.17, .7), (.46, 1.17, .9), (.46, 1.24, 1), (0, 1.24, .9)], '#A06E42', reg=W_PAINT[1], n=22); turn(mb, [(0, -.36, .8), (.075, -.36, 1), (.075, 1.60, 1), (0, 1.60, .9)], '#5E4030', reg=W_PAINT[1], n=10); mb.M = o
    for t in (0, 1.17): turn_x(mb, (-.62+t+.035, 0, z), .465, .055)
    P = [(-.50+1.0*i/90, .385*math.cos(2*math.pi*i/10), z+.385*math.sin(2*math.pi*i/10)) for i in range(91)]; [rod(mb, P[i], P[i+1], .034 if i % 2 else .022, IRONC, n=6) for i in range(90)]
    chain(mb, [(.48, -.385, z), (.50, -.42, .30), (.42, -.55, .03), (.15, -.70, .03), (.30, -.86, .03)], .07)
    for s_ in (-1, 1):
        for k in range(4): a = math.pi*k/2+.4; c, s = math.cos(a), math.sin(a); rod(mb, (s_*.92, 0, z), (s_*.92, .60*c, z+.60*s), .028, '#9A6A40', .022, 8, W_PAINT[1]); soft(mb, (s_*.92, .62*c, z+.62*s-.035), (.075, .075, .075), '#7A4E30', 2, 0, 8, 5)
    return mb
def turn_x(mb, c, r, w, col=IRONC):
    with put(mb, *c, 90, 90): turn(mb, [(r-.012, -w/2, .6), (r+.006, -w/2, .9), (r+.006, w/2, 1), (r-.012, w/2, .7)], col, reg=PLASTER, n=24)
def p_pole_rack(R, n=6):
    """Rastrelliera con sei pertiche dalla punta di ferro."""
    mb = MB(); w = .17*n+.1
    for z in (.42, 1.30): box(mb, R, (0, -.10, z), (w, .20, .08), HONEY, 1)
    box(mb, R, (0, -.14, .04), (w, .28, .08), HONEY, 1)
    for i in range(n): x = lerp(-w/2+.13, w/2-.13, i/(n-1)); rod(mb, (x, -.20, .08), (x, -.12, 2.05), .019, ('#A67A50', '#8E6240')[i % 2], reg=W_PAINT[1]); rod(mb, (x, -.12, 2.02), (x, -.117, 2.10), .026, IRONC); rod(mb, (x, -.117, 2.10), (x, -.112, 2.34), .032, STEEL, .002, 4); rod(mb, (x, -.121, 1.84), (x, -.119, 1.90), .025, ('#6E8A4A', REDCORD)[i % 2])
    return mb
def p_round_shield(R, a='#5F7A42', b='#E0D0A8', r=.31):
    """Scudo tondo a fasce di colore, bordo di ferro e umbone. Schiena su y = 0, centro nell'origine."""
    mb = MB()
    for i in range(6):
        x0, x1 = lerp(-r, r, i/6), lerp(-r, r, (i+1)/6); P = [(x, -.05, s_*math.sqrt(max(0, r*r-x*x))) for s_, xs in ((-1, (x0, (x0+x1)/2, x1)), (1, (x1, (x0+x1)/2, x0))) for x in xs]
        with tint(mb, a if i in (0, 1, 4, 5) else b): mb.add(P, [tuple(range(6))], [uv(W_PAINT[i % len(W_PAINT)], .1+.8*(p[2]/r*.5+.5), .3+.4*(p[0]-x0)/(x1-x0)) for p in P], [.9+.1*(i % 2)]*6, smooth=False)
    with put(mb, 0, -.03, 0, 0, 90): turn(mb, [(r-.03, -.03, .6), (r+.012, -.03, .9), (r+.012, .035, 1), (r-.03, .035, .8)], IRONC, reg=PLASTER, n=24)
    soft(mb, (0, -.075, -.075), (.15, .13, .15), '#8E989E', 2, 0, 14, 8); [soft(mb, ((r-.02)*math.cos(t), -.068, (r-.02)*math.sin(t)-.012), (.024, .016, .024), '#A8B2B8', 2, 0, 6, 4) for t in (2*math.pi*k/10 for k in range(10))]; return mb
def p_horn(R):
    """Corno d'ottone da segnale sul suo treppiede."""
    mb = MB(); [seg(mb, R, (.05*math.cos(a), .05*math.sin(a), .66), (.26*math.cos(a), .26*math.sin(a), 0), (.05, .05), '#6E4A30') for a in (.5, 2.6, 4.7)]; turn(mb, [(0, .62, .8), (.17, .62, .9), (.17, .67, 1), (0, .67, 1)], '#8E6240', reg=W_PAINT[1], n=14); rod(mb, (0, 0, .66), (0, 0, .86), .020, BRASS); o = mb.M.copy(); mb.M = o @ Matrix.Translation((-.34, 0, .90)) @ Matrix.Rotation(math.radians(80), 4, 'Y')
    turn(mb, [(0, 0, .8), (.030, 0, .9), (.030, .02, 1), (.017, .04, .9), (.022, .30, 1), (.040, .48, 1), (.085, .62, 1), (.17, .72, 1), (.185, .73, .9)], BRASS, reg=PLASTER, n=18, sm=1); turn(mb, [(.182, .728, .55), (.08, .62, .35), (0, .52, .15)][::-1], '#8A5E22', reg=PLASTER, n=18); mb.M = o; return mb
def p_floor_grate(R, w=1.1, d=.9):
    """Grata di ferro nel pavimento, sopra il passaggio: sotto si intravede il selciato."""
    mb = MB(); quad(mb, [(-w/2, -d/2, .004), (w/2, -d/2, .004), (w/2, d/2, .004), (-w/2, d/2, .004)], PLASTER, .06)
    with tint(mb, '#8A7A62'): [quad(mb, [(x-.09, y-.08, .006), (x+.09, y-.08, .006), (x+.09, y+.07, .006), (x-.09, y+.07, .006)], S_PAINT[0], .30) for x in (-.4, -.2, 0, .2, .4) for y in (-.3, -.1, .1, .3)]
    for x, y, a, b in ((0, -d/2, w+.12, .07), (0, d/2, w+.12, .07), (-w/2, 0, .07, d), (w/2, 0, .07, d)): box(mb, R, (x, y, .022), (a, b, .03), IRONC, bev=.006)
    [box(mb, R, (lerp(-w/2, w/2, (i+1)/8), 0, .022), (.032, d, .022), IRONC, bev=.005) for i in range(7)]; [box(mb, R, (0, lerp(-d/2, d/2, (i+1)/6), .028), (w, .032, .022), '#55514E', bev=.005) for i in range(5)]; return mb
# ---------- campanile
def p_bell_ropes(R, h=3.6, bottom=.75):
    """Tre funi di campana con impugnatura di lana a righe."""
    mb = MB()
    for i, c in enumerate(('#B8362E', '#E8DCC0', '#3F8A86')):
        x, y = .22*(i-1), -.10*(i % 2); z = bottom+.10*(i % 2); rope(mb, (x, y, z+.30), (x*.75, y*.7, h), c, .026, 11); turn(mb, [(0, z-.10, .7), (.045, z-.10, .8), (.030, z, .8)], CREAM, c=(x, y, 0), reg=THATCH, n=9)
        for k in range(5): turn(mb, [(.030, z+.06*k, .7), (.048, z+.03+.06*k, 1), (.030, z+.06+.06*k, .7)], (c, CREAM)[k % 2] if i != 1 else ('#3F8A86', CREAM, '#B8362E')[k % 3], c=(x, y, 0), reg=PLASTER, n=10)
    return mb
def p_bell_moulds(R):
    """Forme d'argilla per fondere, due campane crepate, una piena di margherite."""
    mb = MB()
    for x, y, s_ in ((-.72, .22, 1.), (-.30, .34, 1.15), (-.52, -.18, .85), (.10, .36, .95)): turn(mb, [(0, 0, .6), (.20, 0, .7), (.22, .06, .9), (.20, .10, .8), (.17, .30, 1), (.11, .42, .95), (.11, .50, .8), (.14, .52, 1), (.14, .56, 1), (.07, .57, .5), (0, .50, .3)], ('#C4714A', '#B9623E', '#CE8058', '#B9623E')[int(s_*20) % 4], c=(x/s_, y/s_, 0), reg=PLASTER, n=16) if s_ == 1 else merge(mb, _mould(s_), x, y, 0)
    with put(mb, .05, -.30, 0, 20, 0, 0): bell(mb, .27, .50, BRONZE, True)
    with put(mb, .62, .08, 0, -20): bell(mb, .31, .56, '#9E6E36', True, True); flowers(mb, R, .50, 9, .30, .40)
    box(mb, R, (.62, -.48, .13), (.42, .34, .26), '#8E6240', 1, Matrix.Rotation(.3, 4, 'Z')); return mb
def _mould(s): m = MB(); turn(m, [(0, 0, .6), (.20*s, 0, .7), (.22*s, .06*s, .9), (.20*s, .10*s, .8), (.17*s, .30*s, 1), (.11*s, .42*s, .95), (.11*s, .50*s, .8), (.14*s, .52*s, 1), (.14*s, .56*s, 1), (.07*s, .57*s, .5), (0, .50*s, .3)], '#C06A44', reg=PLASTER, n=16); return m
def gear(mb, c, r, col, k=14, t=.05, ax='y'):
    """Ingranaggio di legno con denti e razze."""
    with put(mb, *c, 0, 90 if ax == 'y' else 0):
        turn(mb, [(r*.72, -t/2, .6), (r, -t/2, .9), (r, t/2, 1), (r*.72, t/2, .8), (r*.72, -t/2, .5)], col, reg=W_PAINT[1], n=22); turn(mb, [(0, -t*.8, .8), (r*.18, -t*.8, 1), (r*.18, t*.8, 1), (0, t*.8, .9)], BRASS, reg=PLASTER, n=10)
        for i in range(k): a = 2*math.pi*i/k; o = mb.M.copy(); mb.M = o @ Matrix.Rotation(a, 4, 'Z'); box(mb, random, (r+.018, 0, 0), (.05, math.pi*r/k*.95, t*.9), col, 0, None, .005); mb.M = o
        for i in range(5): a = 2*math.pi*i/5; rod(mb, (r*.12*math.cos(a), r*.12*math.sin(a), 0), (r*.76*math.cos(a), r*.76*math.sin(a), 0), t*.30, col, n=6, reg=W_PAINT[1])
def p_clockwork(R, h=2.45):
    """Orologio da torre: castello di legno con ruote, bilanciere e peso di pietra."""
    mb = MB(); w, d = .68, .48; c = '#6E4A30'
    for x in (-w/2, w/2):
        for y in (-d/2, d/2): box(mb, R, (x, y-.30, h/2), (.085, .085, h), c, 2)
    for z in (.10, 1.02, h-.06): [box(mb, R, (0, y-.30, z), (w+.12, .09, .09), c, 1) for y in (-d/2, d/2)]; [box(mb, R, (x, -.30, z), (.09, d+.1, .09), c, 0) for x in (-w/2, w/2)]
    gear(mb, (-.06, -.34, 1.38), .23, '#A67A50', 18); gear(mb, (.13, -.26, 1.76), .17, '#8E6240', 13); gear(mb, (-.12, -.40, 1.98), .13, '#B98A56', 10); gear(mb, (.10, -.44, 1.18), .10, BRASS, 9, .035); gear(mb, (.02, -.20, 2.16), .11, '#9A6E46', 9)
    for x, z in ((-.06, 1.38), (.13, 1.76), (-.12, 1.98), (.10, 1.18), (.02, 2.16)): rod(mb, (x, -.55, z), (x, -.05, z), .014)
    rope(mb, (-.06, -.34, 1.16), (-.06, -.34, .62), '#D9C08A', .014); turn(mb, [(0, .26, .7), (.085, .26, .8), (.10, .32, 1), (.085, .56, 1), (.03, .62, .9), (0, .62, .9)], '#9A968C', c=(-.06, -.34, 0), reg=S_PAINT[0], n=12); rod(mb, (.20, -.55, 1.30), (.36, -.62, 1.30), .016); rod(mb, (.36, -.62, 1.30), (.36, -.62, 1.10), .016); rod(mb, (.36, -.60, 1.10), (.36, -.74, 1.10), .024, OAK); return mb
def p_curved_bench(R, r=1.85, a0=150, a1=222, col='#3F8A86', backs=('#3F8A86', '#4A9690')):
    """Panca curva lungo un muro tondo di raggio r (centro della stanza nell'origine), con cuscini."""
    mb = MB(); ring = lambda t0, t1, q0, q1: [(q*math.cos(math.radians(t)), q*math.sin(math.radians(t))) for q, t in ((q0, t1), (q0, t0), (q1, t0), (q1, (t0+t1)/2), (q1, t1))]; n = 4
    for i in range(n):
        t0, t1 = lerp(a0, a1, i/n), lerp(a0, a1, (i+1)/n); m = math.radians((t0+t1)/2); tile(mb, R, ring(t0, t1, r-.50, r-.03), '#7E5434', W_PAINT, .40, h=.07, wood=True)
        with put(mb, (r-.44)*math.cos(m), (r-.44)*math.sin(m), 0, math.degrees(m)+90): box(mb, R, (0, 0, .18), (2*math.pi*(r-.44)*(t1-t0)/360-.02, .04, .33), '#8E6240', 1)
        with put(mb, (r-.27)*math.cos(m), (r-.27)*math.sin(m), .40, math.degrees(m)-90): soft(mb, (0, 0, 0), (2*math.pi*(r-.3)*(t1-t0)/360-.03, .42, .15), col, 6, .03, 18, 8); soft(mb, (0, .16, .12), (2*math.pi*(r-.15)*(t1-t0)/360-.08, .15, .42), backs[i % len(backs)], 5, .04, 18, 8)
    for t in (a0, a1): m = math.radians(t); sg = -1 if t == a0 else 1; o = mb.M.copy(); mb.M = o @ Matrix.Rotation(m, 4, 'Z') @ Matrix.Translation((r-.27, sg*.03, 0)); box(mb, R, (0, 0, .34), (.50, .06, .68), '#7E5434', 2); mb.M = o
    return mb
def p_handbells(R):
    mb = p_shelf(R, 1.35, 1, .24, .3, HONEY)
    for i in range(5): s_ = 1.15-.14*i; x = -.50+.25*i; o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, -.13, .04)); bell(mb, .085*s_, .15*s_, ('#B98A3E', BRONZE)[i % 2]); rod(mb, (0, 0, .16*s_), (0, 0, .31*s_), .016*s_, '#6E4A30', .021*s_, 7, W_PAINT[1]); mb.M = o
    return mb
def p_rope_coils(R, n=3):
    mb = MB(); w = .34*n; box(mb, R, (0, -.03, 0), (w, .06, .11), HONEY, 1)
    for i in range(n):
        x = lerp(-w/2+.17, w/2-.17, i/(n-1)); rod(mb, (x, -.04, .01), (x, -.15, .04), .017, HONEY)
        for k in range(4): r = .105+.006*k; P = [(x+(r+.012*k)*math.sin(t)*.85, -.09-.018*k, -.21+.012*k+.22*math.cos(t)) for t in (2*math.pi*j/12 for j in range(13))]; tube(mb, P, .013, col=('#D9BE88', '#CBAE74', '#E2CA98')[i], n=6, k=2, reg=THATCH)
        rod(mb, (x-.10, -.13, -.19), (x+.10, -.13, -.19), .024, '#C4A468', n=7)
    return mb
def p_drawer_bunk(R, L=1.95, w=.88):
    """Cuccetta a cassettoni con coperta blu a stelle."""
    mb = MB(); c = '#7E5434'; bed(mb, R, w, L, c, (NAVY, NAVY), head=.86, foot=.66)
    for i in range(2):
        x = -.02; y = -L*.32-.80*i
        with put(mb, w/2+.02, y, 0, 90): box(mb, R, (0, -.01, .19), (.74, .035, .24), '#8E6240', 1); soft(mb, (0, -.05, .175), (.05, .04, .04), BRASS, 2, 0, 8, 5)
    return mb
def star(mb, c, r, col, n=(0, 0, 1)):
    """Stellina piatta a quattro punte."""
    N = Vector(n).normalized(); T = N.orthogonal().normalized(); B = N.cross(T); p = [Vector(c)+(T*math.cos(a)+B*math.sin(a))*(r if i % 2 == 0 else r*.42) for i, a in enumerate(2*math.pi*k/10 for k in range(10))]
    with tint(mb, col): mb.add(p, [tuple(range(10))], [uv(PLASTER, .4, .4)]*10, [1.]*10, smooth=False)
def p_timer_desk(R):
    """Scrittoio a ribalta con candela e fila di clessidre."""
    mb = MB(); c = '#8A5A36'; box(mb, R, (0, 0, .75), (.95, .62, .05), c, 1); box(mb, R, (0, 0, .66), (.86, .52, .13), '#7A4E30', 1); soft(mb, (0, -.28, .64), (.04, .03, .04), BRASS, 2, 0, 7, 4)
    for x in (-.40, .40): [box(mb, R, (x, y, .32), (.065, .065, .64), '#7A4E30', 2) for y in (-.23, .23)]
    P = [(-.475, -.27+.54*i/10, .725-.34*math.sin(math.pi*i/10)**.6) for i in range(11)]
    with tint(mb, c): mb.add([(x-.02, y, z) for x, y, z in P], [tuple(range(11))], [uv(W_PAINT[0], .3+y, z) for x, y, z in P], [.95]*11, smooth=False)
    candle(mb, R, -.34, .08, .775); jar(mb, -.10, .16, .775, BRASS, .12, .05)
    for i in range(4):
        x, h = -.06+.14*i, .21-.02*i
        for z in (.785, .785+h): turn(mb, [(0, z-.01, .7), (.045, z-.01, .9), (.045, z+.01, 1), (0, z+.01, 1)], '#7A4E30', c=(x, -.10, 0), reg=W_PAINT[1], n=10)
        turn(mb, [(.034, .80, .8), (.032, .80+h*.30, 1), (.007, .785+h*.5, 1), (.032, .775+h*.70, 1), (.034, .775+h, .9)], '#E6EEF0', c=(x, -.10, 0), reg=PLASTER, n=9); turn(mb, [(.036, .80, .8), (.036, .80+h*(.12+.05*i), 1), (0, .80+h*(.22+.05*i), 1)], '#E0AE4A', c=(x, -.10, 0), reg=PLASTER, n=9); [rod(mb, (x+.038*math.cos(a), -.10+.038*math.sin(a), .785), (x+.038*math.cos(a), -.10+.038*math.sin(a), .785+h), .005, '#7A4E30', n=4) for a in (.5, 2.6, 4.7)]
    with put(mb, -.12, -.16, .777, 12): [box(mb, R, (.01*k, .008*k, .003*k), (.20, .15, .003), CREAM, bev=.001) for k in range(3)]
    return mb
def p_wind_dial(R):
    """Quadrante del vento a spicchi colorati, con freccia impennata sopra."""
    mb = MB(); r = .25; cs = ('#C9503C', '#E8DCC0', '#8AAE8A', '#E8DCC0', '#D9A84A', '#8AAEB8')
    for i in range(6):
        P = [(0, -.05, 0)]+[(r*math.cos(t), -.05, r*math.sin(t)) for t in (math.pi*(i+k/4)/3 for k in range(5))]
        with tint(mb, cs[i]): mb.add(P, [tuple(range(6))], [uv(PLASTER, .4+p[0], .4+p[2]) for p in P], [1.]*6, smooth=False)
    with put(mb, 0, -.03, 0, 0, 90): turn(mb, [(r-.012, -.03, .6), (r+.035, -.03, .9), (r+.035, .04, 1), (r-.012, .04, .8)], '#9A6A40', reg=W_PAINT[1], n=24)
    rod(mb, (-.03, -.07, -.03), (.13, -.07, .13), .012, IRONC, .003, 6); soft(mb, (0, -.075, -.025), (.05, .04, .05), BRASS, 2, 0, 8, 5)
    a, b = Vector((-.34, -.07, .62)), Vector((.22, -.07, .24)); rod(mb, a, b, .013, '#C99A5E', reg=W_PAINT[1]); v = (b-a).normalized(); s = Vector((v.z, 0, -v.x)); rod(mb, b, b+v*.12, .036, IRONC, .002, 4)
    for sg in (-1, 1):
        for y in (0, .008):
            with tint(mb, '#F0E8D8'): quad(mb, [a+Vector((0, y, 0)), a+v*.18+Vector((0, y, 0)), a+v*.13+s*sg*.055+Vector((0, y, 0)), a-v*.05+s*sg*.055+Vector((0, y, 0))][::1 if (sg > 0) ^ bool(y) else -1], PLASTER, 1.)
    return mb
def p_flag_basket(R):
    mb = p_basket(R, .27, .38, None)
    for i, c in enumerate(('#C23A30', '#E2B23A', '#F0E8D8', '#3E8A78', '#34508E', '#D9863A')):
        a = 2*math.pi*i/6; q = Vector((.13*math.cos(a), .13*math.sin(a), .08)); t = Vector((.34*math.cos(a), .34*math.sin(a), .86+.06*(i % 2))); rod(mb, q, t, .012, HONEY, reg=W_PAINT[1]); soft(mb, tuple(t+Vector((0, 0, -.01))), (.035, .035, .035), BRASS, 2, 0, 6, 4); d = (q-t).normalized()
        for k in range(2):
            p = t+d*.05; s = Vector((-math.sin(a), math.cos(a), .0)); w = [p, p+d*.24, p+d*.27+s*.20+Vector((0, 0, -.05)), p+d*.04+s*.23+Vector((0, 0, -.02))]
            with tint(mb, c): quad(mb, w[::1 if k else -1], PLASTER, .95)
    return mb
def p_spyglass(R):
    mb = MB(); [rod(mb, (0, 0, 1.02), (.34*math.cos(a), .34*math.sin(a), 0), .022, '#7A4E30', .016, 7, W_PAINT[1]) for a in (.4, 2.5, 4.6)]; turn(mb, [(0, .98, .8), (.05, .98, .9), (.05, 1.07, 1), (0, 1.08, 1)], BRASS, reg=PLASTER, n=10); o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, -.36, 1.04)) @ Matrix.Rotation(math.radians(-82), 4, 'X')
    turn(mb, [(0, 0, .5), (.030, 0, .8), (.036, .02, 1), (.032, .05, .9), (.032, .26, 1), (.042, .265, .8), (.042, .29, 1), (.040, .50, 1), (.053, .505, .8), (.053, .78, 1), (.062, .79, 1), (.062, .84, 1), (.050, .845, .6), (0, .835, .4)], BRASS, reg=PLASTER, n=14); turn(mb, [(.055, .55, .7), (.057, .56, .9), (.057, .73, .9), (.055, .74, .8)], '#5E3A2A', reg=PLASTER, n=14); mb.M = o; return mb
def kettle(mb, R, x, y, z, col=COPPER):
    turn(mb, [(0, 0, .6), (.11, 0, .7), (.135, .05, 1), (.12, .13, 1), (.06, .18, .95), (.045, .19, .8), (.05, .20, 1), (0, .225, 1)], col, c=(x, y, z), reg=PLASTER, n=16); tube(mb, [(x+.11, y, z+.07), (x+.17, y, z+.10), (x+.20, y, z+.17)], .020, .013, col, 7, PLASTER); tube(mb, [(x-.10, y, z+.14), (x-.09, y, z+.27), (x+.09, y, z+.27), (x+.10, y, z+.14)], .010, col=IRONC, n=6, reg=PLASTER); soft(mb, (x, y, z+.215), (.03, .03, .03), '#5E3A2A', 2, 0, 7, 4)
# ---------- mastio
def p_covered_well(R, r=.68, h=.72):
    """Pozzo tondo di conci con argano spezzato e catena arrugginita."""
    mb = MB(); n = 13; cs = ('#8E867A', '#7E786E', '#9A9184')
    for j in range(3):
        for i in range(n):
            a = 360*(i+.5*(j % 2))/n
            with put(mb, r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), h*j/3, a+90), tint(mb, R.choice(cs)): w = 2*math.pi*r/n; stone(mb, R, -w/2, 0, w, h/3, .13)
    ring = lambda t0, t1: [(q*math.cos(t), q*math.sin(t)) for q, t in ((r-.13, t1), (r-.13, t0), (r+.14, t0), (r+.14, t1))]; [tile(mb, R, ring(2*math.pi*i/11, 2*math.pi*(i+1)/11), R.choice(('#A39A8A', '#968D7E')), S_PAINT, h+.12, h=.13, bev=.03) for i in range(11)]
    turn(mb, [(r-.12, h+.02, .55), (r-.12, .10, .15)][::-1], '#6E685E', reg=S_PAINT[0], n=20); turn(mb, [(r-.12, .12, .10), (0, .12, .05)], '#2A3440', reg=PLASTER, n=20)
    rod(mb, (-r-.05, 0, h+.24), (r+.05, 0, h+.24), .075, '#6E4A30', n=10, reg=W_PAINT[1]); [box(mb, R, (s_*r, 0, h+.20), (.16, .24, .20), '#5E4030', bev=.03) for s_ in (-1, 1)]; [ring_rod(mb, (x, 0, h+.24), .088, .016, '#8A5236', 12, 'x') for x in (-.12, -.06, 0, .06, .12)]
    chain(mb, [(.10, -.09, h+.20), (.12, -.35, h+.15), (.15, -r-.17, h+.05), (.17, -r-.20, .05), (.32, -r-.38, .03), (.12, -r-.52, .03)], .065, '#8A5236'); return mb
def p_iron_gate(R, w=1.15, h=1.9, col='#4A4442'):
    """Cancello a maglie con testa ad arco. Centro in basso nell'origine."""
    mb = MB(); r = w/2; top = lambda x: h-r+math.sqrt(max(0, r*r-x*x)); n = 7
    for i in range(1, n): x = lerp(-r, r, i/n); box(mb, R, (x, 0, top(x)/2), (.034, .030, top(x)), col, 2, bev=.006)
    for z in (.10, .48, .86, 1.24): box(mb, R, (0, -.02, z), (w, .026, .050), col, bev=.006)
    [rod(mb, (s_*r, 0, 0), (s_*r, 0, h-r), .024, col) for s_ in (-1, 1)]; k = 12; P = [(r*math.cos(math.pi*i/k), 0, h-r+r*math.sin(math.pi*i/k)) for i in range(k+1)]; [rod(mb, a, b, .024, col) for a, b in zip(P, P[1:])]; return mb
def p_helmets(R, k=11):
    """Mucchio di elmi semplici arrugginiti."""
    mb = MB(); S = [(R.uniform(-.38, .38), R.uniform(-.28, .16), 0) for _ in range(6)]+[(-.18, -.02, .17), (.16, -.05, .18), (.0, .10, .20), (.02, -.02, .36)]
    S[:6] = [(-.42, -.12, 0), (-.14, -.26, 0), (.18, -.24, 0), (.44, -.08, 0), (-.20, .14, 0), (.20, .14, 0)]
    for i, (x, y, z) in enumerate(S):
        with put(mb, x, y, z, R.uniform(0, 360), R.uniform(-28, 28), R.uniform(-28, 28)): c = ('#7E7A78', '#8A6A54', '#96908C')[i % 3]; turn(mb, [(.150, 0, .7), (.158, .015, .9), (.140, .05, 1), (.130, .13, 1), (.085, .22, 1), (0, .26, 1)], c, reg=PLASTER, n=14); turn(mb, [(.148, .012, .2), (0, .05, .1)], '#2A2422', reg=PLASTER, n=14); box(mb, R, (0, -.146, .035), (.030, .014, .13), c, 2, bev=.004); [soft(mb, (.156*math.cos(t), .156*math.sin(t), .022), (.018, .018, .018), '#B4AAA2', 2, 0, 5, 3) for t in (2*math.pi*q/8 for q in range(8))]
    return mb
def p_broken_casks(R):
    mb = MB(); merge(mb, p_barrel(R, .30, .72), -.35, .05, 0, 10)
    with put(mb, .38, -.05, .24, 20, 0, 84): merge(mb, p_barrel(R, .25, .55), 0, 0, -.25)
    for i in range(9):
        with put(mb, R.uniform(-.5, .6), R.uniform(-.55, -.25), .02+.03*(i % 3), R.uniform(0, 180)): box(mb, R, (0, 0, 0), (R.uniform(.4, .7), .10, .028), R.choice(('#6E5240', '#7E604A', '#5E4636')), 1)
    with put(mb, .1, -.40, .02): ring_rod(mb, (0, 0, .02), .27, .014, '#7A5240', 18)
    return mb
def p_ruin_table(R, L=2.3, w=.82):
    """Lunga tavola di pietra con calice, piatto, panno rosso e panca crollata."""
    mb = MB(); cs = ('#8E8678', '#7E776A', '#9A9183')
    for s_ in (-1, 1): wedge(mb, R, rect_poly(s_*.78-.16, s_*.78+.16, -.30, .30), 0, .62, cs, course=.21)
    wedge(mb, R, rect_poly(-L/2, L/2, -w/2, w/2), .62, .78, cs, course=.2); turn(mb, [(0, 0, .6), (.055, 0, .8), (.05, .012, 1), (.012, .03, .9), (.012, .09, 1), (.05, .12, 1), (.058, .19, 1), (.05, .19, .6), (0, .13, .3)], BRASS, c=(-.10, .12, .78), reg=PLASTER, n=12); bowl(mb, -.75, -.02, .78, .13, '#7E7468'); candle(mb, R, .28, .10, .78, .09)
    f = lambda u, v: Vector((-.50+.50*u+.04*math.sin(v*7), lerp(.20, -w/2-.03, min(1, v*1.5)), .79+.012*math.sin(u*9+v*5))) if v < .667 else Vector((-.50+.50*u+.04*math.sin(v*7), -w/2-.03-.015*math.sin(u*12), .79-(v-.667)*1.1*(1+.3*math.sin(u*7))))
    with tint(mb, '#9E3A30'): [sheet(mb, f, 10, 9, PLASTER, lambda u, v: .82+.18*math.sin(u*11), lambda u, v: (.1+.4*u, .1+.5*v), flip=q) for q in (True, False)]
    return mb
def p_fallen_bench(R):
    mb = MB(); c = '#6E5240'
    with put(mb, -.38, 0, .18, 4, 0, 17): box(mb, R, (0, 0, .10), (1.05, .30, .07), c, 1); box(mb, R, (-.38, 0, -.10), (.09, .26, .36), c, 2)
    with put(mb, .56, -.06, .16, -10, 0, -20): box(mb, R, (0, 0, .06), (.85, .30, .07), '#7E604A', 1); box(mb, R, (.30, 0, -.10), (.09, .26, .30), c, 2)
    [seg(mb, R, (.05+.06*i, -.1+.07*i, .02), (.25+.05*i, -.3+.12*i, .05), (.05, .03), '#A07E5E') for i in range(4)]; return mb
def p_candle_stand(R, h=1.35):
    mb = MB(); [tube(mb, [(0, 0, .34), (.10*math.cos(a), .10*math.sin(a), .24), (.20*math.cos(a), .20*math.sin(a), .08), (.29*math.cos(a), .29*math.sin(a), .02)], .022, .014, IRONC, 7, PLASTER) for a in (.5, 2.6, 4.7)]
    turn(mb, [(.02, .30, .8), (.05, .36, 1), (.02, .44, .9), (.018, .80, 1), (.045, .85, 1), (.018, .90, .9), (.018, h-.12, 1), (.06, h-.06, .9), (.20, h-.02, 1), (.21, h+.02, 1), (0, h+.005, .8)], IRONC, reg=PLASTER, n=14)
    for x, y, q in ((0, 0, .20), (.11, .04, .11), (-.09, .07, .14), (-.02, -.12, .08)): candle(mb, R, x, y, h, q); soft(mb, (x, y, h-.01), (.12, .12, .05), '#F0E4C8', 2.4, .12, 10, 5)
    for i in range(7): a = 2*math.pi*i/7; soft(mb, (.20*math.cos(a), .20*math.sin(a), h-R.uniform(.08, .16)), (.035, .035, .18), '#EBDDBE', 2, .05, 7, 6)
    return mb
def p_torn_banner(R, w=1.15, h=1.95, col='#A5402F'):
    """Stendardo rosso senza insegne, strappato in basso."""
    mb = MB(); rod(mb, (-w/2-.14, -.10, 0), (w/2+.14, -.10, 0), .025, '#6E4A30', reg=W_PAINT[1]); [soft(mb, (s_*(w/2+.16), -.10, -.04), (.08, .08, .08), IRONC, 2, 0, 8, 5) for s_ in (-1, 1)]; n = 16; cut = [R.uniform(.72, 1.) for _ in range(n+1)]; cut[5] = .52; cut[11] = .60
    with tint(mb, col):
        for fl in (True, False): sheet(mb, lambda u, v: Vector((w*(u-.5), -.11-.04*math.sin(u*13)*(.3+v), -h*cut[round(u*n)]*v)), n, 8, PLASTER, lambda u, v: (.80+.20*math.sin(u*13+1.1))*(1-.18*v), lambda u, v: (.1+.5*u, .1+.6*v), flip=fl)
    with tint(mb, '#C98A4A'): [sheet(mb, lambda u, v: Vector((w*(u-.5), -.118-.04*math.sin(u*13)*(.3+z+.03*v), -h*.9*(z+.03*v))), n, 1, PLASTER, 1., flip=True) for z in (.06, .12)]
    return mb
def rubble(mb, R, x, y, w, d, k=16, cols=('#8E867A', '#7E786E', '#9A9184'), s=.30):
    """Crollo di conci spezzati, piu' grandi al centro."""
    for i in range(k):
        px, py = x+R.gauss(0, .28)*w, y+R.gauss(0, .28)*d; q = s*R.uniform(.45, 1.15)*(1 if i < k*.4 else .55); z = max(0, .28*s/.3*(1-math.hypot((px-x)/w, (py-y)/d)*2.2))*R.random()
        with put(mb, px, py, z-.02, R.uniform(0, 360), R.uniform(-22, 22), R.uniform(-18, 18)): c = R.choice(cols); a, b = q*R.uniform(.8, 1.3)/2, q*R.uniform(.6, 1.)/2; j = lambda: R.uniform(.75, 1.1); tile(mb, R, [(-a*j(), -b*j()), (a*j(), -b*j()), (a*j(), b*.2), (a*.6, b*j()), (-a*j(), b*j())], c, S_PAINT, q*.75, h=q*.75, bev=.03, gap=.0)
def puddle(mb, R, x, y, w, d):
    """Pozza ferma: bordo scuro e acqua bassa lucida, che riflette i lumi."""
    n = 22; sh = [R.uniform(.80, 1.12) for _ in range(n)]; sh = [(sh[i-1]+sh[i]+sh[(i+1) % n])/3 for i in range(n)]
    o = getattr(mb, 'cls', None); mb.cls = (0., .05)
    for q, z, c, k in ((1.10, .010, '#3A3F48', .7), (1., .013, '#465468', 1.), (.62, .016, '#54667C', 1.)):
        P = [(x+w/2*q*sh[i]*math.cos(2*math.pi*i/n), y+d/2*q*sh[i]*math.sin(2*math.pi*i/n), z) for i in range(n)]
        with tint(mb, c): mb.add([(x, y, z)]+P, [(0, i+1, (i+1) % n+1) for i in range(n)], [uv(PLASTER, .4, .4)]*(n+1), [k]+[k*.88]*n, smooth=False)
    mb.cls = o
def grass(mb, R, x, y, k=12, h=.22, col=('#7E9A4A', '#94AC58', '#5F7E3C')):
    for _ in range(k):
        a, q = R.uniform(0, 6.28), R.uniform(0, .09); px, py = x+q*math.cos(a), y+q*math.sin(a); L = h*R.uniform(.5, 1.1); e = Vector((px+L*.45*math.cos(a), py+L*.45*math.sin(a), L)); s = Vector((-math.sin(a), math.cos(a), 0))*.012
        with tint(mb, R.choice(col)): mb.add([Vector((px, py, 0))-s, Vector((px, py, 0))+s, e], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [.6, .6, 1.], mat=1)
def p_mushroom_tuft(R, k=5, s=.8):
    mb = MB(); [mushroom(mb, R, R.gauss(0, .11), R.gauss(0, .11), 0, .15*s*R.uniform(.5, 1.25), (R.uniform(-.1, .1), R.uniform(-.1, .1))) for _ in range(k)]; return mb
# ---------- archivio
BOOKC = ('#4A7A48', '#34507E', '#B0803A', '#8E3E34', '#5E4A7A', '#3E7A78', '#A86A3A')
def scroll(mb, R, c, L=.30, r=.032, ax='y'):
    a = Vector((0, L/2, 0)) if ax == 'y' else Vector((L/2, 0, 0)); c = Vector(c); rod(mb, c-a, c+a, r, R.choice(('#EFE2C2', '#E6D4AC', '#F4EAD0')), n=9); e = c-a; rod(mb, e, e-a.normalized()*.012, r*.72, R.choice(BOOKC), n=8)
def fill_archive(mb, R, w, h, kind):
    """Un ripiano d'archivio largo w: libri in piedi, libri coricati, rotoli o tavolette."""
    if kind == 'books':
        x = -w/2+.03
        while x < w/2-.05:
            t, hh = R.uniform(.035, .065), h*R.uniform(.68, .90); lean = R.choice((0, 0, 0, 9)); col = R.choice(BOOKC)
            with put(mb, x+t/2, -.13, 0, 0, 0, lean): box(mb, R, (0, 0, hh/2), (t, .19, hh), col, 2, bev=.008); [box(mb, R, (0, -.097, hh*q), (t+.004, .006, .016), GOLDC, bev=.002) for q in (.2, .8)]
            x += t+.006+(.03 if lean else 0)
    elif kind == 'flat':
        z = 0
        for i in range(3): t = R.uniform(.05, .075); z+t < h*.9 and book(mb, R, R.uniform(-.03, .03), -.14, z, R.choice(BOOKC), (min(w*.8, .36), .22, t), R.uniform(-8, 8)); z += t+.004
    elif kind == 'scrolls':
        r = .036; n = int((w-.04)/(2*r)); [scroll(mb, R, (-w/2+.02+r+2*r*i+(r if j % 2 else 0), -.15+R.uniform(-.02, .02), r+j*r*1.74), .24, r*.95) for j in range(3) for i in range(n-j) if j*r*1.74+2*r < h]
    else:
        for i in range(int(w/.10)):
            with put(mb, -w/2+.07+.10*i, -.13, 0, 0, -8, 0): box(mb, R, (0, 0, h*.36), (.085, .035, h*.72), R.choice(('#C98A5E', '#B9764C', '#D6A276')), 2, bev=.012); [box(mb, R, (0, -.019, h*(.16+.09*k)), (.055, .004, .010), '#7A4A30', bev=.001) for k in range(5)]
def p_reading_stand(R):
    """Leggio tondo di pietra con un grande libro chiuso e panca circolare imbottita."""
    mb = MB(); c = '#E0D0AE'; turn(mb, [(0, 0, .6), (.36, 0, .7), (.38, .08, .9), (.24, .14, .85), (.20, .34, 1), (.24, .62, .95), (.44, .74, .9), (.50, .78, 1), (.50, .86, 1), (0, .865, 1)], c, reg=S_PAINT[0], n=26); ring_rod(mb, (0, 0, .866), .42, .008, '#B99A5E', 26)
    with put(mb, 0, 0, .866, 24): book(mb, R, 0, 0, 0, '#3F7A46', (.50, .38, .11)); [box(mb, R, (sx*.235, sy*.175, .058), (.045, .045, .122), BRASS, bev=.005) for sx in (-1, 1) for sy in (-1, 1)]
    n = 5
    for i in range(n):                                                                             # panca aperta davanti
        t0, t1 = -58+296*i/n, -58+296*(i+1)/n; m = math.radians((t0+t1)/2); r = .98; ring = [(q*math.cos(math.radians(t)), q*math.sin(math.radians(t))) for q, t in ((r-.21, t1), (r-.21, (t0+t1)/2), (r-.21, t0), (r+.21, t0), (r+.21, (3*t0+t1)/4), (r+.21, (t0+t1)/2), (r+.21, (t0+3*t1)/4), (r+.21, t1))]
        f = lambda q, z: (lambda u, v: (lambda t: Vector(((r+q*(v*2-1))*math.cos(t), (r+q*(v*2-1))*math.sin(t), z(v))))(math.radians(lerp(t0+.6, t1-.6, u))))
        with tint(mb, c): [sheet(mb, lambda u, v, s_=s_: (lambda t: Vector(((r+s_*.19)*math.cos(t), (r+s_*.19)*math.sin(t), .34*v)))(math.radians(lerp(t0, t1, u))), 7, 2, S_PAINT[0], lambda u, v: .6+.4*v, lambda u, v: (.1+.7*u, .2+.4*v), flip=s_ < 0) for s_ in (-1, 1)]
        with tint(mb, '#3A548C'): sheet(mb, f(.22, lambda v: .33+.13*(1-abs(2*v-1)**5)), 10, 10, PLASTER, lambda u, v: .70+.3*(1-abs(2*v-1)**3)*(1-abs(2*u-1)**8*.4), lambda u, v: (.1+.6*u, .1+.4*v), flip=True)
    for t in (-58, 238): m = math.radians(t); o = mb.M.copy(); mb.M = o @ Matrix.Rotation(m, 4, 'Z') @ Matrix.Translation((.98, 0, .21)); box(mb, R, (0, 0, 0), (.44, .07, .44), c, 2, bev=.02); mb.M = o
    return mb
def p_oil_lamp(R, h=1.42):
    """Lume alto di bronzo con vetro ambra."""
    mb = MB(); turn(mb, [(0, 0, .6), (.19, 0, .7), (.20, .03, .9), (.10, .07, .9), (.035, .12, .9), (.022, .30, 1), (.042, .36, 1), (.022, .42, .9), (.020, h-.34, 1), (.06, h-.28, .9), (.10, h-.24, 1), (.10, h-.21, 1), (0, h-.21, .9)], BRONZE, reg=PLASTER, n=16)
    with glow(mb, '#FFB23E'): turn(mb, [(.055, h-.21, .7), (.078, h-.13, 1.), (.050, h-.02, .9), (0, h-.01, .8)], None, reg=PLASTER, n=12)
    [rod(mb, (.080*math.cos(a), .080*math.sin(a), h-.21), (.052*math.cos(a), .052*math.sin(a), h), .007, BRONZE, n=5) for a in (math.pi*k/3 for k in range(6))]; turn(mb, [(.065, h-.01, .7), (.075, h+.01, 1), (.03, h+.06, 1), (0, h+.09, 1)], BRONZE, reg=PLASTER, n=12); return mb
def p_rolling_ladder(R, r=2.35, a0=-2, a1=52, h=1.55):
    """Scaletta curva su ruote che segue la parete tonda (centro della stanza nell'origine)."""
    mb = MB(); n = 7; w = '#7A4A30'; P = lambda q, i: Vector((q*math.cos(math.radians(lerp(a0, a1, i/n))), q*math.sin(math.radians(lerp(a0, a1, i/n))), h*i/n))
    ri, ro = r-.62, r-.04
    for q in (ri, ro): tube(mb, [P(q, i)+Vector((0, 0, .10)) for i in range(n+1)], .040, col=w, n=8); tube(mb, [P(q, i)+Vector((0, 0, .98)) for i in range(n+1)], .024, col='#8E5A3A', n=8); [rod(mb, P(q, i+.5)+Vector((0, 0, .10)), P(q, i+.5)+Vector((0, 0, .98)), .013, '#5E3A28', n=6) for i in range(n)]
    for i in range(n): m = math.radians(lerp(a0, a1, (i+.5)/n)); c = (ri+ro)/2; o = mb.M.copy(); mb.M = o @ Matrix.Rotation(m, 4, 'Z') @ Matrix.Translation((c, 0, h*(i+.8)/n)); box(mb, R, (0, 0, 0), (ro-ri, .27, .04), '#9A6A40', 0); mb.M = o
    for i in (0, n):
        for q in (ri, ro): p = P(q, i); rod(mb, (p.x, p.y, .08), (p.x, p.y, max(.14, p.z+.12)), .032, w, n=8, reg=W_PAINT[1]); o = mb.M.copy(); mb.M = o @ Matrix.Translation((p.x, p.y, .07)) @ Matrix.Rotation(math.radians(lerp(a0, a1, i/n)), 4, 'Z') @ Matrix.Rotation(math.pi/2, 4, 'Y'); turn(mb, [(0, -.03, .8), (.07, -.03, .9), (.07, .03, 1), (0, .03, .9)], IRONC, reg=PLASTER, n=12); mb.M = o
    return mb
