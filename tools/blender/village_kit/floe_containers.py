# ---------- The Floe: contenitori e zaini (tavola concept 181): cassa-slitta, forzieri con gli angoli d'osso, slitta di vimini, zaino, sacchi e otri, secchi, rotolo
SACK_C, WOOD_B, WOOD_D, LEATH, FL_TUFT = ('#8C7A64', '#7A5A3E', '#C8C0B0'), ('#8A6440', '#7A5636', '#9A7048'), '#5E4230', '#4A3222', '#C8BEAC'
def fur_ring(mb, R, c, r, n=40, l=.07, col=FL_TUFT):
    if C.lod: return
    c = Vector(c)
    for i in range(n):
        a = 6.2832*(i+R.uniform(-.3, .3))/n; d = Vector((math.cos(a), math.sin(a), 0)); lam(mb, c+d*r, d*.8+Vector((0, 0, R.uniform(-1.0, -.3))), l*R.uniform(.7, 1.2), l*.28, hx(col), R.uniform(.9, 1.15))
def stitches(mb, c, u, v, w, h, col='#B8A888'):
    """Toppa cucita: rettangolo sul piano u,v con i punti attorno."""
    if C.lod: return
    c, u, v = Vector(c), Vector(u).normalized(), Vector(v).normalized()
    for i in range(14):
        t = i/14*4; k = int(t); f = t-k
        p, d = [(c+u*w*(f-.5)-v*h*.5, v), (c+u*w*.5+v*h*(f-.5), u), (c+u*w*(.5-f)+v*h*.5, v), (c-u*w*.5+v*h*(.5-f), u)][k]
        cord(mb, [p-d*.018, p+d*.018], .0045, col)
def toggle(mb, R, p, w=.06):
    p = Vector(p); painted(mb, M_BONE, lambda: bone(mb, R, [p-Vector((w, 0, 0)), p, p+Vector((w, 0, 0))], (w*.34, w*.18, w*.34), TUSK, seg=2))
def fl_sack(mb, R, x, y, z, r, h, col, neck=True, flap=None, ruff=False, patch=True):
    sd = R.uniform(0, 90)
    pr = [(0, 0, .6), (r*.82, .015, .75), (r, h*.22, 1.0), (r*.93, h*.45, 1.1), (r*.62, h*.66, 1.0), (r*.24, h*.78, .8), (r*.20, h*.82, .7)]
    pr += [(r*.36, h*.93, 1.0), (r*.30, h, .9), (0, h*.93, .5)] if neck else [(0, h*.86, .9)]
    with tint(mb, col): lathe(mb, pr, PLASTER, (x, y, z), n=L3(18, 11, 7))
    cord(mb, [Vector((x+math.cos(6.2832*i/12)*r*.25, y+math.sin(6.2832*i/12)*r*.25, z+h*.80)) for i in range(13)], r*.055, LEATH)
    cord(mb, [Vector((x+r*.1, y-r*.26, z+h*.80)), Vector((x+r*.22, y-r*.90, z+h*.55)), Vector((x+r*.30, y-r*1.02, z+h*.24))], r*.04, LEATH)
    if ruff: fur_ring(mb, R, (x, y, z+h*.79), r*.34, 36, r*.45)
    if flap:
        f = lambda u, v: (lambda a, k: Vector((x+math.cos(a)*r*k, y+math.sin(a)*r*k, z+h*lerp(.40+.22*abs(u-.5)*2, .76, v))))(lerp(-2.4, -.75, u), lerp(1.02, .30, v**2.2))
        pelt(mb, R, f, flap, k=6, h=r*.3); toggle(mb, R, (x, y-r*1.03, z+h*.46), r*.24)
    if patch and C.lod == 0:
        a = -1.9; p = (x+math.cos(a)*r*1.0, y+math.sin(a)*r*1.0, z+h*.26); stitches(mb, p, (-math.sin(a), math.cos(a), 0), (0, 0, 1), r*.45, r*.36)
def roll(mb, R, c, l, r, col, fur=True, rz=0, straps=2):
    """Coperta arrotolata con la spirale sulle testate e i lacci."""
    c = Vector(c); m = Matrix.Rotation(math.radians(rz), 3, 'Z'); X, Y, Z = m @ Vector((1, 0, 0)), m @ Vector((0, 1, 0)), Vector((0, 0, 1)); n = L3(16, 11, 7)
    with tint(mb, col): sheet(mb, lambda u, v: c+X*l*(v-.5)+(Y*math.cos(6.2832*u)+Z*math.sin(6.2832*u))*r*(1+.03*math.sin(u*31+v*9)), n, L3(8, 4, 2), PLASTER, lambda u, v: .9+.2*n3((u*7, v*11, r*40), 1.))
    for sg in (-1, 1):
        o = c+X*sg*l*.5
        with tint(mb, col): sheet(mb, lambda u, v: o+X*sg*.012*(1-v)+(Y*math.cos(6.2832*u*sg)+Z*math.sin(6.2832*u*sg))*r*v, n, 2, PLASTER, lambda u, v: .72)
        if C.lod == 0: cord(mb, [o+X*sg*.018+(Y*math.cos(t)+Z*math.sin(t))*r*.86*t/15.7 for t in (15.7*i/40 for i in range(41))], r*.07, '#2A2420' if not fur else '#8A8478')
    for k in range(straps):
        o = c+X*l*(-.27+.54*k/max(1, straps-1))
        cord(mb, [o+(Y*math.cos(t)+Z*math.sin(t))*r*1.05 for t in (6.2832*i/14 for i in range(15))], r*.10, LEATH)
        if fur and C.lod == 0:
            for i in range(26): t = 6.2832*i/26; d = Y*math.cos(t)+Z*math.sin(t); lam(mb, o+d*r*1.03, d+X*R.uniform(-.8, .8), r*.35, r*.11, hx(FL_TUFT), R.uniform(.9, 1.15))
def coffer(mb, R, x, y, z, w, d, h, ice=True, lid=0, cloth=True, green=False):
    """Forziere di assi con quattro cantonali d'osso, fascia di panno blu, ghiaccio tra le assi, cinghie e alamaro."""
    for sg in (-1, 1):
        for i in range(3):
            zz = z+h*(i+.5)/3
            with tint(mb, R.choice(WOOD_B)): plank(mb, R, (x, y+sg*(d*.5-.03), zz), (w-.06, .06, h/3*1.02), long=0)
            with tint(mb, R.choice(WOOD_B)): plank(mb, R, (x+sg*(w*.5-.03), y, zz), (.06, d-.10, h/3*1.02), long=1)
    with tint(mb, WOOD_D): plank(mb, R, (x, y, z+.03), (w-.08, d-.08, .06), long=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x+sx*w*.5, y+sy*d*.5
            painted(mb, M_BONE, lambda: bone(mb, R, [(cx, cy, z-.01), (cx-sx*.012, cy-sy*.012, z+h*.22), (cx-sx*.012, cy-sy*.012, z+h*.78), (cx, cy, z+h+.02)], (w*.066, w*.034, w*.034, w*.066), TUSK, seg=4))
    lz = z+h+.045; hinge = Vector((x, y+d*.5, z+h))
    with put(mb, hinge.x, hinge.y, hinge.z, 0, -lid, 0):
        for i in range(4):
            with tint(mb, R.choice(WOOD_B)): plank(mb, R, (0, -d+d*(i+.5)/4, .045), (w+.04, d/4*.99, .085), long=0)
        for sx in (-1, 1):
            cord(mb, [Vector((sx*w*.28, 0, .10)), Vector((sx*w*.28, -d*.5, .11)), Vector((sx*w*.28, -d-.015, .09)), Vector((sx*w*.28, -d-.02, -.04))], .022, LEATH)
            for sy in (0, -1): painted(mb, M_BONE, lambda: bone(mb, R, [(sx*(w*.5+.015), sy*d, .08), (sx*(w*.5-w*.14), sy*d, .10)], (w*.040, w*.028), TUSK, seg=2))
    for sx in (-1, 1):
        cord(mb, [Vector((x+sx*w*.28, y-d*.5-.02, z+h*.02)), Vector((x+sx*w*.28, y-d*.5-.025, z+h*.95))], .022, LEATH)
    if not lid:
        for i in range(2): painted(mb, M_BONE, lambda: bone(mb, R, [(x+(i-.5)*.09, y-d*.5-.055, lz+.01), (x+(i-.5)*.09, y-d*.5-.060, z+h*.62)], (.028, .020), TUSK, seg=3))
        cord(mb, [Vector((x-.07, y-d*.5-.082, z+h*.76)), Vector((x+.07, y-d*.5-.082, z+h*.76))], .016, LEATH)
    else:
        cloth_on(mb, R, x, y, z+h*.82, w*.82, d*.80, DEEP, 0, 7)
        for k in range(3): roll(mb, R, (x+(k-1)*w*.24, y+.02, z+h*.86), d*.62, h*.13, (DEEP, '#2E4A80', DEEP)[k], fur=False, rz=90, straps=0)
    if cloth:
        for sx in (-.24, .24):
            f = lambda u, v: Vector((x+sx*w+(u-.5)*w*.34*(.25+.75*v), y-d*.5-.032-.006*math.sin(u*9), z+h*(.30+.66*v-.0*u)))
            pelt(mb, R, f, DEEP, k=4, h=.06)
    if ice and C.lod < 2:
        for k in range(5):
            cube_ice(mb, R, x+R.uniform(-.12, .12), y-d*.5-.045, z+h*R.uniform(.12, .40), R.uniform(.07, .13), R.uniform(-30, 30))
    if green:
        for k in range(4): lam(mb, Vector((x+w*.38+k*.015, y-d*.5-.05, z+h*.45)), Vector((R.uniform(-.3, .5), -.4, R.uniform(.3, 1))), .16, .03, hx(MINT), 1.6)
def runners(mb, R, x, w, d, col=WOOD_D):
    for sy in (-1, 1):
        y = sy*d*.5
        woody(mb, R, [(x-w*.62, y, .30), (x-w*.54, y, .10), (x-w*.36, y, .035), (x+w*.36, y, .035), (x+w*.54, y, .10), (x+w*.62, y, .28)], .050, .046, col, n=9, tip=False)
        for sx in (-.30, .30): woody(mb, R, [(x+sx*w, y, .05), (x+sx*w, y*.94, .20)], .048, .040, WOOD_B[1], n=8, tip=False); fl_lash(mb, (x+sx*w, y, .06), (1, 0, 0), .062, 4, .012)
def floe_sled_chest(R):
    """Cassa-slitta, 1,9 m: forziere grande su due pattini, pelliccia e due coperte arrotolate sopra, fagotti appesi ai fianchi."""
    mb = MB(); runners(mb, R, 0, 1.9, .84)
    coffer(mb, R, 0, 0, .20, 1.46, .86, .56, green=True)
    pelt(mb, R, lambda u, v: Vector((lerp(.04, .80, u), lerp(-.46, .46, v), .852-max(0, u-.86)*1.6-.02*math.sin(u*7+v*5))), '#A89E90', k=10, h=.11)
    roll(mb, R, (.52, .16, 1.00), .66, .135, DEEP, rz=90); roll(mb, R, (.24, -.06, .965), .50, .105, DEEP, rz=82)
    for sx in (-1, 1):
        fl_sack(mb, R, sx*.88, -.24, .20, .17, .44, SACK_C[0], neck=False, flap=SACK_C[1] if sx > 0 else None)
        roll(mb, R, (sx*.86, -.24, .66), .30, .075, SACK_C[0], fur=False, rz=90)
        cord(mb, sag((sx*.74, -.42, .76), (sx*.88, -.34, .62), .03), .012, LEATH)
    for k in range(3): cube_ice(mb, R, .86+.10*k, -.62+.05*k, .02, .08+.02*(k % 2), 20*k)
    return mb, [((-1.1, -.48, 0), (1.1, .48, .95), 'rot', 0)]
def floe_chests(R):
    """Due forzieri: uno chiuso con la maniglia di corda e ossa, uno aperto con le coperte dentro."""
    mb = MB()
    coffer(mb, R, -.62, .06, .06, 1.02, .62, .44)
    cord(mb, [Vector((-.62+.26*math.cos(a), .06, .60+.12*math.sin(a))) for a in (math.pi*i/8 for i in range(9))], .030, '#6E5238')
    for sg in (-1, 1): toggle(mb, R, (-.62+sg*.27, .06, .60), .07)
    coffer(mb, R, .72, -.08, .04, .90, .60, .38, ice=False, lid=62, cloth=False)
    return mb, [((-1.16, -.3, 0), (-.08, .42, .66), 'rot', 0), ((.24, -.42, 0), (1.2, .28, .5), 'rot', 0)]
def floe_pack_sled(R):
    """Slitta a culla di rami intrecciati, 1,7 m, carica di pelli e fagotti."""
    mb = MB(); runners(mb, R, 0, 1.7, .70)
    def side(t, k, sy):
        x = lerp(-.72, .72, t); return Vector((x, sy*(.30+.08*k)*(1-.20*abs(t-.5)*2), .18+.14*k+.16*(abs(t-.5)*2)**2.2*(.4+k*.5)))
    for sy in (-1, 1):
        for i in range(4): woody(mb, R, [side(t/8, i/1.6, sy) for t in range(9)], .030 if i < 3 else .045, .028 if i < 3 else .042, WOOD_B[i % 3], n=8, tip=False)
        for i in range(9):
            t = i/8; woody(mb, R, [side(t, -.1, sy*1.04), side(t, .9, sy*1.04), side(t, 1.95, sy*1.02)], .022, .020, WOOD_D, n=7, tip=False)
    for t in (0, 1):
        for k in (0, .9, 1.9):
            a, b = side(t, k, -1), side(t, k, 1); woody(mb, R, [a, (a+b)*.5+Vector((0, 0, .05)), b], .034, .032, WOOD_B[1], n=8, tip=False)
        for sy in (-1, 1): toggle(mb, R, side(t, 1.95, sy)+Vector((0, sy*.02, .03)), .07)
    for i in range(6):
        with tint(mb, R.choice(WOOD_B)): plank(mb, R, (0, -.25+.10*i, .20), (1.30, .095, .035), long=0)
    fl_cushion(mb, R, (-.08, 0, .33), 1.18, .58, .24, '#8E8272', 260)
    roll(mb, R, (-.48, 0, .53), .52, .12, DEEP, rz=90); roll(mb, R, (.34, .08, .52), .44, .11, SACK_C[0], fur=False, rz=8)
    fl_sack(mb, R, .04, -.10, .38, .15, .36, SACK_C[1], flap=None, patch=True)
    pelt(mb, R, lambda u, v: Vector((lerp(.12, .46, u)+(.5-u)*.16*(1-v), -.44-.02*math.sin(u*6), lerp(.14, .52, v)-.10*(1-v)*(1-abs(u-.5)*2))), DEEP, k=4, h=.07); toggle(mb, R, (.29, -.47, .40), .06)
    return mb, [((-1.05, -.42, 0), (1.05, .42, .66), 'rot', 0)]
def floe_backpack(R):
    """Zaino da viaggio appoggiato a terra: sacca di pelliccia, coperta arrotolata in cima, spallacci e tasche."""
    mb = MB()
    fl_cushion(mb, R, (0, 0, .34), .52, .34, .64, '#A89C88', 260)
    for sx in (-1, 1): fl_sack(mb, R, sx*.31, -.02, .02, .11, .34, SACK_C[0], neck=False, flap=SACK_C[1])
    fl_sack(mb, R, 0, -.19, .06, .14, .34, SACK_C[1], neck=False, flap=DEEP)
    roll(mb, R, (0, .0, .76), .70, .125, '#D8D4C8')
    for sx in (-1, 1):
        cord(mb, [Vector((sx*.15, .02, .86)), Vector((sx*.16, -.22, .72)), Vector((sx*.17, -.25, .40))], .022, LEATH)
        cord(mb, [Vector((sx*.14, .14, .66)), Vector((sx*.22, .34, .44)), Vector((sx*.21, .32, .14)), Vector((sx*.15, .15, .08))], .030, LEATH)
    f = lambda u, v: Vector((lerp(-.16, .16, u), -.215-.03*math.sin(u*3.14), lerp(.40+.08*abs(u-.5), .64, v)))
    pelt(mb, R, f, DEEP, k=4, h=.06); toggle(mb, R, (0, -.26, .50), .05)
    return mb, [((-.45, -.35, 0), (.45, .38, .9), 'rot', 0)]
def floe_sacks(R):
    """Tre sacchi rattoppati e due otri col tappo di sughero, in gruppo."""
    mb = MB()
    fl_sack(mb, R, -.62, .10, 0, .29, .72, SACK_C[0], flap=DEEP, ruff=True)
    fl_sack(mb, R, -.10, -.14, 0, .23, .42, SACK_C[1], neck=False, flap=SACK_C[1])
    fl_sack(mb, R, -.20, .30, 0, .19, .50, SACK_C[2])
    for x, y, r, h, col in ((.38, .06, .28, .68, DEEP), (.84, -.14, .20, .70, '#8C7454')):
        with tint(mb, col): lathe(mb, [(0, 0, .6), (r*.75, .02, .8), (r, h*.22, 1.0), (r*.92, h*.42, 1.15), (r*.55, h*.58, 1.0), (r*.28, h*.70, .9), (r*.24, h*.84, .8), (0, h*.85, .6)], PLASTER, (x, y, 0), n=L3(20, 12, 8))
        painted(mb, M_BONE, lambda: bone(mb, R, [(x-r*.42, y, h*.90), (x, y, h*.86), (x+r*.42, y, h*.90)], (.045, .055, .045), TUSK, seg=3))
        with tint(mb, '#7A5A38'): lathe(mb, [(0, h*.86, .8), (r*.19, h*.88, 1.0), (r*.23, h, 1.1), (0, h*1.01, .9)], PLASTER, (x, y, 0), n=L3(10, 8, 6))
        for k in range(3): cord(mb, [Vector((x+math.cos(6.2832*i/12)*r*.29, y+math.sin(6.2832*i/12)*r*.29, h*(.72+.035*k))) for i in range(13)], .014, LEATH)
        fur_ring(mb, R, (x, y, h*.70), r*.34, 30, r*.4)
        cord(mb, [Vector((x-r*.2, y-r*.22, h*.72)), Vector((x-r*.55, y-r*.80, h*.46)), Vector((x-r*.35, y-r*.96, h*.16))], .013, MINT if col != DEEP else LEATH)
    return mb, [((-.95, -.4, 0), (1.1, .5, .7), 'rot', 0)]
def floe_buckets(R):
    """Due secchi di betulla cerchiati, col manico di corda e osso; uno foderato di panno blu."""
    mb = MB()
    for x, y, s, lined in ((-.34, 0, 1.0, False), (.34, -.06, .82, True)):
        r0, r1, h = .21*s, .27*s, .46*s; N = L3(16, 11, 8)
        for i in range(N):
            a, b = 6.2832*i/N, 6.2832*(i+.96)/N
            with tint(mb, R.choice(('#D8CCB4', '#C8BCA4', '#E4DAC4'))):
                sheet(mb, lambda u, v: Vector((x+math.cos(lerp(a, b, u))*lerp(r0, r1, v), y+math.sin(lerp(a, b, u))*lerp(r0, r1, v), h*v)), 2, L3(6, 3, 1), PLASTER, lambda u, v: .9+.25*n3((i*3, v*14, s), 1.)-(.3 if n3((i*5, v*31, 3), 1.) > .45 else 0))
        with tint(mb, WOOD_D): lathe(mb, [(r1*1.01, h, 1.0), (r1*.90, h*1.01, .8), (r0*.9, h*.55, .5), (0, h*.52, .35)], PLASTER, (x, y, 0), n=N)
        for zz in (.12, .84):
            rr = lerp(r0, r1, zz)*1.03; cord(mb, [Vector((x+math.cos(6.2832*i/20)*rr, y+math.sin(6.2832*i/20)*rr, h*zz)) for i in range(21)], .017*s, '#3A322C')
        for sg in (-1, 1): painted(mb, M_BONE, lambda: bone(mb, R, [(x+sg*r1*.99, y, h*.80), (x+sg*r1*1.06, y, h*1.14)], (.035*s, .045*s), TUSK, seg=3))
        if lined:
            with tint(mb, DEEP): lathe(mb, [(r1*1.08, h*.76, .9), (r1*1.12, h*.95, 1.1), (r1*1.0, h*1.06, 1.0), (r1*.80, h*.98, .7)], PLASTER, (x, y, 0), n=L3(18, 12, 8))
            fur_ring(mb, R, (x, y, h*.78), r1*1.08, 40, .07*s)
            cord(mb, sag((x-r1*1.05, y, h*1.08), (x+r1*1.05, y, h*1.08), -r1*.9), .016, '#8A6A48')
        else:
            cord(mb, [Vector((x-math.cos(a)*r1*1.03, y, h*1.10+math.sin(a)*h*.46)) for a in (math.pi*i/10 for i in range(11))], .016, LEATH)
            toggle(mb, R, (x, y, h*1.10+h*.47), r1*.6)
    return mb, [((-.62, -.3, 0), (.6, .28, .5), 'rot', 0)]
FLOE_CONTAINERS = {n_: no_skirt(f_) for n_, f_ in (("floe_sled_chest", floe_sled_chest), ("floe_chests", floe_chests), ("floe_pack_sled", floe_pack_sled), ("floe_backpack", floe_backpack), ("floe_sacks", floe_sacks), ("floe_buckets", floe_buckets))}
