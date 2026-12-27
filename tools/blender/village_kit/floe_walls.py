# ---------- The Floe: muri e ripari (tavola floe-dettagli-5-muri) e le voci di flora e terreno ancora mancanti (tavola floe-dettagli-4-flora). Zero crediti.
# Gli aiutanti di questo file hanno il prefisso w_: e' l'ultima parte caricata e non deve coprire nomi delle altre.
W_ROCKS, W_SNOW, W_SKINS = ('#5E5A62', '#6E6A70', '#4A4854', '#77706C'), '#E8EEF6', ('#9A8468', '#B8AC98', '#837260', '#AE9A7E')

def w_end(mb, R): blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.)

def w_snow(mb, R, pts, rx=.3, ry=.2, h=.08):
    for x, y in pts: snow_heap(mb, R, x, y, rx*R.uniform(.7, 1.3), ry*R.uniform(.7, 1.3), h*R.uniform(.7, 1.3), R.uniform(0, 180))

def w_stick(mb, R, a, b, r0, r1=None, col=None, n=9, frost=.2):
    a, b = Vector(a), Vector(b); woody(mb, R, [a, a.lerp(b, .5)+Vector((R.uniform(-.02, .02), R.uniform(-.02, .02), R.uniform(-.01, .02))), b], r0, r1 or r0*.8, col or DEAD, n=n, groove=.18, frost=frost, tip=False)

def w_bone(mb, R, P_, rad): painted(mb, M_BONE, lambda: bone(mb, R, P_, rad, TUSK, seg=L3(4, 2, 1)))

def w_skin(mb, R, x, y, z, w, h, col, sag_=.06, rag=.14):
    """Lembo di pelle appeso in alto, orlo stracciato, nel piano XZ."""
    sd = R.uniform(0, 90)
    def f(u, v): return Vector((x+(u-.5)*w*(1-.22*v*v), y+sag_*math.sin(math.pi*v)*math.sin(u*9+sd)*.8+.02*math.sin(u*17+sd), z-v*h*(1+rag*v*n3((u*5, sd, 0), 2.))))
    two_faced(mb, f, L3(10, 6, 3), L3(8, 4, 2), col, lambda u, v: .86+.3*n3((u*4+sd, v*5, 1), 1.), t=.018)

def floe_turf_wall(R):
    """Muro di sassi e zolle, 2,6 m, con pali legati agli angoli, pelle appesa, erba e neve in cima."""
    mb = MB(); L, D = 2.5, .76
    for r_ in range(L3(5, 5, 3)):
        hh = .80/L3(5, 5, 3); k = L3(9, 7, 4)
        for sg in (-1, 1):
            x = -L/2
            while x < L/2-.06:
                w = min(L/2-x, R.uniform(.75, 1.3)*L/k); stone_(mb, R, (x+w/2, sg*(D/2-.11), r_*hh+hh*.5-.02), (w*1.08, .25, hh*1.18), R.uniform(-5, 5), R.choice(W_ROCKS)); x += w
        for x in (-L/2+.1, L/2-.1): stone_(mb, R, (x, 0, r_*hh+hh*.5-.02), (.26, D*.6, hh*1.15), R.uniform(-5, 5), R.choice(W_ROCKS))
    for i in range(L3(5, 4, 2)): x = -L/2+(i+.5)*L/L3(5, 4, 2); stone_(mb, R, (x, 0, .84), (L/L3(5, 4, 2)*1.3, D*.96, .20), R.uniform(-4, 4), R.choice(('#4E3C2C', '#5A4632')))
    for i in range(L3(14, 9, 5)): x = -L/2+(i+.5)*L/L3(14, 9, 5); moss(mb, R, (x, (-.18, .18, 0)[i % 3], 1.05), R.uniform(.15, .17), R.choice(('#6E7C3A', '#85823E', '#56683A')), .5, 0, .8)
    for i in range(L3(110, 40, 10)): blade(mb, R, (R.uniform(-L/2, L/2), R.uniform(-.3, .3), 1.03), R.uniform(.10, .26), L3(.016, .028, .06), R.uniform(.2, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), R.uniform(.9, 1.4))
    for i in range(L3(8, 5, 3)): snow_heap(mb, R, R.uniform(-1.1, 1.1), R.uniform(-.28, .28), R.uniform(.12, .28), R.uniform(.09, .18), R.uniform(.05, .09), R.uniform(0, 180), 1.05)
    for x, y, h in ((-L/2-.06, -D/2-.02, 1.28), (-L/2-.06, D/2, 1.18), (L/2+.06, -D/2, 1.34), (L/2+.06, D/2, 1.3)):
        w_stick(mb, R, (x, y, -.1), (x, y, h), .085, .07); fl_lash(mb, (x, y, .92), (0, 0, 1), .09, 6, .022)
    for k in range(L3(3, 2, 0)): cord(mb, [Vector((-L/2-.06+math.sin(i*1.9+k*2.1)*.05, -D/2-.13-math.cos(i*1.9+k*2.1)*.02, .9-i*.06)) for i in range(11)], .028, '#B8935F')
    w_skin(mb, R, -L/2+.22, -D/2-.06, .9, .34, .52, '#C8BCA4', .03)
    w_snow(mb, R, ((-1.2, -.45), (-.3, -.46), (.7, -.45), (1.35, -.1), (.2, .46)), .3, .14, .08)
    w_end(mb, R); return mb, [((-1.33, -.45, 0), (1.33, .45, 1.1), 'rot', 0)]

def floe_hide_dome(R):
    """Riparo a cupola di pelli su centine, ingresso illuminato con teschio e pedana di assi, neve in cima; largo 3,4 m."""
    mb = MB(); A, B, H = 1.65, 1.75, 1.95; a0 = .56
    def dome(u, v, k=1.):
        a = -math.pi/2+a0+u*(2*math.pi-2*a0); b = v*math.pi/2; c = max(.02, math.cos(b))**.8; q = 1+.035*n3((a*3, v*5, 3), 1.)
        return Vector((math.cos(a)*A*c*k*q, math.sin(a)*B*c*k*q, -.08+math.sin(b)*H*k))
    T = [hx(R.choice(W_SKINS)) for _ in range(9)]; o = getattr(mb, 't', None); mb.t = None
    cs = lambda u, v: tuple((.78+.3*v+.25*n3((u*16, v*6, 2), 1.))*(.72 if abs((u*8) % 1-.5) > .46 else 1)*z for z in T[min(8, int(u*8+v*1.4) % 9)])
    sheet(mb, dome, L3(32, 18, 10), L3(10, 6, 4), PLASTER, cs, lambda u, v: (tri_wave(u*6), .1+.8*v)); mb.t = o
    with tint(mb, '#3A2A20'): sheet(mb, lambda u, v: dome(u, v, .95), L3(16, 10, 8), L3(6, 4, 3), PLASTER, .5, flip=True)
    with tint(mb, W_SNOW): sheet(mb, lambda u, v: dome(u, .56+v*.44+.07*n3((u*11, 0, 5), 1.)*(1-v), 1.035), L3(28, 16, 9), L3(6, 4, 2), PLASTER, lambda u, v: .9+.12*v)
    for i in range(L3(7, 5, 3)):
        u = i/(L3(7, 5, 3)-1); w_bone(mb, R, [dome(u, t, 1.02) for t in (0, .2, .4, .6)], (.065, .055, .04))
    f = lambda x: -B*math.cos(a0)*(1-.14*x)
    with tint(mb, '#F0A848'): quad(mb, [(-.52, -1.12, .12), (.52, -1.12, .12), (.34, -1.02, 1.12), (-.34, -1.02, 1.12)], LITC, .9)
    for sg in (-1, 1):
        def flap(u, v, sg=sg): return Vector((sg*(lerp(.08, .60, v**.8)+(u)*.30*(.4+.6*v)), -1.50+.10*u-.10*v*(1-u), lerp(1.55, .05, v)))
        two_faced(mb, flap, L3(5, 3, 2), L3(8, 5, 3), '#8A5E3C' if sg < 0 else '#7C5236', t=.02)
        w_bone(mb, R, [(sg*.98, -1.66, -.1), (sg*.84, -1.60, .8), (sg*.50, -1.55, 1.48), (sg*.02, -1.52, 1.76)], (.11, .085, .075, .06)); fl_lash(mb, (sg*.82, -1.59, .82), (0, 0, 1), .11, 5, .022)
    w_stick(mb, R, (-.72, -1.55, 1.50), (.72, -1.55, 1.52), .075)
    w_bone(mb, R, [(0, -1.66, 1.86), (0, -1.68, 1.68), (0, -1.70, 1.52)], (.10, .12, .05))
    painted(mb, M_BONE, lambda: [ball(mb, R, (sg*.05, -1.79, 1.70), .032, '#3A2E26', .8, 6, 0, M_BONE) for sg in (-1, 1)])
    for sg in (-1, 1): w_bone(mb, R, [(sg*.04, -1.6, 1.88), (sg*.16, -1.62, 2.06), (sg*.10, -1.6, 2.26)], (.04, .035, .012))
    with tint(mb, FWOOD):
        for i in range(L3(6, 5, 3)): t = i/(L3(6, 5, 3)-1); plank(mb, R, (0, -1.45-t*.95, lerp(.20, .03, t)), (1.0-.04*(i % 2), .99/(L3(6, 5, 3)-1)*.95, .08), long=0)
    for sg in (-1, 1): w_stick(mb, R, (sg*.53, -1.3, .14), (sg*.53, -2.48, -.02), .055)
    w_snow(mb, R, [(math.cos(t)*1.68, math.sin(t)*1.75) for t in (-.55, -.05, .7, 1.5, 2.3, 3.1, 3.75)], .42, .3, .15)
    for i in range(L3(60, 24, 6)): t = R.uniform(-.6, 3.7); blade(mb, R, (math.cos(t)*1.78, math.sin(t)*1.85, 0), R.uniform(.14, .34), L3(.014, .025, .06), R.uniform(.3, .8), R.uniform(0, 6.28), 2, 1.4)
    w_end(mb, R); return mb, [((-1.6, -1.4, 0), (1.6, 1.7, 1.5), 'rot', 0), ((-1.0, -1.7, 1.4), (1.0, 1.0, 1.95), 'rot', 0)]

def floe_gut_window(R):
    """Parete di pelle e pali con finestra di budello tesa, spenta (dietro non abita nessuno), tettuccio di zolle e neve, ossa appese; 2,3 x 2 m."""
    mb = MB(); wx, z0, z1 = .66, .72, 1.58
    for x0, x1, a, b in ((-1.02, -wx, .05, 1.78), (wx, 1.02, .05, 1.78), (-wx, wx, .05, z0), (-wx, wx, z1, 1.78)):
        two_faced(mb, lambda u, v: Vector((lerp(x0, x1, u), .03*math.sin(u*7)*math.sin(v*6), lerp(a, b, v))), L3(6, 3, 1), L3(5, 3, 1), R.choice(('#7A5C42', '#846648')), lambda u, v: .84+.34*n3((u*4, v*4, x0), 1.), t=.07)
    with tint(mb, '#BFAE8E'): quad(mb, [(-wx, -.02, z0), (wx, -.02, z0), (wx, -.02, z1), (-wx, -.02, z1)], PLASTER, .9); quad(mb, [(wx, .0, z0), (-wx, .0, z0), (-wx, .0, z1), (wx, .0, z1)], PLASTER, .7)
    for a, b in (((-.34, z0), (-.30, z1)), ((.32, z0), (.36, z1)), ((-wx, 1.30), (wx, 1.34)), ((-wx, z0+.12), (.0, z1)), ((.30, z0), (wx, 1.2))): cord(mb, [Vector((a[0], -.05, a[1])), Vector((b[0], -.05, b[1]))], .018, '#7A5030')
    for x in (-wx-.05, wx+.05): w_stick(mb, R, (x, -.08, z0-.1), (x, -.08, z1+.1), .065, frost=0)
    for x in (-1.08, 1.08): w_stick(mb, R, (x, 0, -.1), (x*1.01, 0, 1.86), .13, .11)
    for z, r in ((z0-.07, .085), (z1+.09, .095), (1.82, .12)): w_stick(mb, R, (-1.25, -.11, z), (1.25, -.11, z+.02), r, frost=0); [fl_lash(mb, (sg*1.06, -.11, z), (1, 0, 0), r+.015, 5, .022) for sg in (-1, 1)]
    for i in range(L3(10, 7, 4)): x = -1.15+i*2.3/(L3(10, 7, 4)-1); moss(mb, R, (x, -.03, 1.93), R.uniform(.14, .17), R.choice(('#6E7C3A', '#85823E', '#8A6A3A')), .45, 0, .8)
    for x in (-.85, -.1, .62): snow_heap(mb, R, x, -.04, .34, .18, .08, R.uniform(-10, 10), 1.95)
    for x, l in ((-1.0, .62), (-.86, .48), (-.74, .72)):
        cord(mb, [Vector((x, -.24, 1.78)), Vector((x, -.25, 1.78-l))], .012)
        w_bone(mb, R, [(x, -.25, 1.80-l), (x+.02, -.25, 1.68-l), (x, -.25, 1.56-l)], (.045, .022, .04))
    pelt(mb, R, lambda u, v: Vector((lerp(-.85, .95, u), -.13-.05*math.sin(math.pi*v), lerp(.58, .12, v))), '#8A765C', k=14, h=.12)
    w_snow(mb, R, ((-1.1, -.2), (-.3, -.22), (.75, -.2), (1.2, .1), (-.6, .2)), .3, .18, .09)
    w_end(mb, R); return mb, [((-1.18, -.2, 0), (1.18, .15, 2.0), 'rot', 0)]

def floe_block_corner(R):
    """Angolo di muro a blocchi di neve ghiacciata (2,4 x 1,8 m, alto 1,2) con pali, traversa e uno straccio di pelle."""
    mb = MB()
    def run(x0, x1, y, rz=0):
        for r_ in range(3):
            x = x0; h = (.46, .42, .36)[r_]; z = (0, .44, .84)[r_]
            while x < x1-.1:
                w = R.uniform(.44, .70); w = x1-x if x1-x-w < .28 else w; fl_block(mb, R, (x+w/2, y+R.uniform(-.025, .025), z+h/2), w-.012, .40, h+R.uniform(-.03, .03), R.uniform(.92, 1.08)); x += w
    run(-1.2, 1.2, 0)
    with put(mb, 1.0, .20, 0, 90): run(0, 1.6, 0)
    for x, y, h in ((-1.12, -.30, 1.55), (-.05, -.30, 1.45), (.72, -.30, 1.5), (1.30, -.20, 1.65), (1.30, 1.62, 1.55)):
        w_stick(mb, R, (x, y, -.1), (x+R.uniform(-.05, .05), y, h), .065, .045, frost=0); fl_lash(mb, (x, y, 1.14), (0, 0, 1), .068, 6, .018)
    w_stick(mb, R, (-1.3, -.30, 1.12), (1.38, -.28, 1.22), .042, frost=0); w_stick(mb, R, (1.30, -.3, 1.22), (1.30, 1.72, 1.16), .042, frost=0)
    w_skin(mb, R, .50, -.36, 1.15, .36, .80, '#B89C78', .05, .3)
    for x, y in ((-.9, 0), (-.2, .02), (.5, 0), (1.0, .7), (1.0, 1.4)): snow_heap(mb, R, x, y, .30, .17, .08, R.uniform(-8, 8) if y < .1 else 90, 1.17)
    w_snow(mb, R, ((-1.1, -.35), (-.5, -.33), (.2, -.36), (.9, -.33), (1.35, .3), (1.35, 1.1), (.65, .7)), .36, .22, .12)
    for x, y in ((-.75, -.55), (.35, -.58), (1.5, .65)): stone_(mb, R, (x, y, .04), (.18, .14, .10), R.uniform(0, 180), R.choice(W_ROCKS))
    w_end(mb, R); return mb, [((-1.2, -.22, 0), (1.2, .22, 1.2), 'rot', 0), ((.8, .2, 0), (1.2, 1.8, 1.2), 'rot', 0)]

def floe_blue_ice_wall(R):
    """Muro di ghiaccio azzurro a strati, 3 m, alto fino a 1,5, con venature bianche e neve al piede."""
    mb = MB(); n, m = L3(16, 10, 6), L3(7, 5, 3); sd = R.uniform(0, 60); L = 3.0
    top = lambda u: .98+.46*u+.22*n3((u*4.2, sd, 0), 1.)
    def pt(u, v, sg):
        step = .07 if (v*3.3+.2*n3((u*3, v, sd), 1.)) % 1 > .5 else -.02
        return Vector(((u-.5)*L+.07*n3((u*7, v*3, sg), 1.), sg*(.30-.09*v+step+.11*n3((u*6, v*4, sd+sg), 1.)), -.08+v*top(u)))
    G = lambda sg: [pt(i/n, j/m, sg) for i in range(n+1) for j in range(m+1)]; V_ = G(-1)+G(1); k = (n+1)*(m+1); q = lambda i, j: i*(m+1)+j
    F = [(q(i, j), q(i+1, j), q(i+1, j+1), q(i, j+1)) for i in range(n) for j in range(m)]; F += [tuple(k+a for a in f[::-1]) for f in F]
    F += [(q(i, m), q(i+1, m), k+q(i+1, m), k+q(i, m)) for i in range(n)]+[(q(0, j), q(0, j+1), k+q(0, j+1), k+q(0, j)) for j in range(m)]+[(q(n, j+1), q(n, j), k+q(n, j), k+q(n, j+1)) for j in range(m)]
    ice_add(mb, V_, F, None, (-.1, 1.5))
    for i in range(L3(7, 4, 0)):
        u, v = R.uniform(.08, .85), R.uniform(.35, .95); P_ = []
        for j in range(4): p = pt(min(1, u+j*.045), max(.05, min(1, v-j*R.uniform(.02, .12))), -1); P_.append(p+Vector((0, -.012, 0)))
        cord(mb, P_, .008, '#E8F6FF')
    for i in range(L3(8, 5, 3)): x = R.uniform(-1.45, 1.45); h = R.uniform(.18, .48); ice_spike(mb, R, (x, R.choice((-.36, .36)), -.05), h, h*.42, (R.uniform(-.3, .3), R.uniform(-.2, .2)), n=5, zr=(-.2, h*1.4))
    w_snow(mb, R, [(x, y) for y in (-.40, .40) for x in (-1.3, -.6, .1, .8, 1.4)], .34, .2, .11)
    for x, y in ((-1.1, -.62), (.3, -.60), (1.55, -.3)): stone_(mb, R, (x, y, .04), (.17, .13, .10), R.uniform(0, 180), R.choice(W_ROCKS))
    w_end(mb, R); return mb, [((-1.5, -.35, 0), (1.5, .35, 1.4), 'rot', 0)]

def floe_drift_cairn(R):
    """Tumulo a cono di sassi scuri con legni di mare appoggiati, penne e un osso al piede; alto 1,9 m."""
    mb = MB(); z = -.04
    for r_, (rad, s_, k) in enumerate(((.56, .46, 8), (.42, .42, 6), (.30, .38, 5), (.18, .34, 4), (.06, .34, 2), (0, .30, 1), (0, .22, 1))):
        for i in range(k):
            a = 6.283*(i+.4*r_)/k; stone_(mb, R, (math.cos(a)*rad, math.sin(a)*rad, z+.11), (s_*R.uniform(1.0, 1.25), s_*.9, .25*R.uniform(.85, 1.1)), math.degrees(a)+90, R.choice(W_ROCKS))
        if r_ % 2: snow_heap(mb, R, math.cos(r_*2.2)*rad, -abs(math.sin(r_*2.2))*rad-.05, .16, .11, .06, R.uniform(0, 180), z+.20)
        z += .21
    snow_heap(mb, R, 0, 0, .15, .13, .07, 0, z+.01)
    for a, b, r in (((-1.05, -.15, -.05), (-.20, .05, 1.35), .085), ((.98, -.35, -.05), (.20, .12, 1.30), .09), ((.15, .85, -.05), (.02, .05, 1.92), .08), ((.85, .25, -.05), (.30, .15, .95), .07), ((-.75, -.45, .03), (-.30, -.15, .55), .06)): w_stick(mb, R, a, b, r, r*.6, frost=.35)
    w_stick(mb, R, (-.66, -.60, .06), (.25, -.82, .08), .06, frost=.3)
    w_bone(mb, R, [(.02, -.86, .0), (.04, -.82, .22), (.06, -.74, .44)], (.085, .045, .075))
    cord(mb, [Vector((-.62, -.09, .70)), Vector((-.68, -.22, .55)), Vector((-.68, -.24, .36))], .012)
    for i in range(3): lam(mb, Vector((-.68+i*.03, -.24, .38-i*.02)), Vector((i*.12-.12, -.05, -1)), .22, .035, hx(('#C8B8A0', '#8A6A50', '#E8E0D0')[i]), 1.2)
    w_snow(mb, R, ((-.7, .2), (.6, -.55), (.6, .5), (-.35, -.65)), .28, .2, .08)
    w_end(mb, R); return mb, [((-.75, -.7, 0), (.75, .7, 1.4), 'rot', 0)]

def floe_skin_rail(R):
    """Stenditoio alto di pelli: due cavalletti, due traverse, pelli lunghe e strisce blu appese; 2,7 m."""
    mb = MB()
    for x in (-1.22, 1.22):
        for sg in (-1, 1): w_stick(mb, R, (x+sg*.12, sg*.34, -.1), (x-sg*.10, -sg*.08, 1.75), .062, .04)
        for z in (.66, 1.50): fl_lash(mb, (x, 0, z), (0, 0, 1), .11, 6, .022)
    for z, r in ((1.50, .058), (.66, .048)): w_stick(mb, R, (-1.45, 0, z), (1.45, 0, z+.03), r)
    for x, w, h, col in ((-.95, .34, .78, '#D8CCB4'), (-.52, .26, 1.02, '#C4B49A'), (-.12, .40, .90, '#B8A488'), (.34, .28, 1.05, '#D0C4AC'), (.72, .34, .80, '#A89478'), (1.02, .18, .60, '#CCBEA4')):
        w_skin(mb, R, x, -.065, 1.54, w, h, col, .05, .28)
        if C.lod < 2: cord(mb, [Vector((x, -.075, 1.58)), Vector((x, .06, 1.55))], .015)
    for x, h in ((-.76, .72), (-.34, .50)):
        w_skin(mb, R, x, -.12, 1.30, .14, h, '#3E6090', .02, .35); cord(mb, [Vector((x, -.12, 1.28)), Vector((x, -.02, 1.52))], .01)
    cord(mb, [Vector((-1.22, -.14, .66)), Vector((-1.22, -.16, .44))], .011); w_bone(mb, R, [(-1.22, -.16, .46), (-1.22, -.17, .34), (-1.22, -.16, .24)], (.035, .065, .02))
    w_snow(mb, R, ((-1.25, -.2), (1.2, .2), (.1, .15)), .34, .24, .08)
    for i in range(L3(40, 16, 5)): x = R.choice((-1.25, 1.25)); blade(mb, R, (x+R.gauss(0, .14), R.gauss(0, .2), 0), R.uniform(.16, .36), L3(.012, .022, .05), R.uniform(.3, .8), R.uniform(0, 6.28), 2, 1.4)
    w_end(mb, R); return mb, [((-1.35, -.3, 0), (1.35, .3, 1.65), 'rot', 0)]

def floe_snow_roof(R):
    """Tettoia bassa di tronchi con spiovente coperto di neve alta e ghiaccioli sul davanti; 2,6 x 1,9 m."""
    mb = MB(); X, Y = 1.15, .80
    for x in (-X, X):
        for y, h in ((-Y, .92), (Y, 1.38)): w_stick(mb, R, (x, y, -.1), (x, y, h), .11, .095); fl_lash(mb, (x, y, h-.08), (0, 0, 1), .11, 6, .024)
        w_stick(mb, R, (x, -Y-.28, .88), (x, Y+.22, 1.46), .085); w_stick(mb, R, (x, -Y, .15), (x, Y, 1.12), .05)
    for y, z in ((-Y, .92), (0, 1.16), (Y, 1.40)): w_stick(mb, R, (-X-.28, y, z), (X+.28, y, z), .09)
    deck = lambda u, v: Vector((lerp(-X-.18, X+.18, u), lerp(-Y-.24, Y+.18, v), lerp(.98, 1.50, v)))
    two_faced(mb, deck, L3(8, 4, 2), L3(5, 3, 1), '#7A5C42', lambda u, v: .8+.3*n3((u*6, v*3, 1), 1.), t=.04)
    two_faced(mb, lambda u, v: Vector((lerp(-X, X, u), Y+.07+.03*math.sin(u*13), lerp(1.36, .10, v))), L3(10, 5, 2), L3(5, 3, 1), '#6E5038', lambda u, v: .8+.3*n3((u*5, v*4, 6), 1.), t=.03)
    def snow(u, v):
        e = max(0, min(1, u*9, (1-u)*9, v*7, (1-v)*7))**.5
        return deck(u, v)+Vector((0, 0, .03+e*(.22+.08*n3((u*4, v*4, 2), 1.))))
    with tint(mb, W_SNOW): sheet(mb, snow, L3(20, 12, 7), L3(12, 8, 4), PLASTER, lambda u, v: .9+.1*n3((u*7, v*7, 3), 1.))
    for i in range(L3(24, 14, 5)):
        x = lerp(-X-.14, X+.14, (i+R.uniform(.1, .9))/L3(24, 14, 5)); h = R.uniform(.12, .48); ice_spike(mb, R, (x, -Y-.25, 1.0), -h, R.uniform(.026, .046), n=4, zr=(1.0-h, 1.05))
    w_snow(mb, R, ((-X, -Y), (X, -Y), (X+.1, .3), (-X-.1, .4)), .32, .22, .09)
    w_end(mb, R); return mb, [((x-.12, y-.12, 0), (x+.12, y+.12, h), 'rot', 0) for x in (-X, X) for y, h in ((-Y, .92), (Y, 1.38))]+[((-1.35, -1.05, .95), (1.35, 1.0, 1.8), 'rot', 0)]

def w_bush(mb, R, trunk, cols, n_, leaf, mot=None):
    """Arbusto a rami: legno, ciuffi di foglie sulle punte; restituisce le curve dei rami."""
    out = []
    for i in range(n_):
        a = 2.4*i+R.uniform(-.3, .3); r = R.uniform(.22, .62); h = R.uniform(.50, 1.0)*(1.1-r*.45)
        Q = painted(mb, M_WOOD, lambda: stalk(mb, R, [(R.uniform(-.06, .06), R.uniform(-.06, .06), -.04), (math.cos(a+.8)*r*.3, math.sin(a+.8)*r*.3, h*.45), (math.cos(a-.2)*r*.7, math.sin(a-.2)*r*.7, h*.66), (math.cos(a)*r, math.sin(a)*r, h)], .048 if trunk != 'birch' else .038, .008, R.choice((DEAD, DEAD_D)) if trunk != 'birch' else '#DED8C8'))
        for t in (.62, .80, 1.): leaf_tuft(mb, R, Q[int(t*(len(Q)-1))], cols, leaf, (.055, .10), .033, .12)
        out.append(Q)
    return out

def floe_willow_red(R):
    """Salice nano contorto, foglie verdi e ruggine, su terra con chiazze di neve; 1,5 m."""
    mb = MB(); w_bush(mb, R, 'willow', ('#5E7434', '#76883C', '#8A9444', '#B0602A', '#9C4424'), L3(11, 8, 5), 24)
    for x, y, s_ in ((0, 0, 1.0), (.4, -.2, .6), (-.35, .2, .7)): stone_(mb, R, (x, y, -.02), (.6*s_, .48*s_, .10), R.uniform(0, 180), '#6A5A4A')
    w_snow(mb, R, ((-.55, -.25), (.35, -.5), (.55, .3), (-.15, .5)), .28, .18, .06)
    for i in range(L3(36, 14, 4)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.6+R.gauss(0, .06), math.sin(a)*.5, 0), R.uniform(.12, .28), L3(.012, .022, .05), R.uniform(.3, .9), R.uniform(0, 6.28), 2, 1.45)
    w_end(mb, R); return mb, []

def floe_birch_gold(R):
    """Betulla nana: fusti chiari segnati di scuro, chioma giallo oro, su neve; 1,4 m."""
    mb = MB()
    for Q in w_bush(mb, R, 'birch', ('#D8B428', '#E8CC3C', '#B89C24', '#A8A834', '#F0DC68'), L3(11, 8, 6), 22):
        if C.lod == 0:
            for j in range(2, len(Q)//2, 2): p = Q[j]; d = (Q[j+1]-Q[j-1]).normalized(); r_ = .038*(1-j/len(Q))+.006; e = d.orthogonal().normalized(); f_ = d.cross(e); cord(mb, [p+(e*math.cos(g)+f_*math.sin(g))*r_ for g in (0, 1.6, 3.2)], .007, '#2E2A28')
    w_snow(mb, R, ((0, 0), (-.45, -.15), (.45, -.2), (.3, .35), (-.3, .35)), .34, .24, .09)
    for x, y in ((-.55, -.3), (.6, .1)): stone_(mb, R, (x, y, .03), (.24, .19, .14), R.uniform(0, 180), R.choice(W_ROCKS))
    for i in range(L3(30, 12, 4)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.45, math.sin(a)*.4, .03), R.uniform(.10, .24), L3(.012, .022, .05), R.uniform(.3, .9), R.uniform(0, 6.28), 2, 1.4)
    w_end(mb, R); return mb, []

def floe_saxifrage(R):
    """Cuscino di sassifraga viola su un dosso di neve e roccia; 1,3 m."""
    mb = MB()
    with tint(mb, W_SNOW): boulder(mb, R, (0, 0, -.08), (1.35, 1.05, .52), rough=.07)
    for x, y, z, s_ in ((.50, -.36, .08, .32), (.66, -.08, .08, .24), (.24, -.53, .01, .24), (-.64, .24, .01, .22)): stone_(mb, R, (x, y, z), (s_, s_*.8, s_*.7), R.uniform(0, 180), R.choice(W_ROCKS))
    n_ = L3(46, 26, 12)
    for i in range(n_):
        a = 2.4*i; q = math.sqrt(i/n_); c = Vector((-.14+math.cos(a)*q*.40, .02+math.sin(a)*q*.31, .30+.14*(1-q*q))); leaf_tuft(mb, R, c, ('#4C6438', '#5E7442', '#7A6A40'), 9, (.035, .06), .022, .04)
        for j in range(L3(4, 2, 1)):
            f = c+Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), R.uniform(.05, .13))); col = hx(R.choice(('#9A58B8', '#B874CC', '#7E3E9C', '#CC90D8')))
            for k in range(L3(5, 4, 3)): g = 6.283*k/L3(5, 4, 3); lam(mb, f, Vector((math.cos(g), math.sin(g), .5)), L3(.038, .045, .07), L3(.017, .022, .04), col, 1.25, Vector((0, 0, 1)))
    w_end(mb, R); return mb, []

def w_patch(mb, R, c, ax, ay, r, col):
    """Chiazza lobata di lichene appoggiata su un piano."""
    n = L3(16, 11, 7); c = Vector(c); sd = R.uniform(0, 90); K = hx(col); nz = ax.cross(ay).normalized(); o = getattr(mb, 't', None); mb.t = None
    P_ = [c+(ax*math.cos(6.283*i/n)+ay*math.sin(6.283*i/n))*r*max(.35, 1+1.3*n3((math.cos(6.283*i/n)*2.4, math.sin(6.283*i/n)*2.4, sd), 1.)) for i in range(n)]
    mb.add([c+nz*.014]+P_, [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5, .5)]*(n+1), [tuple(z*1.3 for z in K)]+[tuple(z*.85 for z in K)]*n, mat=2, smooth=False); mb.t = o

def floe_lichen_crag(R):
    """Blocchi di basalto grigio azzurro accatastati, coperti di lichene arancio e giallo; 1,6 m."""
    mb = MB(); X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    for x, y, h, w, rz in ((-.45, .05, .52, .48, 8), (-.05, .28, .92, .50, -6), (.40, .15, .74, .46, 12), (.02, -.22, .48, .44, -12), (.48, -.25, .34, .40, 5), (-.50, -.32, .26, .36, -20), (-.3, .35, .66, .38, 20)):
        sx, sy = w, w*.85
        with put(mb, x, y, 0, rz):
            with tint(mb, R.choice(('#66748A', '#57647C', '#74849A'))):
                b = L3(.05, .04, .03); V_ = [Vector((i*sx/2+R.uniform(-.03, .03), j*sy/2+R.uniform(-.03, .03), -.1 if k < 0 else h+R.uniform(-.04, .05))) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                F = [(0, 3, 2, 1), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]
                mb.add(V_, F, [uv(PLASTER, .2+.6*(i % 4 in (1, 2)), .2+.6*(i > 3)) for i in range(8)], [.62]*4+[1.12]*4, smooth=False)
            col = R.choice(('#D8701C', '#E08A20', '#C25A14', '#E4B424'))
            w_patch(mb, R, (R.uniform(-.06, .06), R.uniform(-.05, .05), h+.045), X_, Y_, w*.33, col)
            if R.random() < .75: w_patch(mb, R, (R.uniform(-.1, .1), -sy/2-.035, h*R.uniform(.55, .8)), X_, Z_, w*.25, R.choice(('#D8701C', '#E4B424', '#C25A14')))
    for i in range(L3(10, 6, 3)): a = R.uniform(0, 6.28); moss(mb, R, (math.cos(a)*.72, math.sin(a)*.52, .02), R.uniform(.08, .14), R.choice(('#8A6A24', '#A07A28')), .7, 0, .8)
    w_snow(mb, R, ((-.7, -.2), (.3, -.5), (.75, .15), (-.1, .6)), .26, .18, .07)
    for i in range(L3(40, 16, 5)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.78+R.gauss(0, .05), math.sin(a)*.58, 0), R.uniform(.12, .28), L3(.012, .022, .05), R.uniform(.3, .9), R.uniform(0, 6.28), 2, 1.4)
    w_end(mb, R); return mb, [((-.75, -.5, 0), (.75, .55, .9), 'rot', 0)]

def floe_warm_moss(R):
    """Dosso di rocce calde coperto di muschio verde vivo e foglie, con pozza d'acqua sul davanti; 2,1 m."""
    mb = MB()
    for x, y, z, sx, sy, sz in ((-.45, .15, -.05, .75, .65, .42), (.15, .20, -.05, .90, .75, .60), (.62, .10, -.05, .60, .55, .40), (-.15, -.20, -.05, .60, .45, .30), (-.75, -.05, -.05, .45, .40, .25), (.35, -.22, -.05, .42, .36, .24)):
        stone_(mb, R, (x, y, z), (sx, sy, sz), R.uniform(0, 180), R.choice(('#6A5448', '#7A6054', '#54443C')))
    for x, y, z, s_ in ((-.45, .15, .34, .17), (-.15, .25, .50, .17), (.20, .22, .54, .17), (.42, .12, .46, .16), (.68, .12, .32, .16), (-.68, .0, .20, .15), (-.20, -.18, .26, .14), (.05, .0, .48, .16), (.45, -.2, .2, .12)):
        moss(mb, R, (x, y, z), s_, R.choice(('#5E8A2C', '#74A034', '#4A7430')), .55, 0, .9)
        leaf_tuft(mb, R, Vector((x+R.uniform(-.1, .1), y+R.uniform(-.1, .1), z+.08)), ('#4E8434', '#6AA040', '#3A6A2C'), 12, (.05, .09), .032, .07)
    o = getattr(mb, 't', None); mb.t = None; n = L3(24, 14, 8); K = hx('#3E9CB8')
    ring = [Vector((.22+math.cos(6.283*i/n)*.70*(1+.3*n3((i*.6, 0, 3), 1.)), -.50+math.sin(6.283*i/n)*.30*(1+.3*n3((i*.6, 5, 3), 1.)), .022)) for i in range(n)]
    mb.add([Vector((.22, -.50, .024))]+ring, [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5, .5)]*(n+1), [tuple(z*.9 for z in K)]+[tuple(min(1.6, z*1.6) for z in K)]*n, mat=2, smooth=False); mb.t = o
    for i in range(0, n, L3(2, 2, 2)): p = ring[i]; stone_(mb, R, (p.x*1.02, p.y-.01 if p.y < -.5 else p.y, .0), (.14, .11, .08), R.uniform(0, 180), R.choice(W_ROCKS))
    w_snow(mb, R, ((-.75, -.35), (.95, -.25), (-.3, -.55)), .24, .16, .05)
    w_end(mb, R); return mb, [((-.85, -.2, 0), (.85, .5, .55), 'rot', 0)]

def floe_kelp_ice(R):
    """Mucchio di alghe brune con vesciche, gettato su lastre di ghiaccio; 1,8 m."""
    mb = MB()
    for x, y, rx, ry in ((-.35, .1, .55, .45), (.4, .05, .50, .42), (.0, -.35, .42, .30)): ice_slab(mb, R, x, y, rx, ry, .02+R.uniform(0, .02), .12, R.uniform(0, 180), 0, False)
    n_ = L3(30, 20, 11)
    for i in range(n_):
        a = 2.4*i+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); h = R.uniform(.30, .80); L = R.uniform(.55, .95); sd = R.uniform(0, 9); P_ = [d*.04+Vector((0, 0, .10))]
        P_ += [d*L*.25+Vector((0, 0, h)), d*L*.55+Vector((0, 0, h*.55)), d*L*.80+Vector((0, 0, .13)), d*L+Vector((-d.y*.15, d.x*.15, .09)), d*L*1.06+Vector((-d.y*.02, d.x*.02, R.uniform(.09, .2)))]
        Q = catmull(P_, L3(15, 8, 5)); m = len(Q)-1; vs = []
        for j, p in enumerate(Q):
            t = (Q[min(j+1, m)]-Q[max(j-1, 0)]).normalized(); s_ = t.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((-d.y, d.x, 0)); w = .048*(1-.7*(j/m)**2)*(1+.3*math.sin(j*1.9+sd))
            vs += [p-s_*w, p+Vector((0, 0, w*.45)), p+s_*w]
        K = hx(R.choice(('#4A4418', '#5C5220', '#3A3614', '#6A5A22'))); o = getattr(mb, 't', None); mb.t = None
        mb.add(vs, [(j*3+k, j*3+k+1, j*3+k+4, j*3+k+3) for j in range(m) for k in (0, 1)], [uv(PLASTER, .5, .5)]*len(vs), [tuple(z*(1.35 if v % 3 == 1 else .85) for z in K) for v in range(len(vs))], mat=2, smooth=False); mb.t = o
    for i in range(L3(20, 12, 5)):
        a = 2.4*i; q = .28*math.sqrt(i/L3(20, 12, 5)); ball(mb, R, (math.cos(a)*q, math.sin(a)*q, .20+.30*(1-q*3)+R.uniform(0, .05)), R.uniform(.05, .08), R.choice(('#55501C', '#6A6024', '#46421A')), 1.0, L3(9, 7, 5))
    w_snow(mb, R, ((-.6, -.2), (.55, .25), (.15, -.5)), .2, .14, .05)
    w_end(mb, R); return mb, []

def floe_icicle_ledge(R):
    """Sperone di roccia e terra con radici, neve in cima e una frangia di ghiaccioli; alto 1,8 m."""
    mb = MB()
    for x, y, z, sx, sy, sz in ((.30, .25, -.1, .80, .70, .85), (.26, .24, .55, .75, .65, .75), (.0, .05, 1.20, 1.50, 1.05, .46), (.35, .2, 1.05, .9, .7, .4)):
        stone_(mb, R, (x, y, z), (sx, sy, sz), R.uniform(-15, 15), R.choice(('#4E4650', '#5A525A', '#443E4A')))
    stone_(mb, R, (0, 0, 1.55), (1.55, 1.10, .16), 0, '#5E4A38')
    for i in range(L3(9, 6, 3)): snow_heap(mb, R, R.uniform(-.55, .55), R.uniform(-.32, .32), R.uniform(.22, .40), R.uniform(.16, .28), R.uniform(.06, .11), R.uniform(0, 180), 1.66)
    for i in range(L3(9, 6, 3)):
        a = R.uniform(0, 6.28); p = Vector((math.cos(a)*.25, math.sin(a)*.2, 1.74)); q = Vector((math.cos(a)*.78, math.sin(a)*.56, 1.62+R.uniform(-.05, .08))); stalk(mb, R, [p, p.lerp(q, .5)+Vector((0, 0, .07)), q, q+Vector((0, 0, -R.uniform(.1, .35)))], .030, .006, DEAD_D)
    k = L3(26, 15, 7)
    for i in range(k):
        t = math.pi*(1.02+.96*(i+R.uniform(.1, .9))/k); x, y = math.cos(t)*.70, math.sin(t)*.50; h = R.uniform(.20, 1.0); ice_spike(mb, R, (x, y, 1.50), -h, R.uniform(.035, .075), n=L3(5, 4, 4), zr=(1.5-h, 1.55))
    ice_spike(mb, R, (-.42, -.50, -.03), .30, .08, n=6, zr=(-.1, .4)); stone_(mb, R, (-.10, -.58, .03), (.28, .22, .09), R.uniform(0, 180), '#66707C')
    w_snow(mb, R, ((-.4, -.45), (.55, -.1), (.3, .6), (.7, .35)), .30, .2, .08)
    w_end(mb, R); return mb, [((-.1, -.1, 0), (.72, .6, 1.3), 'rot', 0), ((-.75, -.52, 1.3), (.75, .55, 1.75), 'rot', 0)]

def floe_vertebra(R):
    """Vertebra di balena piantata nella neve: anello, disco, apofisi; 1,4 m."""
    mb = MB(); cz = .48
    ring = lambda a, r=.27: (math.cos(a)*r*1.05, .08+.05*math.sin(a), cz+math.sin(a)*r)
    w_bone(mb, R, [ring(6.283*i/10) for i in range(11)], (.105,)*11)
    for a, L, r in ((.30, .46, .085), (2.84, .46, .085), (1.57, .34, .09), (.95, .25, .06), (2.19, .25, .06)):
        p, q = Vector(ring(a)), Vector(ring(a, .27+L)); q.y += R.uniform(-.04, .04); w_bone(mb, R, [p, p.lerp(q, .6), q, q+(q-p).normalized()*.04], (r*1.25, r*.75, r, r*.45))
    painted(mb, M_BONE, lambda: ball(mb, R, (0, -.02, .19), .27, '#D8CCB0', .9, L3(20, 12, 8), .03, M_BONE)) if C.lod == 2 else None
    with put(mb, 0, -.06, .17, 0, 78), tint(mb, TUSK): lathe(mb, [(0, -.11, .8), (.27, -.11, .75), (.31, -.05, 1.0), (.27, .0, .8), (.30, .09, 1.15), (.24, .13, 1.0), (0, .11, .95)], PLASTER, n=L3(22, 13, 8))
    for i in range(L3(9, 6, 3)): a = R.uniform(0, 6.28); moss(mb, R, (math.cos(a)*.62, math.sin(a)*.42, .02), R.uniform(.07, .12), R.choice(('#7A7C38', '#8A7030')), .6, 0, .8)
    w_snow(mb, R, ((0, 0), (-.45, -.2), (.45, -.15), (.2, .35), (-.35, .3)), .32, .22, .08)
    for x, y in ((-.55, -.38), (.62, -.3), (.25, -.55)): stone_(mb, R, (x, y, .03), (.14, .11, .08), R.uniform(0, 180), R.choice(W_ROCKS))
    for i in range(L3(36, 14, 4)): blade(mb, R, (.6+R.gauss(0, .08), .15+R.gauss(0, .08), .03), R.uniform(.14, .34), L3(.012, .022, .05), R.uniform(.3, .9), R.uniform(0, 6.28), 2, 1.45)
    w_end(mb, R); return mb, [((-.55, -.3, 0), (.55, .25, .9), 'rot', 0)]

FLOE_WALLS = {n_: no_skirt(f_) for n_, f_ in (("floe_turf_wall", floe_turf_wall), ("floe_hide_dome", floe_hide_dome), ("floe_gut_window", floe_gut_window), ("floe_block_corner", floe_block_corner), ("floe_blue_ice_wall", floe_blue_ice_wall),
                                                  ("floe_drift_cairn", floe_drift_cairn), ("floe_skin_rail", floe_skin_rail), ("floe_snow_roof", floe_snow_roof), ("floe_willow_red", floe_willow_red), ("floe_birch_gold", floe_birch_gold),
                                                  ("floe_saxifrage", floe_saxifrage), ("floe_lichen_crag", floe_lichen_crag), ("floe_warm_moss", floe_warm_moss), ("floe_kelp_ice", floe_kelp_ice), ("floe_icicle_ledge", floe_icicle_ledge), ("floe_vertebra", floe_vertebra))}
