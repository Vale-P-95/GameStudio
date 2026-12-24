# ---------- rocce e sentiero di Narrows (tavole 154 e 159): affioramento a strati rossi, lastrone con la pozza, massi legati, staccionata di corda, lastre e coralli
# Quota 0 = sabbia. Usa rocks/silver_log/ashlar di coast_land.py e le funzioni di coast_props.py.
BANDS = ('#D9694C', '#E8B78A', '#C9563E', '#F0DCC0', '#B5503C', '#E58A62')

def rock_ledge(mb, R, cx, cy, z, rx, ry, h, col, k_, n=13):
    """Strato di roccia: prisma irregolare a spigoli vivi, col piano superiore appena piu' stretto."""
    n = L3(n, n*2//3, 7); ang = [2*math.pi*(i+R.uniform(-.3, .3))/n for i in range(n)]; rad = [R.uniform(.72, 1.2) for _ in range(n)]
    ring = lambda k, zz: [Vector((cx+math.cos(a)*rx*r*k, cy+math.sin(a)*ry*r*k, zz+R.uniform(-.03, .03))) for a, r in zip(ang, rad)]
    lo, mid, hi = ring(.92, z), ring(1.02, z+h*.7), ring(.9, z+h)
    with tint(mb, col):
        cell = STONES[k_ % len(STONES)]
        for a, b, sh in ((lo, mid, .82), (mid, hi, 1.08)):
            for i in range(n):
                j = (i+1) % n; u = i/n*3
                mb.add([a[i], a[j], b[j], b[i]], [(0, 1, 2, 3)], [uv(cell, tri_wave(u), .1), uv(cell, tri_wave(u+3/n), .1), uv(cell, tri_wave(u+3/n), .5), uv(cell, tri_wave(u), .5)], [sh*R.uniform(.9, 1.05)]*4, smooth=False)
        mb.add(hi, [tuple(range(n))], [uv(cell, .5+(p.x-cx)/(rx*2.6), .5+(p.y-cy)/(ry*2.6)) for p in hi], [1.14]*n, smooth=False)

def shore_tufts(mb, R, spots, k=14, h=.28):
    for x, y, z in spots:
        for _ in range(L3(k, k//2, k//5)): blade(mb, R, (x+R.gauss(0, .14), y+R.gauss(0, .14), z), R.uniform(h*.5, h), L3(.05, .08, .14), R.uniform(.3, .9), R.uniform(0, 6.28), 0, .55)

def coast_strata(R):
    """Affioramento a strati corallo e crema su uno zoccolo d'ardesia. 4 m, alto 2,6."""
    mb = MB(); z = 0.
    for i, h in enumerate((.42, .34)):
        rock_ledge(mb, R, R.uniform(-.1, .1), 0, z, 2.1-i*.12, 1.35-i*.08, h, R.choice(SLATE_B), 1); z += h*.96
    for x0, w0, hs in ((-.55, 1.45, (.3, .22, .32, .18, .3, .24, .26)), (1.05, .95, (.26, .2, .28, .16))):   # due torri di strati, di altezza diversa
        zz = z
        for i, h in enumerate(hs):
            lip = 1.14 if i == len(hs)-1 else R.choice((1.0, .86, .95, 1.08))
            col = BANDS[(i+int(w0 < 1)*2) % len(BANDS)]; shift = .09*(len(hs)-i)-.3
            for k, dx in enumerate((-.52, .08, .6)):   # ogni strato e' spezzato in conci: giunti e sbalzi irregolari
                rock_ledge(mb, R, x0+shift+dx*w0+R.uniform(-.12, .12), R.uniform(-.26, .2), zz+R.uniform(-.025, .025), w0*lip*R.uniform(.46, .66), .78*lip*R.uniform(.7, 1.1), h*R.uniform(.9, 1.16), col, 2, 7)
            zz += h*.99
        if w0 > 1: top = zz
        else: low = zz
    z = top
    shore_tufts(mb, R, [(-.9, .3, z), (-.2, -.2, z), (1.2, .1, low), (-1.6, .8, .72)])
    rocks(mb, R, 2.0, -.7, .8, 6); rocks(mb, R, -1.9, .4, .9, 6); rocks(mb, R, .3, -1.1, .6, 4); rocks(mb, R, -.2, 1.0, .7, 4); shells_at(mb, R, -1.6, 1.8, -1.9, -1.45, L3(12, 6, 0))
    return mb, [((-1.9, -1.15, 0), (1.9, 1.15, z))]

def coast_poolslab(R):
    """Lastrone di marea con la pozza, i sassi colorati e i coralli. 4,4 x 3, alto 0,55."""
    mb = MB()
    rock_ledge(mb, R, 0, 0, -.06, 2.25, 1.55, .26, '#4E6A84', 0, 14); rock_ledge(mb, R, .1, -.05, .18, 2.0, 1.34, .2, '#64829A', 1, 14)
    for i in range(17):   # orlo della pozza
        a = i*2*math.pi/17
        with tint(mb, R.choice(('#4E6A84', '#5E7A90', '#455E78'))): boulder(mb, R, (math.cos(a)*1.4+R.uniform(-.1, .1), math.sin(a)*.85+R.uniform(-.1, .1), .4), (R.uniform(.34, .48), R.uniform(.28, .4), R.uniform(.17, .28)), .3)
    with tint(mb, '#35AEB4'): lathe(mb, [(1.3, .385, 1.0), (.8, .387, .84), (0, .388, .62)], PLASTER, n=L3(26, 16, 10), wob=.05)
    for _ in range(L3(22, 10, 0)):
        a = R.uniform(0, 6.28); d = R.uniform(.1, 1.15)
        with tint(mb, R.choice(('#D9785C', '#5E86A0', '#C8BFA0', '#4E6E82'))): boulder(mb, R, (math.cos(a)*d, math.sin(a)*d*.6, .41), (R.uniform(.06, .14), R.uniform(.05, .1), .035), .2)
    for x, y, r in ((-2.1, .2, .55), (2.05, -.4, .5), (.6, 1.45, .5), (-.8, -1.45, .45)): rocks(mb, R, x, y, r, 5)
    for x, y in ((-1.2, .75), (1.35, -.5), (.9, .85)): coral_bush(mb, R, x, y, .42, .34)
    shore_tufts(mb, R, [(-1.7, -.5, .38), (1.7, .45, .38)], 12, .2); shells_at(mb, R, -1.7, 1.7, -1.3, -1.05, L3(10, 5, 0))
    return mb, [((-2.0, -1.35, 0), (2.0, 1.35, .4))]

def coral_bush(mb, R, x, y, z, h):
    """Corallo a rami biforcati."""
    def branch(p, d, l, r, k):
        q = p+d*l
        with tint(mb, R.choice(('#F0704C', '#E4583C', '#F58A64'))): log(mb, R, p, q, r, r*.7, wob=.12, seg=2)
        if k > 0 and C.lod < 2:
            for _ in range(2): branch(q, (d+Vector((R.uniform(-.8, .8), R.uniform(-.8, .8), R.uniform(0, .5)))).normalized(), l*.72, r*.68, k-1)
    for _ in range(L3(4, 3, 2)):
        branch(Vector((x+R.uniform(-.1, .1), y+R.uniform(-.1, .1), z-.03)), Vector((R.uniform(-.5, .5), R.uniform(-.5, .5), 1)).normalized(), h*.45, h*.085, L3(2, 1, 0))

def coast_corals(R):
    """Cespo di coralli, alghe e sassi di riva."""
    mb = MB()
    coral_bush(mb, R, 0, 0, 0, .55); coral_bush(mb, R, .42, .18, 0, .36); coral_bush(mb, R, -.3, -.22, 0, .28)
    rocks(mb, R, -.35, .25, .24, 3); shore_tufts(mb, R, [(.3, -.3, .0), (-.5, -.05, .0)], 16, .4); shells_at(mb, R, -.7, .7, -.55, -.35, L3(8, 4, 0))
    return mb, [((-.6, -.4, 0), (.6, .4, .1))]

def coast_boulders(R):
    """Massi tondi legati con la cima, coi denti di cane e l'erba in cima."""
    mb = MB()
    for x, y, z, s in ((-.35, 0, .5, (1.0, .82, .66)), (.82, .2, .3, (.64, .56, .42)), (.3, -.66, .2, (.46, .4, .28))):
        with tint(mb, R.choice(SLATE_B)): boulder(mb, R, (x, y, z), s, .16)
    cord(mb, [Vector((-.35+math.cos(a)*1.02, math.sin(a)*.84, .5+.08*math.sin(a*2))) for a in (2*math.pi*i/26 for i in range(27))], .038)
    for x, y, z in ((-.9, -.5, .56), (.1, -.78, .42), (.95, -.2, .52), (-.5, .62, .7)):
        for _ in range(L3(12, 5, 0)):
            with put(mb, x+R.gauss(0, .1), y+R.gauss(0, .05), z+R.gauss(0, .08), R.uniform(0, 360), R.uniform(-30, 30)), tint(mb, '#E4DCC8'): lathe(mb, [(.04, 0, .8), (.028, .036, 1.1), (.013, .04, .6), (0, .024, .4)], PLASTER, n=6)
    shore_tufts(mb, R, [(-.5, .1, 1.06), (.8, .25, .68)], 18, .34); coral_bush(mb, R, 1.1, -.55, 0, .3); shells_at(mb, R, -1.2, 1.2, -1.15, -.95, L3(8, 4, 0))
    return mb, [((-1.3, -.75, 0), (.6, .75, 1.0)), ((.3, -.35, 0), (1.35, .7, .65))]

def coast_ropefence(R):
    """Staccionata del sentiero: tre pali di legno di mare legati e due cime a festone. 3,2 m."""
    mb = MB(); tops = []
    for x in (-1.6, 0, 1.6):
        h = R.uniform(.92, 1.1); lx, ly = R.uniform(-.07, .07), R.uniform(-.07, .07); top = Vector((x+lx, ly, h)); tops.append(top)
        silver_log(mb, R, [(x, 0, -.12), (x+lx*.5, ly*.5, h*.55), top], .105, .085, '#9A7E5C')
        wrap(mb, x+lx*.8, ly*.8, h*.8, .11, 5); rocks(mb, R, x, 0, .22, 3)
    for a, b in zip(tops, tops[1:]):
        for dz, s in ((-.18, .17), (-.55, .09)): cord(mb, sag(a+Vector((0, 0, dz)), b+Vector((0, 0, dz)), s), .03)
    shore_tufts(mb, R, [(-1.55, .12, 0), (.1, -.14, 0), (1.5, .1, 0)], 14, .36)
    return mb, [((x-.12, -.12, 0), (x+.12, .12, 1.0)) for x in (-1.6, 0, 1.6)]

def coast_paving(R):
    """Lastre di pietra del sentiero, sconnesse, con l'erba nelle fughe. 3 x 2,4 m, si calpestano."""
    mb = MB()
    y = -1.2
    for row, d in enumerate((.62, .7, .56, .52)):
        x = -1.5+R.uniform(-.12, .12)
        while x < 1.4:
            w = R.uniform(.5, .92)
            if not (R.random() < .24 and abs(x+w/2) > .25):
                with put(mb, x+w/2+R.uniform(-.06, .06), y+d/2+R.uniform(-.06, .06), R.uniform(-.045, -.012), R.uniform(-11, 11), R.uniform(-3, 3), R.uniform(-3, 3)), tint(mb, R.choice(('#C0A882', '#A89A80', '#B9AE92', '#948C7C'))): ashlar(mb, R, (0, 0, 0), (w-R.uniform(.05, .2), d-R.uniform(.05, .18), .1))
            x += w
        y += d
    shore_tufts(mb, R, [(-1.55, .3, 0), (1.55, -.5, 0), (.2, 1.22, 0), (-.4, -1.22, 0)], 12, .16)
    for _ in range(L3(14, 6, 0)): blade(mb, R, (R.uniform(-1.3, 1.3), R.choice((-.58, .12, .68))+R.uniform(-.03, .03), 0), R.uniform(.05, .11), .03, .6, R.uniform(0, 6.28), 0, .8)
    shells_at(mb, R, -1.7, 1.7, 1.25, 1.45, L3(8, 4, 0))
    return mb, [((-1.5, -1.2, 0), (1.5, 1.2, .05))]

ROCKS_N = {n: grassy(f) for n, f in dict(coast_strata=coast_strata, coast_poolslab=coast_poolslab, coast_corals=coast_corals, coast_boulders=coast_boulders, coast_ropefence=coast_ropefence, coast_paving=coast_paving).items()}
