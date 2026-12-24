"""Eight Vales, strumenti (tavola eight-vales-dettagli-2-strumenti, approvata il 24/12).
Fronte verso -Y, origine al centro a terra, metri. Mulino ad acqua, bilanciere e mantello di paglia sono gia' nel kit e non si rifanno.
Generatori seminati dal nome (el_rng): i LOD coincidono. Riusa es_*, eg_*, el_*; nomi interni col prefisso eo_."""
EO_WOOD, EO_DARK, EO_BAMBOO, EO_NODE, EO_IRON, EO_STEEL = '#8A603C', '#6A4830', '#B9A24C', '#8E7A34', '#565E70', '#AEB6C4'
EO_STRAW, EO_RICE, EO_STONE, EO_LEAF, EO_RED, EO_ROPE = '#D2A652', '#E6C066', ('#8A8C92', '#9A9A9C', '#7C808A'), '#5E8A34', '#B83A20', '#C49A5C'


def eo_disc(mb, c, r, col, n=None, k=1.):
    n = n or L3(24, 14, 8); c = Vector(c)
    es_add(mb, [c+Vector((math.cos(2*math.pi*i/n)*r, math.sin(2*math.pi*i/n)*r, 0)) for i in range(n)], [tuple(range(n))], col, k)


def eo_bamboo(mb, pts, r, col=EO_BAMBOO, step=.34, ends=True):
    """Canna di bambu lungo una spezzata: nodi a collarino e, se ends, testa chiara e cava."""
    P_ = [Vector(p) for p in pts]; es_tube(mb, P_, r, col, L3(10, 7, 5), caps=True)
    done = step*.6
    for a, b in zip(P_, P_[1:]):
        L = (b-a).length; d = (b-a)/max(L, 1e-6)
        while done < L:
            if C.lod < 2: es_tube(mb, [a+d*(done-.014), a+d*done, a+d*(done+.014)], [r*1.02, r*1.17, r*1.02], EO_NODE, L3(10, 7, 5), caps=False)
            done += step
        done -= L
    if ends and C.lod < 2:
        for p, q in ((P_[0], P_[1]), (P_[-1], P_[-2])):
            d = (p-q).normalized(); es_tube(mb, [p, p+d*.006], r*.88, '#D8BC7A', L3(10, 7, 5)); es_tube(mb, [p+d*.004, p+d*.009], r*.55, '#5A4428', L3(10, 7, 5))


def eo_stone(mb, S, c, size, rz=0.):
    es_block(mb, S, c, size, S.choice(EO_STONE), rz, jit=.08)


def eo_straws(mb, R, c, rx, ry, k, L=.14, col=EO_STRAW, z=.012, h=0.):
    """Fili di paglia o chicchi sparsi; h = altezza del mucchio."""
    for _ in range(L3(k, k//3, k//9)):
        a, q = R.uniform(0, 6.28), R.random()**.6; p = Vector((c[0]+math.cos(a)*rx*q, c[1]+math.sin(a)*ry*q, c[2]+z+h*(1-q*q)*R.uniform(.6, 1.05)))
        b = R.uniform(0, 3.14); d = Vector((math.cos(b), math.sin(b), R.uniform(-.2, .2)*(h > 0)))*L*R.uniform(.35, .7); s_ = Vector((-d.y, d.x, 0)).normalized()*.008
        es_add(mb, [p-d, p+s_, p+d, p-s_], [(0, 1, 2, 3)], R.choice((col, '#E8C878', '#B8903C')), R.uniform(.9, 1.15))


def eo_shoots(mb, R, c, rx, ry, k, h=.26, col='#A8E060'):
    for _ in range(L3(k, k//2, k//6)):
        a, q = R.uniform(0, 6.28), R.random()**.5
        with tint(mb, col, False): blade(mb, R, (c[0]+math.cos(a)*rx*q, c[1]+math.sin(a)*ry*q, c[2]), R.uniform(.7, 1.15)*h, L3(.024, .042, .08), R.uniform(.12, .5), R.uniform(0, 6.28), R.choice((0, 1, 3)), .72)


def eo_leaves(mb, R, c, rx, ry, h, k, s=.09, cols=('#6FA83C', '#8CC24A', '#4E8430')):
    """Mucchio di foglie: nocciolo scuro e foglioline sopra."""
    eg_heap(mb, R, c[0], c[1], c[2], rx*.9, ry*.9, h*.8, cols[-1], grains=0)
    for _ in range(L3(k, k//2, k//6)):
        a, q = R.uniform(0, 6.28), R.random()**.6; p = (c[0]+math.cos(a)*rx*q, c[1]+math.sin(a)*ry*q, c[2]+h*(1-q**1.8)+R.uniform(-.005, .02))
        eg_leaf(mb, p, (math.cos(a+R.uniform(-1, 1)), math.sin(a+R.uniform(-1, 1)), R.uniform(0, .5)), s*R.uniform(.7, 1.15), R.choice(cols))


def eo_wheel(mb, R, x, y, z, r, n=8, t=.05, col=EO_WOOD):
    """Ruota a raggi nel piano yz (asse x)."""
    for dx in (0,):
        es_ring(mb, (x+dx, y, z), r, t*.75, col, 'x', L3(24, 16, 10))
        es_ring(mb, (x+dx, y, z), r*.72, t*.4, EO_DARK, 'x', L3(20, 12, 8))
    for i in range(n if C.lod < 2 else 4):
        a = 2*math.pi*i/n; es_tube(mb, [(x, y, z), (x, y+math.cos(a)*r, z+math.sin(a)*r)], t*.45, col, L3(7, 5, 3))
    es_tube(mb, [(x-t*1.3, y, z), (x+t*1.3, y, z)], r*.18, EO_DARK, L3(10, 8, 6))


def mountain_sickle(_):
    """Falcetto dalla lama seghettata con manico legato, posato accanto a un ciuffo di riso tagliato."""
    mb = MB(); S, R = el_rng('mountain_sickle')
    outer = [(.02, .10), (-.14, .25), (-.34, .29), (-.52, .20), (-.64, .03), (-.69, -.19)]
    inner = [(.00, .00), (-.14, .12), (-.31, .17), (-.46, .11), (-.58, -.02), (-.69, -.19)]
    n = len(outer); z0, z1 = .045, .068
    vs = [(x, y, z1) for x, y in outer]+[(x, y, z1) for x, y in inner]+[(x, y, z0) for x, y in outer]+[(x, y, z0) for x, y in inner]
    F = []
    for i in range(n-1):
        F += [(i, i+1, n+i+1, n+i), (2*n+i, 3*n+i, 3*n+i+1, 2*n+i+1), (i, 2*n+i, 2*n+i+1, i+1), (n+i, n+i+1, 3*n+i+1, 3*n+i)]
    es_add(mb, vs, F, EO_STEEL, ks=([1.1]*n+[.9]*n)*2)
    es_tube(mb, [(x, y, z1+.006) for x, y in outer], .012, '#6E7686', L3(6, 4, 3))
    if C.lod < 2:
        for (ax, ay), (bx, by) in zip(inner[:-1], inner[1:]):
            for q in (0, 1, 2):
                a = Vector((lerp(ax, bx, q/3), lerp(ay, by, q/3), z1)); b = Vector((lerp(ax, bx, (q+1)/3), lerp(ay, by, (q+1)/3), z1)); d = b-a; m = (a+b)/2+Vector((d.y, -d.x, 0)).normalized()*.022
                nn = (b-a).cross(m-a); es_add(mb, [a, b, m], [(0, 1, 2) if nn.z > 0 else (2, 1, 0)], '#C8D0DC', 1.05)
    es_tube(mb, [(-.02, .07, .058), (.20, -.02, .060), (.42, -.14, .058), (.62, -.25, .058)], [.048, .042, .046, .056], EO_WOOD, L3(10, 7, 5), r=W_PAINT[2])
    for x, y in ((.05, .042), (.43, -.147)):
        with put(mb, x, y, .059, -27): es_lash(mb, (0, 0, 0), 'x', .052, .052, 4, .013)
    es_tube(mb, [(.015, .055, .058), (-.03, .08, .057)], .056, EO_IRON, L3(10, 8, 6))
    eg_heap(mb, R, .12, .25, 0, .36, .21, .05, '#7A5434', grains=0)
    eo_shoots(mb, R, (.12, .27, .03), .28, .14, 110, .34)
    for x, y, a in ((-.25, -.22, .3), (-.05, -.30, -.2)):
        d = Vector((math.cos(a), math.sin(a), 0)); es_tube(mb, [Vector((x, y, .012)), Vector((x, y, .014))+d*.28], .007, '#B89440', 4)
        for i in range(L3(9, 5, 3)):
            p = Vector((x, y, .02))+d*(.17+i*.016); eg_grain(mb, R, p+Vector((-d.y, d.x, 0))*(.018 if i % 2 else -.018), EO_RICE, .022)
    es_grass(mb, R, [(.46, .22), (-.30, .02)], .6)
    return mb, [((-.70, -.30, -.05), (.66, .42, .12))]


def mountain_rice_seedlings(_):
    """Cesta bassa intrecciata colma di piantine di riso, con un covone legato e un rametto."""
    mb = MB(); S, R = el_rng('mountain_rice_seedlings')
    eg_wicker(mb, (0, 0, 0), ((0, 0), (.38, .005), (.50, .18), (.55, .38)), '#B48A4A', rims=((.56, .38, .042), (.52, .34, .022), (.40, .025, .028)))
    eg_heap(mb, R, 0, 0, .29, .52, .52, .06, '#6E4A30', grains=0)
    eo_shoots(mb, R, (0, 0, .34), .47, .47, 240, .34)
    with put(mb, .78, -.22, .065, 28):
        for i in range(L3(46, 22, 9)):
            y, z = R.uniform(-.045, .045), R.uniform(-.035, .035)
            es_tube(mb, [(-.27, y*2.3, z*1.4), (0, y*.6, z*.6), (.25, y*2.9, z*1.6)], .009, R.choice((EO_STRAW, '#E0BC66', '#B8903C')), 3, caps=False)
        es_lash(mb, (0, 0, 0), 'x', .05, .045, 3, .013)
    es_tube(mb, [(-.90, -.34, .012), (-.66, -.40, .018), (-.48, -.42, .012)], .008, '#5E7A2E', 4)
    for x, sg in ((-.80, 1), (-.72, -1), (-.62, 1), (-.54, -1), (-.48, 1)): eg_leaf(mb, (x, -.37-(x+.9)*.12, .02), (.7, sg*.6, .06), .13, '#7AA83C')
    es_grass(mb, R, [(-.52, .28), (.50, .30), (.30, -.52)], .7)
    return mb, [((-.58, -.58, -.05), (.58, .58, .45))]


def mountain_plow(_):
    """Aratro a mano: vomere di ferro arrugginito, ceppo ricurvo, due stegole con traversa e tiro di corda."""
    mb = MB(); S, R = el_rng('mountain_plow')
    # vomere: pala inclinata col filo a terra
    A = [(-1.02, -.32, .03), (-.66, -.38, .02), (-.46, .02, .28), (-.80, .10, .31)]
    es_add(mb, A+[(x, y, z+.04) for x, y, z in A], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], '#8A5A3C', ks=[.8]*4+[1.]*4)
    es_tube(mb, [(-1.02, -.32, .05), (-.66, -.38, .04)], .016, EO_STEEL, L3(6, 4, 3))
    eg_sweep(mb, R, [(-.72, -.04, .22), (-.66, .02, .48), (-.74, .02, .70), (-.90, .02, .80)], .12, .14, EO_WOOD)
    eg_sweep(mb, R, [(-.70, -.02, .34), (-.36, 0, .34), (.02, 0, .42), (.34, 0, .50)], .12, .13, EO_WOOD)
    for y in (-.30, .30):
        eg_sweep(mb, R, [(-.62, y*.25, .32), (-.20, y*.6, .46), (.36, y, .72), (.82, y*1.1, .82), (1.04, y*1.15, .80)], .085, .10, '#96683E')
        es_tube(mb, [(.90, y*1.12, .815), (1.09, y*1.16, .795)], .052, EO_DARK, L3(10, 7, 5))
    es_wood(mb, R, (.34, 0, .70), (.09, .72, .09), EO_WOOD, 1)
    for y in (-.13, .13): es_dome(mb, (-.66, y*.7, .40), .045, EO_IRON, (0, 1 if y > 0 else -1, 0))
    es_lash(mb, (-.64, 0, .35), 'x', .10, .10, 3, .018)
    es_rope(mb, [(-.60, -.09, .38), (-.30, -.34, .10), (.05, -.46, .03), (.40, -.34, .10), (.36, -.24, .68)], .022); es_knot(mb, (.36, -.25, .70), .045)
    es_grass(mb, R, [(-.95, .14), (-.50, -.42), (.20, .25)], .7)
    return mb, [((-1.04, -.40, -.05), (-.40, .14, .82)), ((-.40, -.36, .30), (1.08, .36, .88))]


def mountain_thresher(_):
    """Trebbiatrice a manovella: cassone di assi con griglia in cima, scivolo con la paglia e chicchi sparsi."""
    mb = MB(); S, R = el_rng('mountain_thresher')
    X, Y = .55, .40
    for x in (-X, X):
        for y in (-Y, Y):
            es_wood(mb, R, (x, y, .56), (.11, .11, 1.04), EO_WOOD, 2); eo_stone(mb, S, (x, y, .05), (.20, .20, .12), R.uniform(-8, 8))
    for i in range(5):
        z = .34+i*.125
        for y in (-Y, Y): es_wood(mb, R, (0, y, z), (2*X-.08, .045, .12), R.choice(('#96683E', '#8A5E38')), 0)
        es_wood(mb, R, (-X, 0, z), (.045, 2*Y-.08, .12), '#8A5E38', 1)
        if i < 2: es_wood(mb, R, (X, 0, z), (.045, 2*Y-.08, .12), '#8A5E38', 1)
    for y in (-Y, Y): es_wood(mb, R, (0, y, 1.06), (2*X+.20, .13, .10), '#A2744A', 0)
    for x in (-X, X): es_wood(mb, R, (x, 0, 1.065), (.13, 2*Y-.10, .09), '#A2744A', 1)
    es_wood(mb, R, (0, 0, .93), (2*X-.10, 2*Y-.10, .03), '#4E3624', 0)
    for i in range(7): es_wood(mb, R, (-.39+i*.13, 0, 1.075), (.06, 2*Y-.06, .05), EO_DARK, 1)
    es_wood(mb, R, (0, 0, 1.095), (2*X-.10, .06, .04), EO_WOOD, 0)
    # scivolo a destra
    es_beam2(mb, R, (X, 0, .54), (X+.55, 0, .20), .045, 2*Y-.12, '#8A5E38')
    for y in (-Y+.07, Y-.07): es_beam2(mb, R, (X-.02, y, .65), (X+.55, y, .31), .16, .05, '#A2744A')
    for q in (0, .35, .7, 1.): eg_heap(mb, R, X+q*.48, 0, .54-q*.33, .14, .26, .12, '#C89A44', grains=0)
    eo_straws(mb, R, (X+.26, 0, .44), .30, .27, 110, .22, h=.08)
    for q in (0, .5, 1.): eo_straws(mb, R, (X+.05+q*.42, 0, .58-q*.30), .10, .27, 30, .16, h=.05)
    # manovella
    es_tube(mb, [(-.18, -Y, .60), (-.18, -Y-.13, .60)], .035, EO_DARK, L3(10, 7, 5)); es_ring(mb, (-.18, -Y-.03, .60), .075, .022, EO_IRON, 'y')
    es_beam2(mb, R, (-.18, -Y-.11, .60), (-.36, -Y-.11, .44), .06, .045, EO_DARK)
    es_tube(mb, [(-.36, -Y-.10, .44), (-.36, -Y-.30, .44)], .036, EO_WOOD, L3(10, 7, 5))
    eo_straws(mb, R, (.45, -.20, 0), .90, .62, 240, .07, EO_RICE)
    eo_straws(mb, R, (1.20, -.05, 0), .35, .40, 60, .20, h=.05)
    es_grass(mb, R, [(-.75, .35), (-.68, -.45), (.70, .52)], .6)
    return mb, [((-.68, -.48, -.05), (.68, .48, 1.12)), ((.68, -.36, -.05), (1.14, .36, .48))]


def mountain_tea_basket(_):
    """Gerla da raccolta del te' colma di foglie, con la tracolla di canapa e foglie cadute."""
    mb = MB(); S, R = el_rng('mountain_tea_basket')
    eg_wicker(mb, (0, 0, 0), ((0, 0), (.30, .005), (.37, .22), (.43, .58), (.42, .68)), '#B88C48', rims=((.435, .68, .040), (.425, .60, .020), (.44, .52, .016), (.32, .03, .030)))
    eo_leaves(mb, R, (0, 0, .58), .39, .39, .22, 190, .12)
    def strap(pts, w=.085):
        eg_sweep(mb, R, pts, .026, w, '#9A7440', L3(18, 10, 6), side=(.35, 1, .1))
    strap([(.10, .40, .66), (.34, .30, .90), (.54, .06, .80), (.62, -.14, .40), (.72, -.26, .06), (.48, -.42, .04), (.28, -.34, .12)])
    strap([(-.30, .30, .66), (-.16, .38, .92), (.02, .42, .78), (.08, .40, .60)], .075)
    es_lash(mb, (.30, -.29, .15), 'z', .05, .05, 2, .014)
    for x, y, a in ((-.55, -.30, .4), (-.40, -.48, 2.0), (-.22, -.58, -.3), (-.62, -.12, 1.2), (.30, -.62, 2.6), (.55, -.55, .1), (-.50, -.45, -1.4)):
        eg_leaf(mb, (x, y, .012), (math.cos(a), math.sin(a), .08), .12, R.choice(('#6FA83C', '#8CC24A')))
    es_grass(mb, R, [(-.45, .25), (.10, -.46), (.55, .25)], .6)
    return mb, [((-.46, -.46, -.05), (.46, .46, .78))]


def mountain_tea_roaster(_):
    """Essiccazione del te': wok di ferro sul fornello di mattoni acceso, stuoia tonda di foglie e paletta di legno."""
    mb = MB(); S, R = el_rng('mountain_tea_roaster')
    cx, cy = .55, .18
    for i, z in enumerate((.06, .18, .30)):
        for x, y, w, d in ((-.24, -.21, .17, .15), (.24, -.21, .17, .15), (-.24, .03, .16, .31), (.24, .03, .16, .31), (-.10, .23, .24, .15), (.14, .23, .24, .15)):
            es_block(mb, R, (cx+x+(.02 if i % 2 and y > 0 else 0), cy+y, z), (w, d, .115), R.choice(('#8E6450', '#7E5E52', '#9A7058', '#6E5C58')), R.uniform(-4, 4), jit=.07)
    es_block(mb, R, (cx, cy-.21, .31), (.34, .14, .10), '#7E5E52', jit=.05)
    for x in (-.07, .06): es_wood(mb, R, (cx+x, cy-.14, .06), (.09, .34, .08), '#4A3020', 1)
    es_flame(mb, R, (cx, cy-.12, .08), .24, .11)
    es_flame(mb, R, (cx-.10, cy+.02, .26), .16, .08, 3); es_flame(mb, R, (cx+.12, cy-.02, .26), .15, .08, 3)
    with put(mb, cx, cy, .37):
        es_rev(mb, ((0, 0, .7), (.20, .025, .8), (.34, .10, .95), (.43, .21, 1.15), (.445, .225, 1.3), (.41, .215, .8), (.31, .12, .55), (.17, .06, .6), (0, .048, .65)), L3(28, 18, 10), '#3E424E', smooth=True)
        for sg in (-1, 1): es_ring(mb, (sg*.47, 0, .21), .06, .014, '#3E424E', 'z', L3(12, 8, 6))
    tx, ty = -.42, -.14
    with put(mb, tx, ty, 0):
        es_rev(mb, ((0, .012, .7), (.50, .015, .8), (.56, .085, 1.1), (.52, .10, 1.0), (.49, .045, .8), (0, .04, .9)), L3(30, 20, 12), '#B48A48', r=WICK)
        es_ring(mb, (0, 0, .09), .545, .026, '#C49A58', 'z', L3(30, 20, 12))
        for i in range(L3(8, 6, 0)):
            a = 2*math.pi*i/8; es_lash(mb, (math.cos(a)*.548, math.sin(a)*.548, .09), 'x' if abs(math.sin(a)) > .7 else 'y', .03, .03, 1, .008)
    eg_heap(mb, R, tx, ty, .045, .45, .45, .08, '#3A5224', grains=0)
    for _ in range(L3(330, 120, 36)):
        a, q = R.uniform(0, 6.28), R.random()**.55*.45; b = R.uniform(0, 6.28)
        p = Vector((tx+math.cos(a)*q, ty+math.sin(a)*q, .055+.08*(1-(q/.45)**1.7)+R.uniform(0, .012))); d = Vector((math.cos(b), math.sin(b), R.uniform(-.1, .25)))*.042; w = Vector((-d.y, d.x, 0))*.25
        es_add(mb, [p-d, p+w, p+d, p-w], [(0, 3, 2, 1)], R.choice(('#4A6A28', '#5E7C30', '#32481E', '#6E7A2C')), R.uniform(.9, 1.2))
    es_tube(mb, [(-.02, -.30, .13), (.14, -.48, .09), (.30, -.66, .045)], [.028, .030, .040], '#A87A48', L3(10, 7, 5), r=W_PAINT[2])
    with put(mb, -.11, -.20, .14, -48): es_wood(mb, R, (0, 0, 0), (.14, .23, .026), '#B4844E', 1)
    eo_straws(mb, R, (.32, -.30, 0), .18, .14, 24, .07, '#4A6A28')
    es_grass(mb, R, [(1.0, .05), (.15, .55), (-.95, .10)], .6)
    return mb, [((.19, -.12, -.05), (.92, .50, .60)), ((-.98, -.70, -.05), (.14, .42, .12))]


def mountain_rice_roller(_):
    """Mulino a rullo: basamento di pietra, telaio legato, rullo di pietra con la stanga e tramoggia piena di riso."""
    mb = MB(); S, R = el_rng('mountain_rice_roller')
    for i in range(3):
        for j in range(2): eo_stone(mb, S, (-.50+i*.50, -.24+j*.48, .075), (.50, .48, .17), R.uniform(-2, 2))
    for y in (-.37, .37):
        es_wood(mb, R, (0, y, .24), (1.50, .12, .13), EO_WOOD, 0)
        for x in (-.55, .48): es_wood(mb, R, (x, y, .39), (.12, .11, .30), '#96683E', 2); es_lash(mb, (x, y, .30), 'z', .08, .08, 3, .016)
    for x in (-.66, .66): es_wood(mb, R, (x, 0, .25), (.11, .86, .11), EO_DARK, 1)
    # rullo: asse lungo x
    with put(mb, -.20, -.02, .55, 0, 0, 90):
        es_rev(mb, ((0, -.40, .8), (.25, -.40, .85), (.29, -.36, 1.15), (.29, .36, 1.0), (.25, .40, .8), (0, .40, .75)), L3(28, 18, 10), '#8A8C92', r=S_PAINT[0])
        for z in (-.403, .403): es_ring(mb, (0, 0, z), .17, .012, '#6E727C', 'z', L3(20, 12, 8))
    es_tube(mb, [(-.72, -.02, .55), (.56, -.02, .55)], .052, EO_DARK, L3(10, 7, 5))
    es_beam2(mb, R, (.44, -.34, .50), (1.08, -.34, .92), .085, .085, EO_WOOD); es_tube(mb, [(.96, -.34, .84), (1.13, -.34, .955)], .052, EO_DARK, L3(10, 7, 5))
    es_lash(mb, (.52, -.34, .55), 'x', .07, .07, 3, .016)
    # tramoggia
    for x in (.10, .56):
        for y in (.10, .50): es_wood(mb, R, (x, y, .58), (.09, .09, .62), EO_WOOD, 2)
    es_wood(mb, R, (.33, .30, .64), (.48, .42, .34), '#8A5E38', 2)
    b, t = [(.16, .14), (.50, .14), (.50, .46), (.16, .46)], [(-.02, -.02), (.68, -.02), (.68, .62), (-.02, .62)]
    vs = [(x, y, .80) for x, y in b]+[(x, y, 1.10) for x, y in t]
    es_add(mb, vs, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], '#96683E', r=W_PAINT[1])
    es_add(mb, vs, [(4+i, 4+(i+1) % 4, (i+1) % 4, i) for i in range(4)], '#5E4028', r=W_PAINT[1])
    for i in range(4):
        (ax, ay), (bx, by) = t[i], t[(i+1) % 4]; es_beam2(mb, R, (ax, ay, 1.11), (bx, by, 1.11), .07, .07, '#A2744A') if i % 2 == 0 else es_wood(mb, R, ((ax+bx)/2, (ay+by)/2, 1.11), (.07, .66, .07), '#A2744A', 1)
    eg_heap(mb, R, .33, .30, 1.04, .30, .28, .11, EO_RICE, grains=40)
    eo_straws(mb, R, (-.45, -.52, 0), .48, .20, 110, .05, '#D8B470')
    eo_straws(mb, R, (.75, .42, 0), .30, .28, 50, .05, '#D8B470')
    for _ in range(L3(8, 4, 0)): es_moss(mb, R, (R.uniform(-.7, .7), R.choice((-.48, .48)), R.uniform(.02, .12)), R.uniform(.04, .08))
    es_grass(mb, R, [(-.82, -.30), (.82, -.45), (-.78, .45), (.20, -.55)], .7)
    return mb, [((-.76, -.48, -.05), (.76, .48, .86)), ((0, -.02, .86), (.68, .62, 1.18))]


def mountain_bamboo_saw(_):
    """Sega a telaio di bambu posata a terra: lama dentata, legature, tronchetto tagliato e un rametto."""
    mb = MB(); S, R = el_rng('mountain_bamboo_saw')
    eo_bamboo(mb, [(-.98, .20, .10), (-.55, .38, .10), (0, .45, .10), (.55, .38, .10), (.98, .20, .10)], .058)
    for sg in (-1, 1):
        eo_bamboo(mb, [(sg*.88, .42, .115), (sg*.74, -.40, .115)], .052, step=.30)
        x0 = sg*(lerp(.88, .74, .24)); es_lash(mb, (x0, .222, .11), 'y', .074, .074, 4, .016)
        x1 = sg*lerp(.88, .74, .80); es_lash(mb, (x1, -.236, .115), 'y', .068, .068, 4, .016)
        es_block(mb, R, (sg*.70, -.23, .105), (.16, .12, .035), '#A87434', jit=.04, bev=.008)
        es_dome(mb, (sg*.69, -.23, .122), .022, EO_IRON, (0, 0, 1))
    z0, z1 = .085, .100; x0, x1, ya, yb = -.66, .66, -.15, -.30
    es_add(mb, [(x, y, z) for z in (z0, z1) for x, y in ((x0, yb), (x1, yb), (x1, ya), (x0, ya))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], EO_STEEL, ks=[.8]*4+[1.05]*4)
    es_add(mb, [(x0, -.20, z1+.001), (x1, -.20, z1+.001), (x1, ya, z1+.001), (x0, ya, z1+.001)], [(0, 1, 2, 3)], '#7C8494', 1.)
    n = L3(26, 14, 7); w = (x1-x0)/n
    for i in range(n):
        a = x0+i*w; es_add(mb, [(a, yb, z1), (a+w*.55, yb-.042, z1), (a+w, yb, z1)], [(0, 1, 2)], EO_STEEL, 1.1); es_add(mb, [(a, yb, z0), (a+w, yb, z0), (a+w*.55, yb-.042, z0)], [(0, 1, 2)], EO_STEEL, .8)
    eo_bamboo(mb, [(.62, -.74, .105), (1.16, -.44, .105)], .10, '#A8A848', step=.36)
    es_tube(mb, [(1.02, -.82, .012), (1.22, -.76, .018), (1.40, -.72, .012)], .008, '#5E7A2E', 4)
    for x, a in ((1.20, .7), (1.24, -.3), (1.28, -1.0), (1.36, .2)): eg_leaf(mb, (x, -.77+(x-1.2)*.2, .02), (math.cos(a), math.sin(a), .06), .18, '#7AA83C')
    es_grass(mb, R, [(-.95, -.35), (-.2, .25), (.95, .42)], .6)
    return mb, [((-1.05, -.45, -.05), (1.05, .52, .17)), ((.58, -.82, -.05), (1.22, -.38, .21))]


def mountain_silk_reel(_):
    """Aspo per la seta: telaio di legno, grande rocchetto di filo con la ruota, spola verticale, matassa e ciotola."""
    mb = MB(); S, R = el_rng('mountain_silk_reel')
    X, Y = .62, .34
    for x in (-X, X):
        for y in (-Y, Y):
            H = 1.12 if y < 0 else 1.42; es_wood(mb, R, (x, y, H/2), (.085, .085, H), EO_WOOD, 2)
        es_wood(mb, R, (x, 0, .30), (.07, 2*Y+.14, .08), EO_DARK, 1); es_wood(mb, R, (x, 0, .80), (.08, 2*Y+.08, .09), '#96683E', 1)
    for y in (-Y, Y): es_wood(mb, R, (0, y, .30 if y > 0 else .42), (2*X+.20, .07, .07), EO_WOOD, 0)
    es_wood(mb, R, (0, Y, 1.36), (2*X+.24, .08, .08), EO_WOOD, 0)
    z = .84
    es_tube(mb, [(-X-.13, 0, z), (X+.22, 0, z)], .032, EO_DARK, L3(10, 7, 5))
    with put(mb, .02, 0, z, 0, 0, 90):
        es_rev(mb, ((0, -.38, .9), (.21, -.38, .9), (.235, -.34, 1.1), (.22, -.15, 1.0), (.235, .04, 1.12), (.22, .22, 1.0), (.235, .34, 1.1), (.21, .38, .9), (0, .38, .9)), L3(28, 18, 10), '#F2E8CC', smooth=True)
        if C.lod == 0:
            for i in range(5): es_ring(mb, (0, 0, -.28+i*.14), .234, .004, '#D8CCA8', 'z', 20)
    eo_wheel(mb, R, -.47, 0, z, .31, 8)
    es_ring(mb, (.45, 0, z), .25, .024, EO_WOOD, 'x', L3(20, 14, 8))
    es_wood(mb, R, (X+.24, 0, z), (.07, .07, .20), EO_DARK, 2)
    # spola verticale
    eg_cyl(mb, (X, Y, 1.40), (X, Y, 1.74), .022, EO_DARK)
    with put(mb, X, Y, 0):
        es_rev(mb, ((0, 1.43, .9), (.095, 1.43, .9), (.095, 1.46, 1.1), (.07, 1.47, 1.), (.072, 1.66, 1.1), (.095, 1.67, 1.), (.095, 1.70, 1.2), (0, 1.70, 1.)), L3(18, 12, 8), '#EADFC0')
    # fili
    if C.lod < 2:
        for i in range(L3(9, 5, 0)):
            x = -.40+i*.10; es_dome(mb, (x, Y, 1.40), .018, EO_DARK, (0, 0, 1))
            es_tube(mb, [(x, Y, 1.40), (x*.85+.02, .04, z+.232)], .0032, '#F4ECD4', 3, caps=False)
            es_tube(mb, [(x, Y, 1.40), (min(X, x+.14), Y, 1.38)], .0032, '#F4ECD4', 3, caps=False)
        es_tube(mb, [(X, Y-.07, 1.55), (.20, -.02, z+.235)], .0034, '#F4ECD4', 3, caps=False)
        es_tube(mb, [(.10, -.23, z), (.30, -.52, .15)], .0034, '#F4ECD4', 3, caps=False)
    es_rope(mb, [(X+.12, -Y, 1.0), (X+.13, -Y-.02, .82)], .012); es_tassel(mb, R, (X+.13, -Y-.02, .82), .26, .055, '#E8DCC0')
    es_wood(mb, R, (X+.06, -Y, 1.0), (.20, .06, .06), EO_DARK, 0)
    with put(mb, .34, -.56, 0):
        es_rev(mb, ((0, 0, .7), (.07, 0, .7), (.13, .09, 1.1), (.115, .10, 1.2), (.09, .075, .6), (0, .06, .7)), L3(18, 12, 8), '#9A7450', smooth=True)
        eo_disc(mb, (0, 0, .078), .095, '#E8DCC0')
    es_grass(mb, R, [(-X-.1, -Y), (X+.1, Y), (-X, Y+.1)], .6)
    return mb, [((-.78, -.42, -.05), (.92, .42, 1.45)), ((.20, -.70, -.05), (.48, -.42, .11))]


def mountain_indigo_vat(_):
    """Orcio della tintura indaco con la pala, un panno steso sul bordo, colature e un ramo di indaco."""
    mb = MB(); S, R = el_rng('mountain_indigo_vat')
    n = L3(34, 22, 12)
    es_rev(mb, ((0, .0, .6), (.42, .0, .65), (.56, .12, .85), (.65, .36, 1.0), (.64, .55, 1.12), (.56, .74, 1.15), (.59, .77, 1.25), (.585, .81, 1.3), (.53, .815, 1.1), (.50, .73, .55), (0, .72, .6)), n, '#3E6490', smooth=True)
    es_rev(mb, ((.655, .405, .9), (.648, .465, 1.0)), n, '#2E4870')
    es_rev(mb, ((.425, .002, .8), (.475, .045, .8)), n, '#7A5A3C')
    es_rev(mb, ((.52, .755, .8), (.40, .765, 1.0), (.20, .762, .9), (0, .767, 1.1)), n, '#1E2C78', smooth=True)
    if C.lod < 2:
        for i in range(L3(16, 9, 0)):
            a = R.uniform(0, 6.28); L = R.uniform(.10, .34); w = R.uniform(.012, .028); P_ = [(.595, .775), (.572, .745), (.612, .66), (.645, .55)]; P_ = P_[:2 if L < .12 else 3 if L < .24 else 4]
            for j, ((r0, z0), (r1, z1)) in enumerate(zip(P_, P_[1:])):
                q = lambda r_, z_, s_: Vector((math.cos(a+s_/r_)*(r_+.008), math.sin(a+s_/r_)*(r_+.008), z_))
                k0, k1 = 1-j*.25, 1-(j+1)*.25
                es_add(mb, [q(r0, z0, -w*k0), q(r1, z1, -w*k1), q(r1, z1, w*k1), q(r0, z0, w*k0)], [(0, 1, 2, 3)], '#22347A', 1.)
    es_tube(mb, [(.06, -.02, .74), (.24, .0, .98), (.46, .03, 1.32)], [.042, .034, .044], '#A07244', L3(10, 7, 5), r=W_PAINT[2])
    es_ring(mb, (.44, .028, 1.29), .030, .010, EO_DARK, 'y')
    with put(mb, .05, -.022, .76, 0, 0, 36): es_wood(mb, R, (0, 0, 0), (.20, .05, .30), '#A07244', 2)
    a0 = -.78
    def cloth(u, v):
        a = a0+(u-.5)*.72; pr = [(.43, .785), (.53, .835), (.62, .815), (.645, .70), (.69, .54), (.69, .34)]
        t = v*(len(pr)-1); j = min(len(pr)-2, int(t)); f = t-j; r_, z_ = lerp(pr[j][0], pr[j+1][0], f), lerp(pr[j][1], pr[j+1][1], f)
        r_ += .022*math.sin(u*17+v*4)*min(1, v*2); return Vector((math.cos(a)*r_, math.sin(a)*r_, z_+(.05*math.sin(u*7) if v > .9 else 0)))
    eg_cloth(mb, cloth, [0, .15, .32, .5, .68, .85, 1], [lambda u: .55+.06*math.sin(u*9), lambda u: .82+.05*math.sin(u*13)], ['#E4DCC0', '#8CA4C8', '#33467A'], 16, top=.84)
    es_tube(mb, [(-.98, -.40, .02), (-.70, -.52, .035), (-.40, -.62, .02)], .010, '#2E3C58', 4)
    for x, sg in ((-.92, 1), (-.85, -1), (-.76, 1), (-.68, -1), (-.60, 1), (-.52, -1), (-.44, 1)):
        for k in (0, .5): eg_leaf(mb, (x+k*.03, -.40-(x+.98)*.38, .025+k*.04), (.55+k*.3, sg*.75, .10), .17, R.choice(('#33467A', '#475F96', '#2A3A66')))
    es_grass(mb, R, [(.55, -.45), (-.60, .35), (.25, .65)], .6)
    return mb, [((-.66, -.66, -.05), (.66, .66, .83))]


def mountain_potter_wheel(_):
    """Tornio da vasaio su banco di legno: piatto di pietra con il vaso in lavorazione, ciotola, spugna, pedale e orcio."""
    mb = MB(); S, R = el_rng('mountain_potter_wheel')
    X, Y = .60, .46; H = .52
    for x in (-X, X):
        for y in (-Y, Y): es_wood(mb, R, (x, y, H/2), (.11, .11, H), EO_WOOD, 2)
        es_wood(mb, R, (x, 0, .16), (.07, 2*Y, .09), EO_DARK, 1); es_wood(mb, R, (x, 0, H), (.16, 2*Y+.16, .10), '#96683E', 1)
    for y in (-Y, Y): es_wood(mb, R, (0, y, H), (2*X-.12, .14, .10), '#96683E', 0); es_wood(mb, R, (0, y, .24), (2*X-.08, .06, .07), EO_DARK, 0)
    es_wood(mb, R, (0, 0, .47), (2*X-.10, 2*Y-.10, .05), '#6E4A30', 0)
    es_ring(mb, (0, .03, .57), .44, .035, EO_WOOD, 'z', L3(30, 20, 12))
    with put(mb, 0, .03, 0):
        es_rev(mb, ((0, .50, .8), (.37, .50, .8), (.39, .56, 1.0), (.37, .62, 1.15), (.30, .625, .9), (0, .63, 1.05)), L3(30, 20, 12), '#8E8680', smooth=False)
        es_ring(mb, (0, 0, .628), .23, .008, '#9A7458', 'z', L3(24, 16, 8))
        es_rev(mb, ((0, .625, .7), (.14, .628, .75), (.205, .70, .9), (.22, .79, 1.1), (.18, .87, 1.15), (.12, .91, .9), (.125, .945, 1.1), (.155, .965, 1.3), (.135, .975, 1.0), (.10, .95, .55), (.09, .88, .4), (0, .87, .35)), L3(24, 16, 10), '#9A6644', smooth=True)
    with put(mb, -.44, -.22, H+.05):
        es_rev(mb, ((0, 0, .7), (.12, 0, .7), (.145, .085, 1.1), (.125, .09, 1.2), (.115, .055, .6), (0, .055, .7)), L3(18, 12, 8), '#6E625C', smooth=True); eo_disc(mb, (0, 0, .07), .116, '#8A6A50')
    es_block(mb, R, (.12, -.45, H+.10), (.20, .13, .085), '#B4A448', 14, jit=.14); [es_moss(mb, R, (.12+R.uniform(-.06, .06), -.45+R.uniform(-.04, .04), H+.14), .022, '#8A8A38') for _ in range(L3(4, 2, 0))]
    es_tube(mb, [(-.30, -.46, H+.075), (-.08, -.48, H+.075)], .016, '#B08450', 6); es_tube(mb, [(-.08, -.48, H+.075), (-.03, -.485, H+.075)], [.016, .003], EO_IRON, 6)
    es_tube(mb, [(.55, .30, H+.05), (.55, .30, H+.16)], [.035, .028], '#A07A48', L3(10, 7, 5)); es_dome(mb, (.55, .30, H+.16), .042, '#A07A48', (0, 0, 1), 8, 1.1)
    es_beam2(mb, R, (-.20, -.30, .24), (-.44, -.80, .05), .045, .20, '#96683E'); es_wood(mb, R, (-.42, -.76, .09), (.26, .08, .05), EO_DARK, 0)
    eg_jar(mb, R, (.86, -.34, 0), .18, .34, '#8A5A3C', '#9A6A44', stripe='#6E4430')
    nap = lambda u, v: Vector((.55+(u-.5)*.30-(v-.5)*.08, -.74+(v-.5)*.20+(u-.5)*.06, .018+.012*math.sin(u*8+v*5)))
    eg_cloth(mb, nap, [0, .25, .5, .75, 1], [lambda u: .5], ['#B8A468', '#AC985C'], 5, top=.02)
    es_grass(mb, R, [(-.75, .45), (.70, .50), (-.68, -.55), (.62, -.60)], .5)
    return mb, [((-.68, -.56, -.05), (.68, .56, .66)), ((-.22, -.19, .66), (.22, .25, .99)), ((.68, -.52, -.05), (1.04, -.16, .34))]


def mountain_log_gong(_):
    """Portale rosso col tronco sospeso da battere: traversa sagomata, legature, nappe con perle di giada e piedi su pietra."""
    mb = MB(); S, R = el_rng('mountain_log_gong')
    X = .85
    for x in (-X, X):
        es_red(mb, R, (x, 0, 1.10), (.17, .18, 1.86), chips=5, long=2)
        es_red(mb, R, (x, 0, .22), (.22, 1.00, .15), chips=4, long=1)
        for sy in (-1, 1):
            es_beam2(mb, R, (x, sy*.42, .28), (x, sy*.10, .72), .11, .13, '#8E3A24'); eo_stone(mb, S, (x, sy*.42, .075), (.34, .28, .15), R.uniform(-6, 6))
            es_moss(mb, R, (x+R.uniform(-.1, .1), sy*.52, .02), .06)
        es_lash(mb, (x, 0, 1.90), 'z', .11, .115, 3, .022)
    eg_sweep(mb, R, [(-1.22, 0, 2.20), (-.90, 0, 2.08), (-.45, 0, 2.10), (-.28, 0, 2.27), (.28, 0, 2.27), (.45, 0, 2.10), (.90, 0, 2.08), (1.22, 0, 2.20)], .19, .20, EO_RED, L3(28, 16, 8), ends='#8E2C18')
    es_wood(mb, R, (0, 0, 1.82), (2*X, .10, .11), '#8E3A24', 0)
    for x in (-.14, .14): es_lash(mb, (x, 0, 2.27), 'x', .11, .115, 2, .022)
    es_rope(mb, [(0, -.11, 2.20), (0, -.08, 1.60), (0, -.14, 1.00)], .030); es_knot(mb, (0, -.11, 1.86), .055)
    zl = .86
    es_tube(mb, [(-.48, -.02, zl), (.46, -.02, zl)], .15, '#8A603C', L3(18, 12, 8), smooth=True, r=W_PAINT[3])
    for x, sg in ((-.48, -1), (.46, 1)):
        es_tube(mb, [(x, -.02, zl), (x+sg*.012, -.02, zl)], .132, '#C49464', L3(18, 12, 8)); es_ring(mb, (x+sg*.016, -.02, zl), .075, .006, '#8E6840', 'x')
    es_lash(mb, (.0, -.02, zl), 'x', .157, .157, 3, .022)
    es_rope(mb, [(0, -.17, zl), (.01, -.19, zl-.30)], .022); es_knot(mb, (.01, -.19, zl-.31), .040)
    for x, z in ((-1.10, 2.08), (1.10, 2.08)):
        es_rope(mb, [(x, -.02, z), (x, -.04, z-.36)], .011)
        for q, col in ((.20, '#3F8E70'), (.29, '#A8342A')): es_knot(mb, (x, -.035, z-q), .040, col)
        es_tassel(mb, R, (x, -.04, z-.36), .26, .050)
    es_grass(mb, R, [(-X-.2, .35), (X+.2, -.35), (-X+.2, -.45)], .6)
    return mb, [((sg*X-.18, -.56, -.05), (sg*X+.18, .56, .55)) for sg in (-1, 1)]+[((sg*X-.10, -.10, .55), (sg*X+.10, .10, 2.0)) for sg in (-1, 1)]+[((-1.22, -.11, 2.0), (1.22, .11, 2.38)), ((-.50, -.18, .70), (.48, .14, 1.02))]


def mountain_lantern_pole(_):
    """Palo di bambu con braccio e saetta di corda, lanterna di carta accesa e piede su pietre."""
    mb = MB(); S, R = el_rng('mountain_lantern_pole')
    px = -.45
    for i, (x, y) in enumerate(((-.18, -.18), (.18, -.18), (-.18, .18), (.18, .18))): eo_stone(mb, S, (px+x, y, .07), (.36, .36, .15+.008*i), R.uniform(-3, 3))
    for _ in range(L3(8, 4, 0)): es_moss(mb, R, (px+R.uniform(-.36, .36), R.choice((-.37, .37)), R.uniform(.02, .11)), R.uniform(.035, .07))
    eo_bamboo(mb, [(px, 0, .13), (px, 0, 2.72)], .052, step=.42)
    for dx, dy in ((-.28, 0), (.28, 0), (0, -.28), (0, .28)): eo_bamboo(mb, [(px+dx, dy, .16), (px+dx*.12, dy*.12, .62)], .026, step=.5, ends=False)
    es_lash(mb, (px, 0, .60), 'z', .075, .075, 4, .016); es_lash(mb, (px, 0, .20), 'z', .085, .085, 3, .016)
    eo_bamboo(mb, [(px-.16, 0, 2.46), (px+.35, 0, 2.55), (.55, 0, 2.60)], .040, step=.38)
    es_lash(mb, (px, 0, 2.49), 'z', .072, .072, 4, .016)
    es_rope(mb, [(px, -.05, 1.90), (px+.18, -.04, 2.08), (px+.26, -.03, 2.36), (px+.50, -.01, 2.54)], .022)
    es_knot(mb, (px, -.06, 1.90), .040); es_lash(mb, (px+.52, 0, 2.56), 'x', .05, .05, 3, .014)
    x = .34
    es_lash(mb, (x, 0, 2.575), 'x', .048, .048, 3, .014)
    for sg in (-1, 1): es_rope(mb, [(x, 0, 2.54), (x+sg*.10, 0, 2.20)], .012)
    es_rope(mb, [(x, 0, 2.54), (x, 0, 2.14)], .014)
    es_paper_lantern(mb, R, (x, 0, 2.18), .30, 1)
    es_grass(mb, R, [(px-.45, -.2), (px+.42, .25), (px+.30, -.45)], .7)
    return mb, [((px-.36, -.36, -.05), (px+.36, .36, .16)), ((px-.09, -.09, .16), (px+.09, .09, 2.75)), ((x-.30, -.30, 1.45), (x+.30, .30, 2.15))]


EIGHT_TOOLS = {f.__name__: f for f in (mountain_sickle, mountain_rice_seedlings, mountain_plow, mountain_thresher, mountain_tea_basket, mountain_tea_roaster, mountain_rice_roller,
                                       mountain_bamboo_saw, mountain_silk_reel, mountain_indigo_vat, mountain_potter_wheel, mountain_log_gong, mountain_lantern_pole)}
