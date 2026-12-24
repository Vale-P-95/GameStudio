# ---------- Scrivenhold, giardini pensili (tavola 206): pergole di ferro con la vite, aiuole di calcare fiorite, graticci d'edera, comignoli con la lanterna.
GGREEN = ('#4F7A38', '#6E9446', '#3D612E')

def pergola(R):
    """Pergola 3 x 3 m: quattro colonnine di ferro su plinti, traverse, vite sopra e due cassette di fiori."""
    mb = MB(); a = 1.5; H = 2.6
    for x in (-a, a):
        for y in (-a, a):
            lbox(mb, x-.17, x+.17, y-.17, y+.17, 0, .28, 1.05)
            with tint(mb, KIRON):
                rod(mb, R, (x, y, .28), (x, y, H), .045)
                for sx, sy in ((-1 if x > 0 else 1, 0), (0, -1 if y > 0 else 1)):        # saette curve agli angoli
                    cord(mb, [Vector((x+sx*.55*math.sin(t*math.pi/2), y+sy*.55*math.sin(t*math.pi/2), H-.55*math.cos(t*math.pi/2))) for t in (i/6 for i in range(7))], .018, KIRON)
    with tint(mb, '#3F3530'):
        for y in (-a, a): cut_box(mb, -a-.3, a+.3, y-.06, y+.06, H+.12, .12, 1.)
        for i in range(7): x = lerp(-a, a, i/6); cut_box(mb, x-.035, x+.035, -a-.3, a+.3, H+.19, .07, 1.1)
    def top(u, v): return Vector((lerp(-a-.2, a+.2, u), lerp(-a-.2, a+.2, v), H+.22+.10*R.random())), Vector((0, 0, 1))
    ivy(mb, R, top, 900, .11, GGREEN)
    for x in (-a, a):                                                                    # vite che scende dai pali
        with put(mb, x, -a, 0): vines(mb, R, (0,), H, d=.08, spread=.14, dens=1.6, cols=GGREEN)
    for sg in (-1, 1):
        lbox(mb, sg*a-.22, sg*a+.22, -.9, .9, 0, .42, 1.0)
        bushes(mb, R, ((sg*a, -.45, .30, .34), (sg*a, .45, .30, .34)), GGREEN, '#C9486A' if sg < 0 else '#E8C25A')
    lantern(mb, R, 0, 0, H-.35)
    return mb, [((x-.17, y-.17, 0), (x+.17, y+.17, H)) for x in (-a, a) for y in (-a, a)] + [((sg*a-.22, -.9, 0), (sg*a+.22, .9, .7)) for sg in (-1, 1)]

def planter_bed(kind):
    def go(R):
        """Aiuola rialzata di calcare, 2,6 x 0,9 m, con cespugli, fiori e ciuffi che traboccano."""
        mb = MB(); W, D, H = 1.3, .45, .55
        for i in range(3): x0, x1 = lerp(-W, W, i/3), lerp(-W, W, (i+1)/3); lbox(mb, x0+.005, x1-.005, -D, D, 0, H-.10, .98+.07*(i % 2))
        lbox(mb, -W-.07, W+.07, -D-.07, D+.07, H-.10, H, 1.16)
        cols = ('#C9486A', '#D9533F') if kind == 'a' else ('#E8C25A', '#B9A7E0')
        bushes(mb, R, ((-.8, 0, H-.12, .48), (.05, .05, H-.12, .62 if kind == 'a' else .44), (.85, -.03, H-.12, .46)), GGREEN, cols[0])
        with put(mb, 0, 0, H): flowers(mb, R, [(R.uniform(-W+.15, W-.15), R.uniform(-D+.08, D-.08)) for _ in range(L3(22, 10, 0))], cols[1])
        return mb, [((-W-.07, -D-.07, 0), (W+.07, D+.07, H+.3))]
    return go

def trellis(R):
    """Graticcio di legno a losanghe, 2,6 x 3,4 m, addossato al muro (y = 0), coperto d'edera e roselline."""
    mb = MB(); W, H = 1.3, 3.4
    with tint(mb, '#6A4A34'):
        for x in (-W, W): cut_box(mb, x-.05, x+.05, -.14, -.04, H, H, 1.)
        for z in (.25, H-.05): cut_box(mb, -W, W, -.14, -.06, z+.04, .08, 1.1)
        for k in range(-7, 9):
            for sg in (-1, 1):
                x0 = -W+k*.45 if sg > 0 else W-k*.45; pts = [(x0+sg*t, .25+t) for t in (i*.05 for i in range(64)) if -W <= x0+sg*t <= W and .25+t <= H]
                if len(pts) > 3: rod(mb, R, (pts[0][0], -.09, pts[0][1]), (pts[-1][0], -.09, pts[-1][1]), .016)
    with put(mb, 0, -.12, 0): vines(mb, R, (-.9, .15, .8), H, d=.12, spread=.32, dens=2.0, cols=GGREEN, lim=(-W, W))
    with tint(mb, '#C9486A'):
        for _ in range(L3(40, 16, 0)): x, z = R.uniform(-W+.1, W-.1), R.uniform(.5, H-.3); boulder(mb, R, (x, -.30, z), (.045, .03, .045), .2)
    lbox(mb, -W-.1, W+.1, -.45, 0, 0, .30, 1.0); bushes(mb, R, ((-.7, -.24, .2, .30), (.7, -.24, .2, .30)), GGREEN)
    return mb, [((-W-.1, -.45, 0), (W+.1, 0, .6))]

def chimney(R):
    """Comignolo alto di calcare con fasce, gabbia accesa in cima e cappello d'ardesia: sta sui tetti."""
    mb = MB()
    lbox(mb, -.55, .55, -.45, .45, 0, 2.6, 1.0); lbox(mb, -.68, .68, -.58, .58, 2.6, 2.85, 1.15); lbox(mb, -.45, .45, -.38, .38, 2.85, 3.6, 1.05)
    with tint(mb, '#FFB450'): lathe(mb, [(.36, 3.6, 1), (.36, 4.15, 1)], FIRE, n=8)
    for x in (-.36, -.12, .12, .36):
        for y in (-.31, .31): lbox(mb, x-.045, x+.045, y-.045, y+.045, 3.6, 4.15, 1.12)
    lbox(mb, -.55, .55, -.48, .48, 4.15, 4.32, 1.18)
    with tint(mb, AROOF): cut_box(mb, -.46, .46, -.40, .40, 4.50, .18, 1.); cut_box(mb, -.28, .28, -.24, .24, 4.72, .22, .9)
    for x in (-.2, .2):
        with tint(mb, '#A0533C'): rod(mb, R, (x, 0, 4.7), (x, 0, 5.15), .09)
    return mb, [((-.55, -.45, 0), (.55, .45, 4.3))]

GARDENS206 = {"hold_pergola": pergola, "hold_bed_a": planter_bed('a'), "hold_bed_b": planter_bed('b'), "hold_trellis": trellis, "hold_roof_chimney": chimney}
