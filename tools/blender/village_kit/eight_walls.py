"""Eight Vales, muri e recinti (tavola eight-vales-dettagli-5-muri, approvata il 24/12).
Moduli di 3 m lungo X, fronte -Y, origine al centro a terra, metri. Nomi interni col prefisso ea_.
Struttura (S) e dettagli (R) seminati dal nome come in eight_land.py: i LOD coincidono."""
ea_SLATE = ('#6E7480', '#5F6672', '#7C828C', '#686E7A', '#747A80')
ea_TILE = ('#47516A', '#3D465C', '#525C74')
ea_PLASTER, ea_ROPE_WOOD, ea_BAMBOO = '#DDCFB4', '#6A4A30', '#C9A040'


def ea_stone(mb, S, c, size, rz=0., jit=.07, cheap=False, col=None, bev=None):
    el_block(mb, S, c, size, rz, col or S.choice(ea_SLATE), jit, bev, cheap=cheap or C.lod > 0)


def ea_courses(mb, S, x0, x1, y, z0, z1, t=.34, course=.26, wd=(.4, .7), cheap=False):
    """Corsi di conci di ardesia lungo X, a giunti sfalsati."""
    nz = max(1, round((z1-z0)/(course*L3(1, 1, 2)))); h = (z1-z0)/nz
    for j in range(nz):
        x = x0; first = .65 if j % 2 else 1.
        while x < x1-.01:
            w = S.uniform(*wd)*L3(1, 1.2, 2.)*first; first = 1.
            w = x1-x if x1-x-w < wd[0]*.6 else w
            ea_stone(mb, S, (x+w/2, y, z0+(j+.5)*h), (w-.014, t*S.uniform(.94, 1.06), h-.012), S.uniform(-.8, .8), cheap=cheap)
            x += w


def ea_foot(mb, R, spots, s=.9):
    """Ciuffi d'erba, muschio e qualche fiorellino ai piedi."""
    es_grass(mb, R, spots[::L3(1, 1, 2)], s)
    el_moss(mb, R, [(x, y+.06, .03) for x, y in spots], (.05, .11))
    if C.lod == 0:
        for x, y in spots[::2]:
            for _ in range(3): es_dome(mb, (x+R.uniform(-.1, .1), y-R.uniform(0, .08), R.uniform(.08, .16)), .022, '#EDEBF4', (0, -.4, 1), 5, .5)


def ea_ivy(mb, R, x, y, z0, z1, k=50):
    for _ in range(L3(k, k//3, k//8)):
        t = R.random(); p = (x+R.gauss(0, .07)+.08*math.sin(t*7), y+R.uniform(-.02, .02), lerp(z0, z1, t**1.3))
        s = R.uniform(.035, .06)*L3(1, 1.5, 2.4); a = R.uniform(0, 6.28)
        u, v = Vector((math.cos(a), 0, math.sin(a)))*s, Vector((-math.sin(a), 0, math.cos(a)))*s*.65; p = Vector(p)
        es_add(mb, [p-u, p+v, p+u, p-v], [(0, 3, 2, 1)], R.choice(EL_GREENS), R.uniform(.85, 1.1))


def ea_tiles(mb, R, x0, x1, ye, ze, yr, zr, up=.10, step=.27, nr=3):
    """Falda di tegole da ye, ze (gronda) a yr, zr (colmo): canali piatti e coppi tondi, gronda rialzata alle testate."""
    n = max(1, round((x1-x0)/(step*L3(1, 1.3, 2.4)))); w = (x1-x0)/n; m = L3(5, 3, 2); side = 1 if ye < yr else -1

    def pt(x, v, lift=0.):
        e = abs(2*(x-x0)/(x1-x0)-1)**4
        return Vector((x, lerp(ye, yr, v), lerp(ze, zr, v**1.35)+up*e*(1-v)+lift))
    nx = max(2, L3(n, 6, 3)); vs = [pt(lerp(x0, x1, i/nx), j/m) for j in range(m+1) for i in range(nx+1)]; q = nx+1
    F = [(j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i) for j in range(m) for i in range(nx)]
    es_add(mb, vs, F if side > 0 else [f[::-1] for f in F], '#333B4E', .85)
    es_add(mb, [p-Vector((0, 0, .06)) for p in vs], [f[::-1] for f in F] if side > 0 else F, '#4A3426', .8)
    es_add(mb, [pt(lerp(x0, x1, i/nx), 0, dz) for dz in (0, -.06) for i in range(nx+1)], [(i, q+i, q+i+1, i+1)[::side] for i in range(nx)], '#2E3546', .9)
    for i in range(n+1):
        x = x0+i*w; col = R.choice(ea_TILE); r = min(.062, w*.26)
        P_, rr = [], []
        rows = L3(nr, 2, 1)
        for j in range(rows):
            a, b = j/rows, (j+1)/rows
            P_ += [pt(x, a, .035), pt(x, b, .02)]; rr += [r*1.12, r*.84]
        es_tube(mb, P_, rr, col, L3(5, 4, 3), smooth=False)
        if C.lod < 2: es_dome(mb, pt(x, 0, .035), r*.9, '#5A647C', (0, -side, 0), 6, .5)


def ea_ridge(mb, R, x0, x1, y, z, r=.085, ends=True):
    """Colmo: cordone di tegole con le punte rialzate."""
    k = L3(10, 6, 3); P_ = [(lerp(x0, x1, i/k), y, z+.13*abs(2*i/k-1)**5) for i in range(k+1)]
    es_tube(mb, P_, r, '#384055', L3(7, 5, 4), smooth=False)
    es_tube(mb, [(p[0], p[1], p[2]+r*.95) for p in P_], r*.55, '#525C74', L3(6, 4, 3), smooth=False)
    if ends:
        for x in (x0, x1): es_block(mb, R, (x, y, z+.15), (.1, r*2.1, r*2.6), '#475168', 0, .03, .02, PLASTER, 1.)


def ea_plinth(mb, S, h=.34, t=.42, x0=-1.5, x1=1.5):
    el_core(mb, ((x0+x1)/2, 0, h/2), (x1-x0-.06, t-.1, h-.04))
    ea_courses(mb, S, x0, x1, 0, 0, h, t, h, (.45, .75))


# ---------- i pezzi
def mountain_wall_spring(_):
    """Muro di sostegno con bocca di fonte, piano lastricato, scaletta a destra e paletto rosso."""
    mb = MB(); S, R = el_rng('mountain_wall_spring'); H = 1.0
    el_core(mb, (0, .42, H/2-.06), (2.86, .9, H-.14))
    ea_courses(mb, S, -1.5, 1.5, -.05, 0, H-.1, .3, .3)
    ea_courses(mb, S, -1.5, 1.5, .9, 0, H-.1, .26, .45, (.6, .9), True)
    for x in (-1.37, 1.37):
        for j in range(3): ea_stone(mb, S, (x, .42, .15+j*.3), (.26, .66, .29), cheap=True)
    nx = L3(5, 4, 3)
    for i in range(nx):
        for j in range(2):
            ea_stone(mb, S, (-1.5+(i+.5)*3/nx+(j*.08 if 0 < i < nx-1 else 0), -.22+(j+.5)*.62, H-.055), (3/nx-.03, .6, .11), S.uniform(-2, 2))
    N = 5; rise = H/N; run = .22; y0 = -.2-N*run
    for i in range(N):
        y = y0+i*run; z = (i+1)*rise
        ea_stone(mb, S, (.93, y+run/2+.02, z-.05), (.86, run+.06, .1))
        el_core(mb, (.93, y+run/2+.01, (z-.08)/2), (.82, run-.02, z-.07))
        for x in (.43, 1.42): ea_stone(mb, S, (x, y+run/2, z/2-.03), (.15, run-.012, z-.02), cheap=True)
    # bocca di pietra e getto
    ea_stone(mb, S, (-.3, -.23, .56), (.34, .14, .3), col='#8A8E98')
    ea_stone(mb, S, (-.3, -.37, .53), (.2, .24, .13), col='#7E828C')
    m = L3(8, 5, 3); P_ = [(-.3, -.48-.14*(i/m), .5-.48*(i/m)**2) for i in range(m+1)]
    es_tube(mb, P_, [.035+.02*i/m for i in range(m+1)], '#BFE4F2', L3(8, 5, 4), k=1.15)
    es_rev_pts = [(-.3+math.cos(a)*.24, -.6+math.sin(a)*.17, .025) for a in [i*6.283/L3(12, 8, 6) for i in range(L3(12, 8, 6))]]
    es_add(mb, es_rev_pts, [tuple(range(len(es_rev_pts)))], '#9CCFE6', 1.1)
    # paletto rosso col cappello
    es_red(mb, R, (1.28, .68, H+.27), (.17, .17, .54), chips=4, long=2)
    for dz, w, c in ((.57, .24, '#3A3038'), (.66, .17, ES_RED), (.73, .23, '#3A3038')):
        es_block(mb, R, (1.28, .68, H+dz), (w, w, .08), c, 0, .03, .015, PLASTER, 1.)
    el_moss(mb, R, [(R.uniform(-1.45, 1.3), R.choice((-.2, .1, .85)), H+.005) for _ in range(12)]+[(R.uniform(-1.4, .2), -.2, R.uniform(.05, .6)) for _ in range(5)], (.07, .16))
    el_grass(mb, R, [(-1.3, .2, H), (-.4, .82, H), (-1.35, .75, H)], 1.3)
    ea_foot(mb, R, [(-1.35, -.27), (-.7, -.27), (.25, -.9), (1.45, -1.25)])
    return mb, [((-1.5, -.2, 0), (1.5, 1.03, H)), ((.36, y0, -.2), (1.5, -.2, 0), .02, H), ((1.18, .58, H), (1.38, .78, H+.77))]


def mountain_wall_plaster(_):
    """Schermo d'intonaco in telaio laccato su zoccolo di pietra, con rampicante."""
    mb = MB(); S, R = el_rng('mountain_wall_plaster')
    ea_plinth(mb, S)
    for x in (-1.39, 1.39): es_red(mb, R, (x, 0, 1.21), (.22, .28, 1.74), chips=10, long=2)
    es_red(mb, R, (0, 0, .41), (2.6, .24, .15), chips=5, long=0)
    es_red(mb, R, (0, 0, 2.03), (3.0, .31, .17), chips=8, long=0)
    es_red(mb, R, (.12, 0, 1.22), (.17, .23, 1.48), chips=5, long=2)
    for x0, x1 in ((-1.28, .04), (.2, 1.28)):
        es_block(mb, R, ((x0+x1)/2, 0, 1.22), (x1-x0+.02, .13, 1.48), ea_PLASTER, 0, .006, .01, PLASTER, 1.)
        for y in (-.068, .068):
            for k in range(L3(3, 2, 0)):
                p = [(R.uniform(x0+.15, x1-.15), R.uniform(.6, 1.8))]
                for _i in range(4): p.append((p[-1][0]+R.uniform(-.09, .09), p[-1][1]-R.uniform(.04, .13)))
                if y < 0: es_line(mb, p, .009, y, '#9C8C74')
    ea_ivy(mb, R, -1.35, -.17, .1, 1.2, 70); ea_ivy(mb, R, -1.05, -.23, .1, .55, 25)
    ea_foot(mb, R, [(-1.4, -.27), (-.9, -.27), (1.35, -.26)])
    return mb, [((-1.5, -.21, 0), (1.5, .21, 2.12))]


def mountain_wall_lattice(_):
    """Parete a grata con carta, telaio rosso e cappello di tegole."""
    mb = MB(); S, R = el_rng('mountain_wall_lattice')
    ea_plinth(mb, S, .3, .46)
    for x in (-1.36, 1.36): es_red(mb, R, (x, 0, 1.25), (.2, .24, 1.92), chips=8, long=2)
    es_red(mb, R, (0, 0, .4), (2.55, .2, .2), chips=4, long=0)
    es_red(mb, R, (0, 0, 2.06), (2.55, .2, .16), chips=4, long=0)
    es_red(mb, R, (0, 0, 2.24), (3.0, .28, .15), chips=4, long=0)
    es_block(mb, R, (0, .01, 1.23), (2.52, .05, 1.54), '#F6E8C4', 0, 0, 0, PLASTER, 1.05)
    for y in (-.045, .065):
        front = y < 0
        if not front and C.lod == 2: continue
        for x in (-.66, .66, 0): es_bar(mb, (x, y, .49), (x, y, 1.99), .09 if x == 0 else .06, .05, '#A8361F')
        for x in ((-1.03, -.31, .31, 1.03) if C.lod < 2 else ()): es_bar(mb, (x, y, .49), (x, y, 1.99), .045, .04, '#B8452A')
        for z in (.74, 1.24, 1.74): es_bar(mb, (-1.27, y-.004, z), (1.27, y-.004, z), .05, .045, '#B8452A')
        if C.lod == 0 and front:
            for x in (-1.15, .82):
                for z0 in (.57, 1.82):
                    for a, b in (((x, z0), (x+.33, z0)), ((x+.33, z0), (x+.33, z0+.11)), ((x, z0), (x, z0+.11))):
                        es_bar(mb, (a[0], y-.008, a[1]), (b[0], y-.008, b[1]), .028, .03, '#C0502F')
    for sg in (-1, 1): ea_tiles(mb, R, -1.6, 1.6, sg*.42, 2.3, 0, 2.6, .13, .25)
    ea_ridge(mb, R, -1.6, 1.6, 0, 2.63)
    es_rev_c = [(.11, 0, .8), (.15, .2, 1.1), (.13, .22, .7)]
    with put(mb, -1.2, -.31, .02): es_rev(mb, es_rev_c, L3(8, 6, 5), '#7A5A44')
    el_bush(mb, R, (-1.2, -.31, .18), .34, 60)
    ea_foot(mb, R, [(-.85, -.29), (1.1, -.29), (1.45, -.26)])
    return mb, [((-1.5, -.23, 0), (1.5, .23, 2.6))]


def mountain_wall_gate(_):
    """Portone rosso a due ante con tettuccio di tegole, battenti di bronzo, nappe e soglia."""
    mb = MB(); S, R = el_rng('mountain_wall_gate')
    for x in (-1.2, 1.2):
        ea_stone(mb, S, (x, 0, .13), (.5, .56, .26))
        es_red(mb, R, (x, 0, 1.4), (.28, .32, 2.3), chips=4, long=2)
        es_red(mb, R, (x*1.13, -.02, .36), (.16, .38, .2), chips=2)
    for i in range(8):
        x = -1.05+(i+.5)*2.1/8
        es_wood(mb, R, (x, .03, 1.19), (2.1/8-.008, .1, 2.08), '#A82E1C', long=2)
    for x in (-.53, .53):
        for z in (.36, 1.02, 1.72, 2.1):
            es_red(mb, R, (x, -.035, z), (.98, .06, .09), chips=1, long=0)
        for dx in (-.46, .46): es_red(mb, R, (x+dx, -.04, 1.23), (.08, .06, 1.9), chips=1, long=2)
    for x in (-.24, .24):
        es_dome(mb, (x, -.07, 1.34), .12, '#7A5A2C', (0, -1, 0), L3(12, 8, 6), .5)
        es_ring(mb, (x, -.14, 1.2), .12, .022, '#B08A45', 'y', L3(12, 8, 6))
    es_red(mb, R, (0, 0, 2.36), (2.75, .3, .22), chips=3, long=0)
    es_red(mb, R, (0, 0, .09), (2.2, .24, .16), chips=3, long=0)
    ea_stone(mb, S, (0, -.3, .06), (1.6, .3, .12), col='#848A92')
    es_red(mb, R, (0, 0, 2.62), (2.1, .22, .12), chips=3, long=0)
    for x in (-.75, 0, .75): es_wood(mb, R, (x, 0, 2.52), (.14, .22, .14), '#8A2A1A', long=2)
    # frontoncino curvo e tettuccio
    es_add(mb, [(-1.35, -.06, 2.68), (1.35, -.06, 2.68), (.55, -.06, 2.98), (0, -.06, 3.06), (-.55, -.06, 2.98)], [(0, 1, 2, 3, 4)], '#96301E', .9)
    for sg in (-1, 1):
        ea_tiles(mb, R, -1.6, 1.6, sg*.7, 2.66, 0, 3.14, .2, .31, 2)
        P_ = [(-1.6, sg*.7, 2.8), (-1.0, sg*.7, 2.6), (0, sg*.7, 2.58), (1.0, sg*.7, 2.6), (1.6, sg*.7, 2.8)]
        es_tube(mb, P_, .045, '#A8361F', L3(6, 4, 3), smooth=False)
        es_tube(mb, [(x, sg*.36, 2.6) for x in (-1.45, 1.45)], .07, '#7A2A1C', L3(7, 5, 4))
    ea_ridge(mb, R, -1.6, 1.6, 0, 3.18, .1)
    for x in (-1.45, 1.45):
        es_rope(mb, [(x, -.66, 2.66), (x, -.67, 2.3)], .012)
        es_tassel(mb, R, (x, -.67, 2.3), .26, .06)
    el_moss(mb, R, [(-1.35, -.28, .03), (1.3, -.3, .03), (.6, -.4, .12)], (.07, .13))
    ea_foot(mb, R, [(-1.45, -.32), (1.45, -.3), (-.95, -.34)])
    return mb, [((-1.45, -.28, 0), (1.45, .24, 2.5))]


def mountain_wall_roof(_):
    """Coronamento a due falde posato a terra: capriata di legno, testate rosse, ricciolo sul colmo."""
    mb = MB(); S, R = el_rng('mountain_wall_roof')
    for sg in (-1, 1):
        ea_tiles(mb, R, -1.5, 1.5, sg*1.05, .42, 0, 1.3, .12, .3)
        es_wood(mb, R, (0, sg*.72, .26), (2.95, .16, .18), '#6E4A30', long=0)
        for x in (-1.25, -.42, .42, 1.25): es_red(mb, R, (x, sg*.95, .26), (.17, .3, .17), chips=2)
    for x in (-1.36, 1.36):
        es_wood(mb, R, (x, 0, .12), (.18, 1.9, .2), '#5E4030', long=1)
        es_add(mb, [(x, -.8, .22), (x, .8, .22), (x, 0, 1.05)], [(0, 1, 2) if x > 0 else (0, 2, 1)], ea_PLASTER, .95)
        d = x+math.copysign(.04, x)
        es_beam2(mb, R, (d, 0, .2), (d, 0, 1.1), .12, .1, '#7A5536')
        for sg in (-1, 1):
            es_tube(mb, [(d+math.copysign(.08, x), sg*q, z) for q, z in ((1.08, .39), (.55, .72), (0, 1.25))], .065, '#6E4A30', L3(6, 4, 4), smooth=False)
        es_wood(mb, R, (d, 0, .55), (.1, 1.05, .1), '#7A5536', long=1)
    ea_ridge(mb, R, -1.5, 1.5, 0, 1.36, .12, False)
    n = L3(20, 12, 7)
    es_tube(mb, [(1.46-.0, 0, 1.6)]+[(1.47+math.cos(a)*r, 0, 1.66+math.sin(a)*r) for a, r in ((-1.57+i*7.4/n, .23-.17*i/n) for i in range(n+1))], .06, '#525C74', L3(7, 5, 4), smooth=False)
    es_block(mb, R, (-1.5, 0, 1.53), (.12, .26, .26), '#475168', 0, .03, .03, PLASTER, 1.)
    ea_foot(mb, R, [(-1.3, -1.0), (.3, -.95), (1.45, .9)], .7)
    return mb, [((-1.5, -1.05, 0), (1.5, 1.05, .6)), ((-1.5, -.55, .6), (1.5, .55, 1.4))]


def mountain_wall_balustrade(_):
    """Balaustra di pietra traforata a ottagoni, pilastrini col pomo."""
    mb = MB(); S, R = el_rng('mountain_wall_balustrade')
    ea_plinth(mb, S, .2, .34, -1.22, 1.22)
    for x in (-1.36, 1.36):
        ea_stone(mb, S, (x, 0, .1), (.34, .42, .2))
        ea_stone(mb, S, (x, 0, .72), (.24, .26, 1.1), jit=.025)
        ea_stone(mb, S, (x, 0, 1.3), (.32, .34, .1), jit=.03)
        with put(mb, x, 0, 1.34):
            es_rev(mb, [(.08, 0, .8), (.07, .05, .9), (.13, .1, 1.), (.135, .17, 1.15), (.08, .24, 1.2), (.01, .28, 1.3)], L3(10, 8, 5), '#80868F')
    for x, w in ((-.62, 1.2), (.62, 1.2)):
        ea_stone(mb, S, (x, 0, .26), (w, .22, .12), jit=.02)
        ea_stone(mb, S, (x, 0, .88), (w, .22, .12), jit=.02)
    ea_stone(mb, S, (0, 0, .57), (.14, .2, .52), jit=.02)
    for x in (-1.21, 1.21): ea_stone(mb, S, (x, 0, .57), (.08, .18, .52), jit=.02, cheap=True)
    for i in range(4): ea_stone(mb, S, (-1.22+(i+.5)*.61, 0, 1.01), (.6, .3, .14), jit=.04)
    def bar(a, b, t=.05): es_bar(mb, (a[0], 0, a[1]), (b[0], 0, b[1]), t, .11, '#7A818C', 1.)
    for x0 in (-1.17, .07):
        for i in range(2):
            cx, cz = x0+.275+i*.55, .57
            o = [(cx+math.cos(a)*.21, cz+math.sin(a)*.21) for a in [math.pi/8+k*math.pi/4 for k in range(8)]]
            for k in range(8): bar(o[k], o[(k+1) % 8])
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)): bar((cx+dx*.19, cz+dz*.19), (cx+dx*.285, cz+dz*.27), .055)
    el_moss(mb, R, [(R.uniform(-1.4, 1.4), -.12, R.choice((.2, 1.08, .32))) for _ in range(10)], (.05, .1))
    el_grass(mb, R, [(-.9, -.05, 1.08), (.75, 0, 1.08)], .7)
    ea_foot(mb, R, [(-1.45, -.24), (-.3, -.2), (1.4, -.24)], .7)
    return mb, [((-1.53, -.21, 0), (1.53, .21, 1.1))]


def mountain_wall_hump(_):
    """Parapetto ad arco di lastroni, con due lanternine rosse sui pilastrini."""
    mb = MB(); S, R = el_rng('mountain_wall_hump')
    for x in (-1.36, 1.36):
        ea_stone(mb, S, (x, 0, .11), (.34, .46, .22))
        ea_stone(mb, S, (x, 0, .58), (.26, .34, .76), jit=.03)
        ea_stone(mb, S, (x, 0, 1.0), (.31, .39, .1), jit=.03)
        es_red(mb, R, (x, 0, 1.17), (.15, .15, .24), chips=2, long=2)
        for dz, w in ((1.06, .2), (1.31, .24), (1.37, .12)): es_block(mb, R, (x, 0, dz), (w, w, .05), '#3A3038', 0, .03, .01, PLASTER, 1.)
    ea_plinth(mb, S, .18, .36, -1.22, 1.22)
    bump = lambda x: max(0., 1-(x/1.23)**2)
    top = [lambda x: .18+.20+.16*bump(x), lambda x: .18+.34+.55*bump(x), lambda x: .18+.50+.70*bump(x)]
    lo = lambda x: .18
    for j, (hi, t, n) in enumerate(zip(top, (.28, .25, .34), (4, 5, 6))):
        with put(mb, 0, -t/2, 0):
            xs = [-1.23]+[-1.23+2.46*(i+S.uniform(-.2, .2)+(.3 if j % 2 else 0))/n for i in range(1, n)]+[1.23]
            for a, b in zip(xs, xs[1:]):
                k = L3(3, 2, 1); g = .008; col = S.choice(ea_SLATE)
                for i in range(k):
                    u, v = lerp(a+g, b-g, i/k), lerp(a+g, b-g, (i+1)/k)
                    es_poly(mb, [(u, lo(u)+.008), (v, lo(v)+.008), (v, hi(v)-.008), (u, hi(u)-.008)], t, col, 1.12 if j == 2 else .95)
        lo = hi
    el_moss(mb, R, [(x, -.17, top[2](x)-R.uniform(0, .06)) for x in [R.uniform(-1.1, 1.1) for _ in range(8)]]+[(R.uniform(-1.2, 1.2), -.16, .2) for _ in range(6)], (.05, .11))
    ea_foot(mb, R, [(-1.45, -.28), (.2, -.23), (1.45, -.27)], .7)
    return mb, [((-1.53, -.23, 0), (1.53, .23, 1.15)), ((-.6, -.18, 1.15), (.6, .18, 1.36))]


def mountain_wall_bamboo(_):
    """Staccionata di bambu': quattro pali, quattro traverse, legature di corda e sassi al piede."""
    mb = MB(); S, R = el_rng('mountain_wall_bamboo')
    def cane(a, b, r, joints):
        a, b = Vector(a), Vector(b); col = R.choice((ea_BAMBOO, '#BC9234', '#D4AE4C'))
        es_tube(mb, [a, b], r, col, L3(8, 6, 4))
        if C.lod < 2:
            d = (b-a).normalized()
            for i in range(joints-1):
                p = a.lerp(b, (i+.6)/joints); es_tube(mb, [p-d*.018, p, p+d*.018], [r*1.02, r*1.18, r*1.02], '#8C6A26', L3(8, 5, 4), caps=False)
        for p, q in ((a, b-a), (b, a-b)): es_dome(mb, p, r*.72, '#E8D08A', -q.normalized(), L3(8, 6, 4), .12)
    for x in (-1.35, -.45, .45, 1.35):
        cane((x, .03, 0), (x+R.uniform(-.015, .015), .03, 1.2), .062, 3)
        for z in (.28, .51, .74, .97): es_lash(mb, (x, -.02, z), 'z' if C.lod > 1 else 'x', .085, .07, 1, .016)
        el_rock(mb, S, (x+.06, .04, .02), (.15, .14, .11), S.uniform(0, 180), S.choice(ea_SLATE), moss=.55, cuts=8) if C.lod < 2 else None
    for z in (.28, .51, .74, .97): cane((-1.5, -.055, z), (1.5, -.055, z), .042, 4)
    ea_foot(mb, R, [(-1.38, -.14), (-.4, -.12), (.52, -.12), (1.4, -.14)])
    return mb, [((-1.5, -.12, 0), (1.5, .12, 1.2))]


def mountain_wall_moongate(_):
    """Muro intonacato con porta della luna (cerchio di pietra, raggio 1,1 m) e copertina di tegole."""
    mb = MB(); S, R = el_rng('mountain_wall_moongate'); r, cz, H, t = 1.08, 1.03, 2.55, .32
    a0 = math.asin(-cz/r)                                                                           # il cerchio tocca terra: soglia larga 0,65 m
    n = L3(36, 22, 12)
    ang = [a0+(math.pi-2*a0)*i/n for i in range(n+1)]

    def edge(a):
        """Punto sul rettangolo nella direzione a dal centro del cerchio."""
        c, s = math.cos(a), math.sin(a)
        k = min(1.5/abs(c) if abs(c) > 1e-6 else 1e9, (H-cz)/s if s > 1e-6 else cz/-s if s < -1e-6 else 1e9)
        return (c*k, cz+s*k)
    inner = [(math.cos(a)*r, cz+math.sin(a)*r) for a in ang]
    outer = [edge(a) for a in ang]
    for i in range(n):                                                                              # spigoli del rettangolo fra due raggi
        p, q = outer[i], outer[i+1]
        corner = None
        if abs(abs(p[0])-1.5) < 1e-4 and abs(q[1]-H) < 1e-4: corner = (p[0], H)
        if abs(p[1]-H) < 1e-4 and abs(abs(q[0])-1.5) < 1e-4: corner = (q[0], H)
        poly = [inner[i], p]+([corner] if corner else [])+[q, inner[i+1]]
        m = len(poly); vs = [(x, y, z) for y in (-t/2, t/2) for x, z in poly]
        F = [tuple(range(m)), tuple(range(m, 2*m))[::-1]]
        es_add(mb, vs, F, ea_PLASTER, ks=[.92+.1*min(1, v[2]/2) for v in vs])
    for x in (-1.5, 1.5):
        es_add(mb, [(x, -t/2, 0), (x, t/2, 0), (x, t/2, H), (x, -t/2, H)], [(0, 1, 2, 3) if x > 0 else (0, 3, 2, 1)], ea_PLASTER, .85)
    es_add(mb, [(-1.5, -t/2, H), (1.5, -t/2, H), (1.5, t/2, H), (-1.5, t/2, H)], [(0, 1, 2, 3)], ea_PLASTER, .9)
    nb = L3(18, 12, 9); da = (math.pi-2*a0)/nb
    for i in range(nb):
        a = a0+(i+.5)*da
        es_block(mb, R, (math.cos(a)*(r+.07), 0, cz+math.sin(a)*(r+.07)), ((r+.1)*da-.012, t+.1, .17), R.choice(('#8E929A', '#80858E', '#9A9DA4')), 0, .03, 0 if C.lod else .02, PLASTER, 1., 0, 90-math.degrees(a))
    wx = math.cos(a0)*r
    for sg in (-1, 1):
        ea_courses(mb, S, *sorted((sg*(wx+.2), sg*1.5)), 0, 0, .34, t+.1, .34, (.4, .6))
        ea_stone(mb, S, (sg*(wx+.1), 0, .09), (.22, t+.2, .18))
    for y in (-.12, .12): ea_stone(mb, S, (0, y, .02), (2*wx-.02, .24, .06), col=S.choice(EL_FLAG))
    for sg in (-1, 1): ea_tiles(mb, R, -1.56, 1.56, sg*.38, H+.03, 0, H+.3, .08, .24)
    es_bar(mb, (-1.5, 0, H-.01), (1.5, 0, H-.01), .1, t+.08, '#3A4256')
    ea_ridge(mb, R, -1.56, 1.56, 0, H+.32, .075)
    el_moss(mb, R, [(R.choice((-1, 1))*R.uniform(.7, 1.45), -.2, R.uniform(.02, .34)) for _ in range(9)], (.05, .1))
    ea_foot(mb, R, [(-1.4, -.25), (-.62, -.24), (.66, -.24), (1.4, -.25)])
    # collisione: fette ai lati del cerchio, poi l'architrave
    zs = [0, .25, .55, 1.03, 1.5, 1.85, cz+r-.12]
    col = []
    for z0, z1 in zip(zs, zs[1:]):
        half = max(math.sqrt(max(0, r*r-(z-cz)**2)) for z in (z0, z1, min(max(cz, z0), z1)))
        if z1 == zs[-1]: half = math.sqrt(r*r-(z0-cz)**2)
        col += [((-1.5, -t/2, z0), (-half, t/2, z1)), ((half, -t/2, z0), (1.5, t/2, z1))]
    return mb, col+[((-1.5, -t/2, zs[-1]), (1.5, t/2, H+.3))]


def mountain_wall_stairs(_):
    """Scala di ardesia con fiancate inclinate: sale di 1,2 m verso +Y."""
    mb = MB(); S, R = el_rng('mountain_wall_stairs'); N, H, run = 7, 1.4, .3
    rise = H/N; y0 = -N*run/2; yt = -y0
    for i in range(N):
        y = y0+i*run; z = (i+1)*rise
        cut = S.uniform(-.5, .5)
        for a, b in ((-1.14, cut), (cut, 1.14)):
            ea_stone(mb, S, ((a+b)/2, y+run/2+.01, z-.06), (b-a-.012, run+.05, .12), S.uniform(-.5, .5), col=S.choice(('#777D88', '#6C727E', '#838893')))
        el_core(mb, (0, y+run/2+.02, (z-.1)/2), (2.24, run-.02, z-.09))
    for sg in (-1, 1):
        x = sg*1.33
        for j in range(int(H/.28)):
            z = j*.28; ya = y0+(z+.28)/H*(yt-y0)-.22
            u = max(y0, ya)
            while u < yt-.01:
                w = min(S.uniform(.4, .65), yt-u)
                if yt-u-w < .25: w = yt-u
                ea_stone(mb, S, (x, u+w/2, z+.14), (.32, w-.012, .265), cheap=True)
                u += w
        k = L3(5, 4, 3); a, b = Vector((x, y0-.1, .2)), Vector((x, yt-.04, H+.2))
        for i in range(k):
            p, q = a.lerp(b, i/k), a.lerp(b, (i+1)/k); v = q-p
            es_block(mb, R, (p+q)/2, (.38, v.length-.012, .2), R.choice(ea_SLATE), 0, .04, 0 if C.lod else .025, None, 1.05, math.degrees(math.atan2(v.z, v.y)))
        ea_stone(mb, S, (x, y0-.06, .08), (.36, .22, .17))
    el_core(mb, (0, yt-.02, H/2-.06), (2.3, .06, H-.12))
    ea_courses(mb, S, -1.18, 1.18, yt+.06, 0, H, .14, .35, (.6, .9), True)
    el_moss(mb, R, [(R.choice((-1, 1))*R.uniform(.9, 1.1), y0+i*run+.08, (i+1)*rise+.005) for i in range(N) for _ in range(2)]+[(-1.33, yt-.15, H+.2), (-1.33, y0+1.2, .95)], (.05, .12))
    el_bush(mb, R, (-1.33, yt-.2, H+.12), .34, 90); el_bush(mb, R, (-1.5, y0+.2, 0), .4, 120)
    ea_foot(mb, R, [(-1.55, y0-.05), (1.45, y0-.2), (-1.55, .3), (1.53, .6)])
    return mb, [((-1.15, y0, -.2), (1.15, yt, 0), .02, H), ((-1.52, y0-.15, -.2), (-1.15, yt+.1, 0), .3, H+.3), ((1.15, y0-.15, -.2), (1.52, yt+.1, 0), .3, H+.3)]


def mountain_wall_rope(_):
    """Ciglio di roccia con due pali fasciati di corda, funi con anelli di ferro e passerella allentata."""
    mb = MB(); S, R = el_rng('mountain_wall_rope')
    rock = ('#8A8882', '#7C7C7A', '#98948C')
    for x, y, z, a, b, c in ((-1.0, 0, .12, .52, .48, .42), (1.0, .06, .22, .52, .5, .56), (.0, .08, .06, .8, .48, .3)):
        el_rock(mb, S, (x, y, z), (a, b, c), S.uniform(0, 180), S.choice(rock), moss=.6, cuts=11)
    for x, y, z, a in ((-1.28, -.26, .08, .3), (1.25, -.28, .1, .34), (.0, -.3, .05, .36), (-.55, -.34, .04, .24)):
        es_block(mb, R, (x, y, z), (a, a*.85, a*.7), R.choice(rock), R.uniform(0, 180), .28)
    for x, z0, z1 in ((-.98, .4, 1.42), (.98, .65, 1.82)):
        with put(mb, x, 0, 0):
            es_rev(mb, [(.115, z0-.1, .7), (.105, z1-.04, 1.), (.09, z1, 1.2), (0, z1+.01, 1.3)], L3(10, 8, 6), ea_ROPE_WOOD)
        for z in (z1-.2, z0+.14): es_lash(mb, (x, 0, z), 'z', .118, .118, 3, .0165)
    def swag(a, b, sag, r=.028):
        n = L3(8, 6, 4); es_rope(mb, [Vector(a).lerp(Vector(b), i/n)-Vector((0, 0, sag*math.sin(math.pi*i/n))) for i in range(n+1)], r)
    swag((-.98, -.1, 1.24), (.98, -.1, 1.64), .3)
    swag((-.98, -.1, 1.22), (-1.4, -.3, .3), .05, .016); swag((.98, -.1, 1.62), (1.45, -.24, .42), .08, .016)
    for x, z in ((-.3, .98), (.38, 1.14)):
        es_ring(mb, (x, -.1, z), .1, .022, '#4A464E', 'y', L3(12, 8, 6))
        es_knot(mb, (x, -.1, z+.11), .04)
    m = L3(9, 7, 4)
    for i in range(m):
        t = (i+.5)/m; x = lerp(-.72, .72, t); z = lerp(.56, .8, t)-.22*math.sin(math.pi*t)
        es_wood(mb, R, (x, 0, z), (1.44/m-.02, .6, .05), R.choice(('#9A744A', '#8A6440', '#A8845A')), long=1, rz=R.uniform(-4, 4))
    for y in (-.27, .27): swag((-.82, y, .62), (.82, y, .86), .25, .016)
    el_moss(mb, R, [(-1.2, -.25, .42), (1.15, -.2, .68), (-.6, -.3, .25), (.6, -.3, .28)], (.08, .15))
    el_grass(mb, R, [(-1.25, .1, .46), (1.3, .15, .68)], 1.)
    ea_foot(mb, R, [(-1.45, -.4), (-.4, -.45), (.7, -.4), (1.45, -.35)])
    return mb, [((-1.5, -.45, 0), (-.7, .48, .5)), ((.7, -.45, 0), (1.5, .5, .72)), ((-.7, -.35, 0), (.7, .45, .38)), ((-1.1, -.12, .5), (-.86, .12, 1.42)), ((.86, -.12, .72), (1.1, .12, 1.82))]


def mountain_wall_shrine(_):
    """Edicola: lanterna di pietra accesa su gradoni, piccolo torii rosso e ciotola."""
    mb = MB(); S, R = el_rng('mountain_wall_shrine')
    stone = ('#7E8288', '#70757C', '#8C9094')
    for z, w, h in ((.09, 1.6, .18), (.27, 1.15, .18), (.45, .78, .18)):
        for i in (-1, 1):
            for j in (-1, 1): ea_stone(mb, S, (i*w/4+.05, j*w/4+.08, z), (w/2-.012, w/2-.012, h), col=S.choice(stone))
    def rev(prof, col='#80858C', n=4):
        with put(mb, .05, .08, 0): es_rev(mb, prof, n, col, 0.)
    rev([(.40, .54, .8), (.36, .66, 1.), (.22, .74, .9), (.17, 1.02, 1.), (.21, 1.12, 1.1), (.38, 1.18, .8), (.38, 1.28, 1.1), (.2, 1.3, .9)])
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): es_block(mb, R, (.05+sx*.17, .08+sy*.17, 1.46), (.08, .08, .34), '#767B82', 0, .03, .01, PLASTER, 1.)
    for k, (dx, dy) in enumerate(((0, -.15), (.15, 0), (0, .15), (-.15, 0))):
        s = .8667
        u = Vector((-dy*s, dx*s, 0)); c = Vector((.05+dx, .08+dy, 0))
        vs = [c-u*1.0+Vector((0, 0, 1.31)), c+u*1.0+Vector((0, 0, 1.31)), c+u*1.0+Vector((0, 0, 1.62)), c-u*1.0+Vector((0, 0, 1.62))]
        es_glow(mb, vs, [(0, 1, 2, 3)], [.3]*4, [(1., .72, .3)]*4)
        for p, q in ((c+Vector((0, 0, 1.31)), c+Vector((0, 0, 1.62))), (c-u+Vector((0, 0, 1.465)), c+u+Vector((0, 0, 1.465)))):
            es_bar(mb, p+Vector((dx*.08, dy*.08, 0)), q+Vector((dx*.08, dy*.08, 0)), .025, .025, '#4A3428')
    rev([(.27, 1.62, .9), (.62, 1.7, .75), (.6, 1.76, 1.1), (.32, 1.86, 1.), (.16, 2.02, 1.2), (.1, 2.04, .9)], '#70757E')
    rev([(.08, 2.02, .8), (.13, 2.11, 1.), (.11, 2.19, 1.15), (.01, 2.27, 1.3)], '#868B92', L3(8, 6, 4))
    # torii
    for x in (-.82, -.34):
        es_red(mb, R, (x, -.72, .29), (.07, .07, .58), chips=2, long=2)
        ea_stone(mb, S, (x, -.72, .04), (.15, .16, .08), cheap=True)
    es_red(mb, R, (-.58, -.72, .45), (.6, .045, .055), chips=1, long=0)
    es_tube(mb, [(-.94+i*.12, -.72, .6+.05*abs(i/3-1)**2) for i in range(7)], .042, '#B4371F', L3(6, 4, 4), smooth=False)
    with put(mb, .7, -.5, 0):
        es_rev(mb, [(.1, 0, .7), (.18, .08, 1.), (.17, .2, 1.15), (.13, .21, .9), (.11, .15, .6), (0, .15, .7)], L3(12, 8, 6), '#8A8E96')
    ea_stone(mb, S, (.66, -.12, .08), (.4, .38, .16), 12, col=stone[0])
    el_moss(mb, R, [(R.uniform(-.7, .8), R.choice((-.7, -.45, -.25)), R.choice((.18, .36))) for _ in range(12)]+[(-.3, -.2, 1.74), (.35, .2, 1.8)], (.06, .12))
    el_bush(mb, R, (-.55, .05, .18), .36, 90)
    el_grass(mb, R, [(-.35, -.3, .36), (.5, .35, .36)], 1.)
    ea_foot(mb, R, [(-.85, -.3), (-.55, -.85), (.45, -.78), (.95, .2), (-.8, .7)])
    return mb, [((-.75, -.72, 0), (.85, .88, .36)), ((-.34, -.31, .36), (.44, .47, .56)), ((-.3, -.27, .56), (.4, .43, 2.1)), ((-.9, -.78, 0), (-.26, -.66, .65))]


EIGHT_WALLS = {f.__name__: f for f in (mountain_wall_spring, mountain_wall_plaster, mountain_wall_lattice, mountain_wall_gate, mountain_wall_roof, mountain_wall_balustrade,
                                       mountain_wall_hump, mountain_wall_bamboo, mountain_wall_moongate, mountain_wall_stairs, mountain_wall_rope, mountain_wall_shrine)}
