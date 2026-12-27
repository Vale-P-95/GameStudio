# ---------- Scrivenhold, borgo della cartiera fuori dalle mura ovest (tavole estensione 5 e 6): mulino ad acqua e ruota, capannone dei fogli,
# due casette rurali, torre dei piccioni viaggiatori, stazione di posta, postierla nelle mura, staccionata. Calcare chiaro, ardesia, legno scuro.
# Le vasche sono quelle dei cartai (hold_cartai_vat_*). Usa le primitive di archive.py, lampstairs4.py, cartai3b.py, city.py: va eseguito dopo.
# Ogni pezzo ha un seme proprio: non cambia se si sposta nell'elenco del kit.
ML_WOOD, ML_DARK, ML_PL, ML_PL2, ML_GREY, ML_IRON = '#6E4A32', '#523826', '#DCCFB2', '#D2C2A0', '#6F7890', '#43454E'
ML_WX, ML_HUB, ML_WR = 4.22, 1.85, 1.75                                                     # ruota del mulino: centro x, quota del mozzo, raggio

def ml_door(mb, R, cx, hw, zs, depth=.34, z0=-.3, col=ML_WOOD):
    """Portone di assi nel fondo di un vano ad arco (piano y = 0), con bandelle, anello e soglia di pietra."""
    lst_reveal(mb, cx, hw, z0, zs, depth)
    with put(mb, cx-hw, depth-.04, 0):
        plank_wall(mb, R, 2*hw, 0, 0, col, top=lambda x: zs+math.sqrt(max(0, hw*hw-(x-hw)**2)), step=.19)
    with tint(mb, KIRON):
        for z in (.45, zs-.15):
            plank(mb, R, (cx-hw*.22, depth-.11, z), (hw*1.5, .03, .07))
        lst_bar(mb, (cx+hw*.55, depth-.13, 1.0), (cx+hw*.55, depth-.13, 1.18), .018)
    lbox(mb, cx-hw-.25, cx+hw+.25, -.42, .05, -.3, .08, .95)

def ml_quoins(mb, X, Y, z0, z1, h=.36):
    """Cantonali di conci alternati sui quattro spigoli."""
    n = max(1, round((z1-z0)/h))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(n):
                a, b = lerp(z0, z1, i/n), lerp(z0, z1, (i+1)/n); lx, ly = (.46, .26) if i % 2 else (.26, .46)
                xs, ys = sorted((sx*(X+.05), sx*(X-lx))), sorted((sy*(Y+.05), sy*(Y-ly)))
                lbox(mb, xs[0], xs[1], ys[0], ys[1], a+.012, b-.012, 1.02+.09*(i % 2))

def ml_plinth(mb, R, x0, x1, y0, y1, gaps=(), h=.34):
    """Zoccolo di conci sporgenti tutt'attorno; gaps = tratti del fronte lasciati liberi."""
    for q, (x, y, rz, w) in enumerate(face_sides(x0, x1, y0, y1)):
        with put(mb, x, y, 0, rz):
            a = -.1
            while a < w+.1-.05:
                b = min(w+.1, a+R.uniform(.55, 1.0)); b = w+.1 if w+.1-b < .25 else b
                if not (q == 0 and any(a < g1-x0 and b > g0-x0 for g0, g1 in gaps)):
                    lbox(mb, a+.006, b-.006, -.12-R.uniform(0, .02), .03, -.3, h+R.uniform(-.025, .015), R.uniform(.82, .98))
                a = b

def ml_field(mb, R, x0, x1, z0, z1, k=14, hole=()):
    """Qualche concio in rilievo sul muro di calcare (piano y = 0), lontano dai vani."""
    for _ in range(L3(k, k//2, 0)):
        x, z, w = R.uniform(x0, x1-.45), R.uniform(z0, z1-.2), R.uniform(.28, .45)
        if any(x+w > a and x < b and z+.18 > c and z < d for a, b, c, d in hole): continue
        lbox(mb, x, x+w, -.028, .01, z, z+R.uniform(.15, .2), R.uniform(.86, 1.1))

def ml_pigeon(mb, R, x, y, z, rz=0, col=None):
    col = col or R.choice(('#8F98A8', '#C9C5BC', '#77808F', '#A89A8A'))
    with put(mb, x, y, z, rz):
        with tint(mb, col):
            lathe(mb, [(0, 0, .8), (.055, .025, .9), (.075, .075, 1.), (.05, .125, 1.05), (0, .14, 1)], PLASTER, n=L3(8, 6, 4))
            lathe(mb, [(0, 0, .9), (.042, .03, 1.1), (.028, .07, 1.), (0, .08, 1)], PLASTER, c=(0, -.06, .11), n=L3(7, 5, 4))
            mb.add([(-.05, .04, .09), (.05, .04, .09), (0, .21, .06)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [.75]*3, smooth=False)
            for s in (-1, 1): mb.add([(s*.07, -.04, .09), (s*.08, .06, .08), (s*.03, .17, .07)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [.62]*3, smooth=False)
        with tint(mb, '#D98A3A'): mb.add([(-.014, -.095, .15), (.014, -.095, .15), (0, -.14, .14)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [1.]*3, smooth=False)

def ml_logs(mb, R, x0, x1, y, h=.8, d=.55):
    """Catasta di ciocchi lungo X, teste verso -Y."""
    r = .085*L3(1, 1.3, 2.); z = r; k = 0
    while z < h:
        x = x0+r+(r if k % 2 else 0)
        while x < x1-r:
            with tint(mb, R.choice(('#8A6444', '#6E4A32', '#9C7A52'))): log(mb, R, (x, y-d/2+R.uniform(-.03, .03), z), (x, y+d/2, z), r*R.uniform(.85, 1.08), wob=.2, seg=1, ends=(1, 0))
            x += 2*r
        z += r*1.75; k += 1

def ml_trellis_sheet(mb, R, x, y, z, w, h, rz=0):
    with put(mb, x, y, z, rz):
        c3b_sheet(mb, R, w, h, R.choice((C3B_PAPER, '#E2D6B8', '#F0E6CC')))
        for dx in (-w*.38, w*.38):
            with tint(mb, ML_WOOD): plank(mb, R, (dx, 0, 0), (.035, .06, .09), long=2)

# ---------- mulino
def ml_house(R):
    """Mulino della cartiera: piano terra di calcare, piano alto a graticcio a sbalzo, tetto d'ardesia col timpano e la carrucola in facciata,
    annesso a una falda a sinistra, a destra il canale di calcare con la spalla della ruota (rotore a parte: hold_mill_wheel)."""
    mb = MB(); X, Y, G, E, ZR, jet = 3.2, 2.6, 3.1, 5.6, 8.4, .35
    with put(mb, 0, -Y, 0):
        lwall(mb, -X, X, -.3, G, [(-1.35, .68, [(-.3, 1.8)]), (1.3, .6, [(.95, 1.7)])])
        ml_door(mb, R, -1.35, .68, 1.8); lopening(mb, R, 1.3, .6, .95, 1.7, True, .34, .22, room=True)
        lst_boxflowers(mb, R, 1.3, -.26, .66, 1.3)
        ml_field(mb, R, -X+.3, X-.3, .5, 2.7, 16, ((-2.4, -.3, -1, 2.9), (.35, 2.25, .4, 2.65)))
        lcourse(mb, -X, X, G-.05, ((.14, .12),))
        with put(mb, -.25, 0, 2.3): lst_wall_lantern(mb, R)
        for x, s in ((2.35, 1.1), (2.82, .9), (2.55, .75)): sack(mb, R, x, -.35-(.25 if s < .8 else 0), s, '#C9B48A')
    with put(mb, -X, -Y-jet, 0): timber_wall(mb, R, 2*X, E-G, G, ML_PL, 4, (0, -3), wood=ML_WOOD)
    with put(mb, 0, -Y-jet, 0):
        for x in (-1.6, 1.6):
            with put(mb, x, -.04, G+.75): town_small(mb, R, .72, 1.0, frame=HWD, trim=HWD, lit=True, shut='#3F5484')
        with tint(mb, ML_PL): lst_gable_tri(mb, X, E, ZR-.1)
        with tint(mb, ML_WOOD):
            for a, b in (((-X, E), (X, E)), ((-1.0, E), (-1.0, ZR-.95)), ((1.0, E), (1.0, ZR-.95)), ((-2.2, E), (-1.0, ZR-1.0)), ((2.2, E), (1.0, ZR-1.0))): beam(mb, R, a, b, .15, .14)
        # porta di carico sotto il colmo, trave con carrucola e balla appesa
        with tint(mb, '#2E241E'): quad(mb, [(-.55, -.02, E+.12), (.55, -.02, E+.12), (.55, -.02, E+1.45), (-.55, -.02, E+1.45)], PLASTER, .5)
        with tint(mb, ML_WOOD):
            for s in (-1, 1):
                for i in range(2): plank(mb, R, (s*(.66+.2*i), -.09, E+.77), (.19, .06, 1.3), long=2)
                plank(mb, R, (s*.57, -.07, E+.78), (.1, .12, 1.45), long=2)
            plank(mb, R, (0, -.10, E+.10), (1.3, .34, .10)); plank(mb, R, (0, -.07, E+1.52), (1.34, .14, .12))
            plank(mb, R, (0, -.55, ZR-.7), (.16, 1.15, .18), long=1); log(mb, R, (0, -.02, ZR-1.45), (0, -.8, ZR-.82), .055)
        with put(mb, 0, -1.0, ZR-.92, 90), tint(mb, KIRON): wheel(mb, R, .15, .06)
        cord(mb, [Vector((0, -1.12, ZR-.95)), Vector((0, -1.12, 4.45))], .016, ROPE)
        with put(mb, 0, -1.12, 3.85):
            with tint(mb, '#C9B48A'): boulder(mb, R, (0, 0, 0), (.62, .46, .55), .07)
            for x in (-.15, .15): cord(mb, [Vector((x, -.25, .06)), Vector((x, -.22, .46)), Vector((0, 0, .62)), Vector((x, .22, .46)), Vector((x, .25, .06))], .012, ROPE)
    with put(mb, 0, Y, 0, 180):
        lwall(mb, -X, X, -.3, G, [(-1.3, .5, [(.95, 1.7)]), (1.3, .5, [(.95, 1.7)])], .93)
        for x in (-1.3, 1.3): lopening(mb, R, x, .5, .95, 1.7, x < 0, .3, .2, room=True)
        lcourse(mb, -X, X, G-.05, ((.14, .12),))
        with tint(mb, ML_PL): lst_gable_tri(mb, X, E, ZR-.1)
        with tint(mb, ML_WOOD):
            for a, b in (((-X, E), (X, E)), ((0, E), (0, ZR-.3))): beam(mb, R, a, b, .15, .14)
        with put(mb, -X, 0, 0): timber_wall(mb, R, 2*X, E-G, G, ML_PL, 4, (1, -2), wood=ML_WOOD)
    for x, y, rz, w in (face_sides(-X, X, -Y, Y)[1], face_sides(-X, X, -Y, Y)[3]):
        with put(mb, x, y, 0, rz): lwall(mb, 0, w, -.3, G, (), .9); lcourse(mb, 0, w, G-.05, ((.14, .12),))
    for i, (x, y, rz, w) in ((1, face_sides(-X, X, -Y-jet, Y)[1]), (3, face_sides(-X, X, -Y-jet, Y)[3])):
        with put(mb, x, y, 0, rz):
            timber_wall(mb, R, w, E-G, G, ML_PL, 4, (0, -3), wood=ML_WOOD)
            for u in (.3, .7):
                with put(mb, w*u, -.03, G+.95): town_small(mb, R, .55, .85, frame=HWD, trim=HWD, lit=u < .5)
    with tint(mb, ML_WOOD):
        for i in range(L3(7, 5, 3)):
            x = lerp(-X+.18, X-.18, i/(L3(7, 5, 3)-1)); plank(mb, R, (x, -Y-jet/2+.02, G-.04), (.16, jet+.14, .17), long=1)
            if C.lod < 2: rod(mb, R, (x, -Y-.02, G-.55), (x, -Y-jet+.04, G-.1), .05)
        plank(mb, R, (0, -Y-jet-.02, G+.07), (2*X+.16, .16, .22))
    ml_quoins(mb, X, Y, .3, G-.05); ml_plinth(mb, R, -X, X, -Y, Y, ((-2.15, -.55),))
    with put(mb, 0, -jet/2, 0, 90): slate_gable(mb, R, -Y-jet/2-.45, Y+jet/2+.3, X+.45, E-.14, ZR, AROOF, sag=-.06, board=(1, 1))
    stack(mb, R, -1.9, .9, 6.0, 8.7, .32, 2)
    # annesso a una falda (legnaia chiusa) sul fianco sinistro
    ax, ay0, ay1 = -X-1.7, -1.1, 2.4
    with put(mb, ax, ay0, 0): lwall(mb, 0, 1.7, -.3, 1.95, [(.85, .46, [(-.3, 1.3)])], .95); ml_door(mb, R, .85, .46, 1.3, .24)
    with put(mb, ax, ay1, 0, -90): lwall(mb, 0, ay1-ay0, -.3, 1.95, [(1.75, .34, [(.85, 1.25)])], .92); lopening(mb, R, 1.75, .34, .85, 1.25, True, .24, .16, room=True)
    with put(mb, -X, ay1, 0, 180): lwall(mb, 0, 1.7, -.3, 1.95, (), .85)
    for y in (ay0, ay1):
        lface(mb, [(ax, y, 1.95), (-X, y, 1.95), (-X, y, 2.75)] if y == ay0 else [(-X, y, 1.95), (ax, y, 1.95), (-X, y, 2.75)], .95)
    with put(mb, 0, 0, 0): roof_face(mb, R, lambda u, v: Vector((lerp(ax-.35, -X+.02, v), lerp(ay0-.25, ay1+.25, u), lerp(1.9, 2.9, v))), 'slate', ML_GREY, su=.42, sv=.34, T=.1)
    ml_logs(mb, R, ax-.05, ax+1.3, ay1+.34, .9, .5)
    # canale di calcare, spalla esterna con il cuscinetto, paratoia
    for x0, x1 in ((X, X+.22), (5.04, 5.32)):
        n = 5
        for i in range(n):
            a, b = lerp(-Y-.3, Y+.3, i/n), lerp(-Y-.3, Y+.3, (i+1)/n)
            lbox(mb, x0, x1, a+.006, b-.006, -.3, .34, R.uniform(.82, .95)); lbox(mb, x0-.03, x1+.03, a+.004, b-.004, .34, .48, R.uniform(1.04, 1.16))
    lbox(mb, X+.22, 5.04, -Y-.3, Y+.3, -.3, .05, .5)
    c3b_water(mb, X+.22, 5.04, -Y-.3, Y+.3, .30, 3., 8, 20)
    with tint(mb, '#A8C4D8'):
        for _ in range(L3(26, 10, 0)):
            x, y = R.uniform(ML_WX-.5, ML_WX+.5), R.uniform(-1.0, 1.0); boulder(mb, R, (x, y, .24), (R.uniform(.1, .22), R.uniform(.1, .2), .08), .2)
    for z0, z1, hw in ((-.3, .48, .62), (.48, 1.05, .46), (1.05, 1.66, .36)):
        lbox(mb, 5.06, 5.52, -hw, hw, z0, z1-.07, .96); lbox(mb, 5.03, 5.57, -hw-.05, hw+.05, z1-.07, z1, 1.14)
    with tint(mb, ML_DARK): plank(mb, R, (5.28, 0, 1.75), (.4, .5, .2))
    with tint(mb, KIRON):
        with put(mb, 5.10, 0, ML_HUB, 0, 0, 90): lathe(mb, [(.24, -.03, .8), (.26, .03, 1.1), (.12, .07, .9), (0, .08, 1)], IRON, n=L3(14, 9, 6))
        with put(mb, X+.03, 0, ML_HUB, 0, 0, 90): lathe(mb, [(.34, -.03, .8), (.36, .04, 1.1), (.18, .08, .9), (0, .09, 1)], IRON, n=L3(14, 9, 6))
    for x in (X+.3, 4.98):
        with tint(mb, ML_DARK): plank(mb, R, (x, Y-.05, .85), (.13, .13, 1.6), long=2)
    with tint(mb, ML_DARK): plank(mb, R, ((X+.22+5.04)/2, Y-.05, 1.62), (1.9, .14, .16))
    for i in range(3): c3b_plank(mb, R, 1.72, (.06, .2), ((X+.22+5.04)/2, Y-.05, .28+i*.21), ML_WOOD)
    with tint(mb, KIRON):
        rod(mb, R, (ML_WX, Y-.05, .7), (ML_WX, Y-.05, 2.05), .022); cord(mb, [Vector((ML_WX+.16*math.cos(a), Y-.05, 2.05+.16*math.sin(a))) for a in (2*math.pi*i/12 for i in range(13))], .018, KIRON)
    leaves(mb, R, Vector((-X-.02, -Y+.2, 2.8)), Vector((.18, .5, .75)), L3(70, 26, 8), s=L3(.1, .15, .26))
    tufts_at(mb, R, -X-1.6, -X-.2, -1.4, -1.2, 0, L3(10, 5, 2)); tufts_at(mb, R, 5.5, 5.7, -2.4, 2.4, 0, L3(14, 6, 2))
    return mb, [((-X, -Y, -.3), (X, Y, E+1.2)), ((-X, -Y-jet, G-.1), (X, -Y, E)), ((ax, ay0, -.3), (-X, ay1+.6, 2.3)), ((X, -Y-.3, -.3), (X+.25, Y+.3, .48)),
                ((5.0, -Y-.3, -.3), (5.35, Y+.3, .48)), ((X+.22, -1.8, .05), (5.55, 1.8, 3.6))]

def ml_wheel(R):
    """Rotore del mulino, diametro 3,5 m, largo 1: asse lungo X, origine al mozzo (puo' girare attorno a X)."""
    mb = MB(); r, w = ML_WR, .48
    with put(mb, 0, 0, 0, 90):
        for y in (-w, w):
            c3b_ring(mb, R, r*.92, y, .09, .20, ML_WOOD); c3b_ring(mb, R, r*.60, y, .07, .11, ML_DARK)
            for i in range(8):
                a = 2*math.pi*i/8; c3b_beam(mb, R, (.2*math.cos(a), y, .2*math.sin(a)), (r*.9*math.cos(a), y, r*.9*math.sin(a)), .065, ML_DARK)
            with tint(mb, KIRON):
                for i in range(16):
                    a = 2*math.pi*(i+.5)/16; cut_box(mb, r*.92*math.cos(a)-.03, r*.92*math.cos(a)+.03, y-.07, y+.07, r*.92*math.sin(a)+.03, .06, 1., .006)
        k = L3(20, 20, 12)
        for i in range(k):
            a = 2*math.pi*i/k
            with tint(mb, ML_WOOD if i % 2 else '#7C583A'):
                plank(mb, R, (math.cos(a)*r*.965, 0, math.sin(a)*r*.965), (.22, 2*w+.02, .055), Matrix.Rotation(-a, 4, 'Y'), long=1)
                plank(mb, R, (math.cos(a+.1)*r*.84, 0, math.sin(a+.1)*r*.84), (.045, 2*w-.06, .28), Matrix.Rotation(-a+math.pi/2+.85, 4, 'Y'), long=1)
        c3b_beam(mb, R, (0, -1.02, 0), (0, .92, 0), .13, ML_DARK)
    with tint(mb, KIRON):
        for x in (-w-.09, w+.09):
            with put(mb, x, 0, 0, 0, 0, 90): lathe(mb, [(.18, -.07, .7), (.26, 0, 1.1), (.18, .07, .7), (0, .08, .8)], IRON, n=L3(14, 10, 8))
    return mb, []

# ---------- capannone dei fogli
def ml_dryshed(R):
    """Capannone aperto per asciugare i fogli (tavola 5): tettoia d'ardesia su sei pali, stanghe piene di fogli, banco e risme,
    a destra la pergola dei teli lunghi. Pavimento di lastre a filo terra."""
    mb = MB(); x0, x1, Y, E, ZR = -4.4, 1.4, 2.1, 2.85, 4.7
    n, m = L3(14, 10, 6), L3(7, 5, 3)
    for i in range(n):
        for j in range(m):
            a, b = lerp(x0-.35, 4.6, i/n), lerp(x0-.35, 4.6, (i+1)/n); c, d = lerp(-Y-.4, Y+.4, j/m), lerp(-Y-.4, Y+.4, (j+1)/m); s = .14 if j % 2 else -.14
            lbox(mb, a+.012+(s if i > 0 else 0), b-.012+(s if i < n-1 else 0), c+.012, d-.012, -.12, R.uniform(.035, .055), R.uniform(.78, 1.0))
    xs = (x0, (x0+x1)/2, x1)
    for x in xs:
        for y in (-Y, Y):
            lbox(mb, x-.19, x+.19, y-.19, y+.19, .02, .28, 1.1)
            with tint(mb, ML_WOOD):
                plank(mb, R, (x, y, (E+.28)/2), (.19, .19, E-.28), long=2)
                for s in (-1, 1):
                    if x0 <= x+s*.6 <= x1: log(mb, R, (x, y, E-.62), (x+s*.6, y, E-.06), .055)
                log(mb, R, (x, y, E-.62), (x, y-math.copysign(.6, y), E-.06), .055)
        with tint(mb, ML_DARK): plank(mb, R, (x, 0, E+.04), (.16, 2*Y+.5, .18), long=1); plank(mb, R, (x, 0, (E+ZR)/2), (.13, .13, ZR-E-.1), long=2); [log(mb, R, (x, s*Y*.9, E+.1), (x, 0, ZR-.55), .055) for s in (-1, 1)]
    with tint(mb, ML_DARK):
        for y in (-Y, Y): plank(mb, R, ((x0+x1)/2, y, E), (x1-x0+.5, .17, .2))
    slate_gable(mb, R, x0-.55, x1+.45, Y+.55, E+.02, ZR, AROOF, sag=-.07, board=(1, 1))
    for x in (x0, x1):                                                                              # timpani di assi a meta' altezza
        with put(mb, x, 0, E+.12, 90), tint(mb, ML_WOOD):
            k = L3(11, 7, 5)
            for i in range(k):
                u = -Y+(i+.5)*2*Y/k; h = max(.08, (ZR-E-.3)*(1-abs(u)/(Y+.3)))
                plank(mb, R, (u, 0, h-min(h, .55)/2), (2*Y/k-.03, .05, min(h, .55)), long=2)
    # stanghe interne con i fogli
    for y, z in ((.55, 2.3), (1.45, 2.3), (1.45, 1.45)):
        with tint(mb, ML_WOOD): log(mb, R, (x0+.05, y, z), (x1-.05, y, z), .032)
        for i in range(7):
            x = x0+.45+i*.8+R.uniform(-.05, .05)
            if abs(x-xs[1]) < .35: continue
            ml_trellis_sheet(mb, R, x, y-.035, z-.03, R.uniform(.55, .66), R.uniform(.6, .72))
    # banco, risme, balle, secchio, lanterne
    with put(mb, -3.0, -.95, .04):
        c3b_plank(mb, R, 1.7, (.75, .08), (0, 0, .82), ML_WOOD)
        for x in (-.72, .72):
            for y in (-.28, .28): c3b_beam(mb, R, (x, y, 0), (x, y, .8), .05, ML_DARK)
        c3b_plank(mb, R, 1.55, (.5, .05), (0, 0, .28), ML_DARK)
        for x, k in ((-.5, 5), (.05, 2), (.55, 4)):
            for j in range(k): c3b_ream(mb, R, x, R.uniform(-.06, .06), .862+j*.07, .42, .32, .064, R.uniform(-6, 6), j == k-1)
        for j in range(3): c3b_ream(mb, R, -.3, 0, .308+j*.085, .46, .34, .08, R.uniform(-5, 5))
    for x, y, n_ in ((-.4, -1.35, 4), (.2, -1.2, 2)):
        for j in range(n_): c3b_ream(mb, R, x, y, .05+j*.13, .62, .46, .12, R.uniform(-8, 8))
    for x, y, s in ((.75, -1.55, 1.2), (.95, -.95, 1.0)): sack(mb, R, x, y, s, '#D6C6A0')
    c3b_bucket(mb, R, -1.7, -1.3, .04, '#4A6478')
    for x in (xs[1], x1):
        with put(mb, x, -Y, 2.2): lst_wall_lantern(mb, R)
    # pergola dei teli lunghi
    for x in (1.9, 4.3):
        for y in (-Y+.1, Y-.1):
            with tint(mb, ML_WOOD): log(mb, R, (x, y, -.1), (x, y, 2.55), .075, .065, wob=.1)
    with tint(mb, ML_DARK):
        for y in (-Y+.1, Y-.1): log(mb, R, (1.65, y, 2.45), (4.55, y, 2.45), .055)
    for i in range(5):
        x = 2.05+i*.53
        with tint(mb, ML_WOOD): log(mb, R, (x, -Y-.1, 2.56), (x, Y+.1, 2.56), .035)
        col = ('#EFE4C8', '#E2D6B8', '#E9DDC0')[i % 3]; h = R.uniform(1.25, 1.7); sd = R.uniform(0, 6); L = Y-.3-R.uniform(0, .25)
        f = lambda u, v: Vector((x+.07*math.sin(u*9+sd)*v+.03*math.sin(u*4+sd*2), lerp(-L, L, u), 2.56-h*v*(1+.04*math.sin(u*7+sd))))
        with tint(mb, col):
            for fl in (False, True): sheet(mb, lambda u, v: f(u, v)+Vector((.008 if fl else -.008, 0, 0)), L3(16, 8, 4), L3(7, 4, 2), PLASTER, lambda u, v: .80+.2*(1-v)+.07*math.sin(u*9+sd), flip=fl)
    leaves(mb, R, Vector((x0-.25, Y+.15, .25)), Vector((.4, .35, .35)), L3(40, 18, 6), s=L3(.09, .14, .24))
    tufts_at(mb, R, x0-.6, x0-.4, -Y, Y, 0, L3(12, 5, 2)); tufts_at(mb, R, 1.8, 4.4, Y+.45, Y+.55, 0, L3(10, 5, 2))
    B = [((x-.2, y-.2, 0), (x+.2, y+.2, E)) for x in xs for y in (-Y, Y)]+[((x-.1, y-.1, 0), (x+.1, y+.1, 2.55)) for x in (1.9, 4.3) for y in (-Y+.1, Y-.1)]
    return mb, B+[((-3.85, -1.33, 0), (-2.15, -.57, .9)), ((-4.3, 1.35, .7), (1.3, 1.55, 2.3))]

# ---------- casette
def ml_cottage_a(R):
    """Casetta del cartaio, 4,6 x 4 m: un piano di calcare, tetto ripido d'ardesia col timpano in strada, portico sulla porta, camino sul fianco, legna e panca."""
    mb = MB(); X, Y, E, ZR = 2.3, 2.0, 2.75, 5.5
    with put(mb, 0, -Y, 0):
        lwall(mb, -X, X, -.3, E, [(-.95, .6, [(-.3, 1.75)]), (1.0, .5, [(.9, 1.55)])])
        ml_door(mb, R, -.95, .6, 1.75, .3, col='#5E4030'); lopening(mb, R, 1.0, .5, .9, 1.55, True, .3, .2, room=True)
        lst_boxflowers(mb, R, 1.0, -.25, .62, 1.15)
        ml_field(mb, R, -X+.3, X-.3, .5, 2.6, 14, ((-1.85, -.05, -1, 2.7), (.2, 1.8, .4, 2.4)))
        # portico: tettuccio d'ardesia su mensole
        with tint(mb, ML_WOOD):
            for s in (-1, 1): plank(mb, R, (-.95+s*.82, -.38, 2.56), (.11, .76, .11), long=1); log(mb, R, (-.95+s*.82, -.02, 2.0), (-.95+s*.82, -.6, 2.5), .05)
        roof_face(mb, R, lambda u, v: Vector((lerp(-1.95, .05, u), lerp(-.85, 0, v), lerp(2.55, 2.98, v))), 'slate', AROOF, su=.34, sv=.28, T=.07)
        with put(mb, -.02, 0, 1.9): lst_wall_lantern(mb, R)
        with tint(mb, ML_WOOD):
            plank(mb, R, (1.15, -.42, .45), (1.25, .34, .07))
            for x in (.62, 1.68): plank(mb, R, (x, -.42, .22), (.08, .3, .42), long=2)
    with put(mb, 0, Y, 0, 180): lwall(mb, -X, X, -.3, E, [(0, .42, [(.95, 1.55)])], .92); lopening(mb, R, 0, .42, .95, 1.55, False, .28, .18, room=True)
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        if q in (1, 3):
            with put(mb, x, y, 0, rz):
                lwall(mb, 0, w, -.3, E, [(w*(.68 if q == 1 else .4), .42, [(.95, 1.55)])], .9); lopening(mb, R, w*(.68 if q == 1 else .4), .42, .95, 1.55, q == 3, .28, .18, room=True)
    for y, rz in ((-Y, 0), (Y, 180)):
        with put(mb, 0, y, 0, rz):
            with tint(mb, ML_PL2): lst_gable_tri(mb, X, E, ZR-.08)
            with tint(mb, ML_WOOD):
                for a, b in (((-X, E), (X, E)), ((-.55, E), (-.55, ZR-.72)), ((.55, E), (.55, ZR-.72)), ((-1.55, E), (-.55, ZR-.95)), ((1.55, E), (.55, ZR-.95)), ((-.55, E+1.25), (.55, E+1.25))): beam(mb, R, a, b, .14, .13)
            with put(mb, 0, -.04, E+.35): town_small(mb, R, .52, .68, frame=HWD, trim=HWD, lit=rz == 0)
    ml_quoins(mb, X, Y, .3, E-.05, .34); ml_plinth(mb, R, -X, X, -Y, Y, ((-1.65, -.25),))
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, -Y-.42, Y+.32, X+.45, E-.16, ZR, AROOF, sag=-.09, board=(1, 1))
    # camino esterno a scarpa sul fianco destro
    for z0, z1, d, hw in ((-.3, 1.0, .55, .62), (1.0, 2.2, .42, .50), (2.2, 3.4, .36, .38)):
        lbox(mb, X, X+d, -.95-hw, -.95+hw, z0, z1-.08, .97); lbox(mb, X, X+d+.05, -1.0-hw, -.9+hw, z1-.08, z1, 1.12)
    stack(mb, R, X-.02, -.95, 3.3, 5.2, .27, 1)
    ml_logs(mb, R, -X+.3, -.2+.9, Y+.4, .95, .5)
    with put(mb, -X-.4, -1.35, 0): barrel(mb, R, .3, .75, '#4A6478')
    with put(mb, -X-.38, -.6, 0): crate(mb, R, .5, .4)
    leaves(mb, R, Vector((-X-.02, .5, 1.5)), Vector((.16, .55, 1.0)), L3(80, 28, 8), s=L3(.1, .15, .26))
    tufts_at(mb, R, -X-.3, -X-.15, -Y, Y, 0, L3(12, 5, 2)); tufts_at(mb, R, .2, X, -Y-.8, -Y-.65, 0, L3(9, 4, 1))
    return mb, [((-X, -Y, -.3), (X, Y, E+1.0)), ((X, -1.6, -.3), (X+.58, -.3, 3.4)), ((-X-.72, -1.65, 0), (-X, -.35, .75))]

def ml_cottage_b(R):
    """Casetta del bifolco, lunga e bassa: zoccolo alto di calcare, graticcio, tetto di scandole grigie col colmo lungo il fronte e un abbaino,
    a destra la stalletta di pietra a una falda."""
    mb = MB(); X, Y, B_, E, ZR = 2.6, 1.9, 1.05, 2.95, 5.2; cx = -.7
    with put(mb, cx, -Y, 0):
        lwall(mb, -X, -1.3, -.3, B_, ()); lwall(mb, -.08, X, -.3, B_, ())
        with put(mb, -X, 0, 0): timber_wall(mb, R, X-1.3, E-B_, B_, ML_PL, 1, (0,), wood=ML_DARK)
        with put(mb, -.08, 0, 0): timber_wall(mb, R, X+.08, E-B_, B_, ML_PL, 3, (0, -2), wood=ML_DARK)
        # porta a due ante sovrapposte nel telaio
        with put(mb, -1.28, .12, 0): plank_wall(mb, R, 1.18, 2.2, 0, '#7A4A36', step=.18)
        with tint(mb, ML_DARK):
            for x in (-1.32, -.06): plank(mb, R, (x, -.03, 1.13), (.15, .2, 2.28), long=2)
            plank(mb, R, (-.69, -.04, 2.32), (1.46, .22, .17)); plank(mb, R, (-.69, .06, 1.12), (1.14, .06, .09))
        with tint(mb, KIRON): lst_bar(mb, (-.3, .06, .95), (-.3, .06, 1.1), .018)
        lbox(mb, -1.4, .02, -.45, .12, -.3, .07, .95)
        for x in (.75, 1.85):
            with put(mb, x, -.04, 1.45): town_small(mb, R, .6, .72, frame=HWD, trim=HWD, lit=x < 1, shut='#4E6E5A')
        with put(mb, .24, 0, 2.05): lst_wall_lantern(mb, R)
        lcourse(mb, -X, -1.42, B_-.08, ((.14, .08),)); lcourse(mb, .04, X, B_-.08, ((.14, .08),))
        ml_field(mb, R, .1, X-.2, .4, .95, 6); ml_field(mb, R, -X+.2, -1.4, .4, .95, 4)
        for x in (-2.35, -2.05, -1.75):                                                            # mazzi d'erbe appesi
            cord(mb, [Vector((x, -.14, 2.84)), Vector((x, -.14, 2.32))], .009, ROPE)
            leaves(mb, R, Vector((x, -.16, 2.22)), Vector((.11, .09, .2)), L3(20, 9, 3), ('#8C8A4A', '#A89A52', '#6E7040'), L3(.08, .12, .2))
    with put(mb, cx, Y, 0, 180):
        lwall(mb, -X, X, -.3, B_, (), .9)
        with put(mb, -X, 0, 0): timber_wall(mb, R, 2*X, E-B_, B_, ML_PL, 4, (1, -3), wood=ML_DARK)
        with put(mb, .6, -.04, 1.5): town_small(mb, R, .6, .7, frame=HWD, trim=HWD, lit=False)
    for x, rz in ((cx-X, -90), (cx+X, 90)):
        with put(mb, x, 0, 0, rz):
            lwall(mb, -Y, Y, -.3, B_, (), .92)
            with put(mb, -Y, 0, 0): timber_wall(mb, R, 2*Y, E-B_, B_, ML_PL, 3, (0, -2), wood=ML_DARK)
            with tint(mb, ML_PL): lst_gable_tri(mb, Y, E, ZR-.08)
            with tint(mb, ML_DARK):
                for a, b in (((-Y, E), (Y, E)), ((0, E), (0, ZR-.25)), ((-1.0, E), (0, E+1.0)), ((1.0, E), (0, E+1.0))): beam(mb, R, a, b, .14, .13)
            if rz < 0:
                with put(mb, .5, -.04, E+.25): town_small(mb, R, .42, .5, frame=HWD, trim=HWD, lit=True)
    ml_plinth(mb, R, cx-X, cx+X, -Y, Y, ((cx-1.4, cx+.02),))
    with put(mb, cx, 0, 0): gable_roof(mb, R, -X-.42, X+.35, Y+.45, E-.15, ZR, 'shingle', ML_GREY, sag=-.1, flare=.08)
    global HROOF
    old, HROOF = HROOF, ML_GREY
    try: hold_dormer(mb, R, cx+.95, -Y-.05, E+.35, 0, 1.0, 1.35)
    finally: HROOF = old
    stack(mb, R, cx-1.55, .55, 3.9, 5.85, .28, 2)
    # stalletta a una falda
    x0, x1, y0, y1 = cx+X, cx+X+1.85, -1.25, 1.75
    with put(mb, x0, y0, 0):
        lwall(mb, 0, x1-x0, -.3, 1.8, [(.9, .55, [(-.3, 1.15)])], .95); lst_reveal(mb, .9, .55, -.3, 1.15, .3)
        with tint(mb, '#241C18'): quad(mb, [(.35, .3, 0), (1.45, .3, 0), (1.45, .3, 1.7), (.35, .3, 1.7)], PLASTER, .35)
        with tint(mb, ML_WOOD):
            for i in range(6): plank(mb, R, (.45+i*.18, .1, .48), (.15, .05, .96), long=2)
            plank(mb, R, (.9, .06, .84), (1.12, .05, .1))
        with tint(mb, '#C9A860'): boulder(mb, R, (.9, .2, .0), (.9, .4, .35), .2)
    with put(mb, x1, y0, 0, 90): lwall(mb, 0, y1-y0, -.3, 1.8, (), .9); ml_field(mb, R, .2, y1-y0-.2, .4, 1.6, 10)
    with put(mb, x1, y1, 0, 180): lwall(mb, 0, x1-x0, -.3, 1.8, (), .85)
    lface(mb, [(x0, y0, 1.8), (x1, y0, 1.8), (x0, y0, 2.55)], .95); lface(mb, [(x1, y1, 1.8), (x0, y1, 1.8), (x0, y1, 2.55)], .85)
    roof_face(mb, R, lambda u, v: Vector((lerp(x1+.35, x0-.02, v), lerp(y0-.25, y1+.25, u), lerp(1.74, 2.68, v))), 'shingle', ML_GREY, su=.4, sv=.32, T=.09)
    with put(mb, x1+.45, -.4, 0, 90): wheel(mb, R, .55, .09)
    with put(mb, cx-X-.45, -1.2, 0): barrel(mb, R, .3, .75, '#4A6478')
    ml_logs(mb, R, cx-X+.2, cx-.4, Y+.38, .8, .5)
    with tint(mb, ML_WOOD):
        plank(mb, R, (cx+1.3, -Y-.5, .42), (1.2, .34, .07)); [plank(mb, R, (cx+1.3+s*.5, -Y-.5, .21), (.08, .3, .4), long=2) for s in (-1, 1)]
    leaves(mb, R, Vector((x1, y1-.3, .55)), Vector((.35, .45, .7)), L3(60, 22, 7), s=L3(.1, .15, .26))
    tufts_at(mb, R, cx-X-.2, cx-1.5, -Y-.35, -Y-.22, 0, L3(10, 4, 1)); tufts_at(mb, R, x0, x1, y1+.2, y1+.35, 0, L3(10, 4, 2))
    return mb, [((cx-X, -Y, -.3), (cx+X, Y, E+1.0)), ((x0, y0, -.3), (x1, y1, 2.2)), ((cx-X-.75, -1.5, 0), (cx-X, -.9, .75))]

# ---------- torre dei piccioni viaggiatori
def ml_holes(mb, R, w, z, cols, x0, x1):
    """Fila di buche ad arco con mensola d'involo, sul piano y = 0."""
    with tint(mb, ML_WOOD): plank(mb, R, ((x0+x1)/2, -.13, z-.04), (x1-x0+.3, .28, .055))
    for i in range(cols):
        x = lerp(x0, x1, (i+.5)/cols); a, h = .11, .2; n = L3(7, 5, 3)
        pts = [(x-a, -.09, z), (x+a, -.09, z)]+[(x+a*math.cos(math.pi*q/n), -.09, z+h+a*math.sin(math.pi*q/n)) for q in range(n+1)]
        with tint(mb, '#1E1712'): mb.add(pts, [tuple(range(len(pts)))], [uv(PLASTER, .5, .5)]*len(pts), [.35]*len(pts), smooth=False)
        with tint(mb, '#C9A878'): cord(mb, [Vector((p[0], p[1]-.015, p[2])) for p in pts[1:]+pts[:1]], .022, '#C9A878')
        if R.random() < .34: ml_pigeon(mb, R, x+R.uniform(-.05, .05), -.17, z-.012, R.uniform(-50, 50))

def ml_pigeontower(R):
    """Torre dei piccioni viaggiatori: fusto di calcare di 6 m con porta ad arco e feritoie, colombaia di legno a sbalzo con le buche, tetto a padiglione, lanternino e banderuola."""
    mb = MB(); A, H, B_, TOP = 1.75, 6.0, 2.02, 8.75
    for z0, z1, d in ((-.3, .45, .26), (.45, .9, .13)):
        for x, y, rz, w in face_sides(-A-d, A+d, -A-d, A+d):
            with put(mb, x, y, 0, rz):
                if rz == 0:
                    for a, b in ((0, w/2-.85), (w/2+.85, w)): lbox(mb, a, b, 0, d+.05, z0, z1, .92)
                else: lbox(mb, 0, w, 0, d+.05, z0, z1, .9) if rz == 180 else lbox(mb, d+.05, w-d-.05, 0, d+.05, z0, z1, .9)
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -A, A)):
        with put(mb, x, y, 0, rz):
            if q == 0:
                lwall(mb, 0, w, -.3, H, [(w/2, .62, [(-.3, 1.75), (3.6, 4.3)])])
                ml_door(mb, R, w/2, .62, 1.75, .32); lopening(mb, R, w/2, .42, 3.6, 4.3, True, .3, .2, room=True)
            else:
                lwall(mb, 0, w, -.3, H, [(w/2, .24, [(2.0 if q == 1 else 2.8, 2.6 if q == 1 else 3.4), (4.5, 5.0)])], .9 if q % 2 else .95)
                lopening(mb, R, w/2, .24, 2.0 if q == 1 else 2.8, 2.6 if q == 1 else 3.4, q != 2, .26, .16, room=True); lopening(mb, R, w/2, .24, 4.5, 5.0, q == 1, .26, .16, room=True)
            ml_field(mb, R, .3, w-.3, 1.1, 5.6, 18, ((w/2-.9, w/2+.9, -1, 5.4),))
            lcourse(mb, 0, w, 3.05 if q else 2.9, ((.14, .09),)); lcourse(mb, -.12, w+.12, H-.4, ((.14, .12), (.16, .22)))
    ml_quoins(mb, A, A, .9, H-.45, .38)
    with put(mb, 0, -A, 2.15):
        with put(mb, -1.0, 0, 0): lst_wall_lantern(mb, R)
    with put(mb, 0, -A, 0): lst_banner(mb, R, 1.12, 5.2, 1.9, .6, -.24)
    # colombaia
    for x, y, rz, w in face_sides(-B_, B_, -B_, B_):
        with put(mb, x, y, 0, rz):
            with tint(mb, ML_DARK):
                for i in range(L3(5, 5, 3)):
                    u = lerp(.28, w-.28, i/(L3(5, 5, 3)-1)); plank(mb, R, (u, .14, H+.12), (.15, .55, .17), long=1); log(mb, R, (u, B_-A+.02, H-.55), (u, .03, H+.05), .055)
                plank(mb, R, (w/2, .01, H+.3), (w+.14, .14, .2))
            timber_wall(mb, R, w, TOP-H-.4, H+.4, ML_PL, 2, (), wood=ML_WOOD)
            for z in (H+.72, H+1.45, H+2.18):
                ml_holes(mb, R, w, z, 4, .3, w/2-.14); ml_holes(mb, R, w, z, 4, w/2+.14, w-.3)
    with tint(mb, ML_DARK): quad(mb, [(-B_, B_, H+.22), (B_, B_, H+.22), (B_, -B_, H+.22), (-B_, -B_, H+.22)], PLASTER, .6)
    swept_hip(mb, R, B_, B_, .5, TOP-.04, 2.3, .55, .55, AROOF, .28, su=.4, sv=.34)
    # lanternino con banderuola a piccione
    z = TOP+1.9
    with tint(mb, ML_DARK):
        plank(mb, R, (0, 0, z+.28), (1.32, 1.32, .1))
        for sx in (-1, 1):
            for sy in (-1, 1): plank(mb, R, (sx*.48, sy*.48, z+.7), (.11, .11, .8), long=2)
        plank(mb, R, (0, 0, z+1.12), (1.2, 1.2, .1))
    swept_hip(mb, R, .52, .52, .28, z+1.17, .95, .02, .02, AROOF, .12, su=.26, sv=.22)
    ml_pigeon(mb, R, .2, -.35, z+.33, 20); ml_pigeon(mb, R, -.25, .1, z+.33, 140)
    with tint(mb, '#C9A050'):
        rod(mb, R, (0, 0, z+2.0), (0, 0, z+2.85), .022); rod(mb, R, (-.34, 0, z+2.55), (.34, 0, z+2.55), .012)
        for p in (((-.22, 0, z+2.72), (.1, 0, z+2.66), (.02, 0, z+2.95)), ((.06, 0, z+2.68), (.3, 0, z+2.86), (.14, 0, z+2.66)), ((-.18, 0, z+2.72), (-.36, 0, z+2.64), (-.34, 0, z+2.82))):
            mb.add(list(p), [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [1.]*3, smooth=False)
    # gabbie e sacco del becchime ai piedi
    with put(mb, 1.25, -A-.45, 0):
        for j, (dx, zz) in enumerate(((0, 0), (.62, 0), (.3, .46))):
            with tint(mb, ML_WOOD):
                for zb in (zz+.04, zz+.42): plank(mb, R, (dx, 0, zb), (.56, .42, .05))
                for i in range(6):
                    for s in (-1, 1): lst_bar(mb, (dx-.25+i*.1, s*.19, zz+.05), (dx-.25+i*.1, s*.19, zz+.41), .012)
            if j != 1: ml_pigeon(mb, R, dx, 0, zz+.06, R.uniform(-60, 60))
    sack(mb, R, -1.35, -A-.4, 1.15, '#C9B48A'); ml_pigeon(mb, R, -.95, -A-.75, 0, 40); ml_pigeon(mb, R, -1.2, -A-.9, 0, -70)
    tufts_at(mb, R, -A-.45, -A-.3, -A, A, 0, L3(10, 4, 2)); tufts_at(mb, R, -A, A, A+.3, A+.45, 0, L3(10, 4, 2))
    return mb, [((-A-.15, -A-.15, -.3), (A+.15, A+.15, H)), ((-B_, -B_, H), (B_, B_, TOP+1.2)), ((.95, -A-.7, 0), (2.2, -A-.2, .92))]

# ---------- stazione di posta
def ml_trough(mb, R, x, y, L=2.0, W=.75):
    """Abbeveratoio di calcare con acqua e cannella."""
    with put(mb, x, y, 0):
        for s in (-1, 1): lbox(mb, s*(L/2-.3)-.18, s*(L/2-.3)+.18, -W/2+.06, W/2-.06, -.1, .22, .85)
        lbox(mb, -L/2, L/2, -W/2, W/2, .22, .34, .95)
        for a, b, c, d in ((-L/2, L/2, -W/2, -W/2+.13), (-L/2, L/2, W/2-.13, W/2), (-L/2, -L/2+.13, -W/2+.13, W/2-.13), (L/2-.13, L/2, -W/2+.13, W/2-.13)):
            lbox(mb, a, b, c, d, .34, .66, 1.02); lbox(mb, a-.02, b+.02, c-.02, d+.02, .66, .74, 1.15)
        c3b_water(mb, -L/2+.12, L/2-.12, -W/2+.12, W/2-.12, .66, 11., 10, 4)
        lbox(mb, L/2, L/2+.3, -.17, .17, -.1, 1.15, 1.0); lbox(mb, L/2-.03, L/2+.33, -.2, .2, 1.15, 1.27, 1.15)
        with tint(mb, KIRON): rod(mb, R, (L/2, 0, 1.0), (L/2-.22, 0, 1.0), .03); rod(mb, R, (L/2-.22, 0, 1.0), (L/2-.24, 0, .91), .028)
        with tint(mb, '#A8C4D8'): lst_bar(mb, (L/2-.24, 0, .91), (L/2-.25, 0, .68), .012)

def ml_post(R):
    """Stazione di posta: ufficio di calcare e graticcio con lo sportello sotto la tenda, tettoia per i cavalli con greppia e sbarra, abbeveratoio, insegna col corno."""
    mb = MB(); x0, x1, Y0, Y1, G, E, ZR = -5.0, -1.0, -1.6, 2.0, 2.6, 3.9, 5.9; cx = (x0+x1)/2; X = (x1-x0)/2
    with put(mb, cx, Y0, 0):
        lwall(mb, -X, X, -.3, G, [(-1.05, .55, [(-.3, 1.75)]), (.75, .72, [(1.0, 1.55)])])
        ml_door(mb, R, -1.05, .55, 1.75, .3, col='#3F5484'); lopening(mb, R, .75, .72, 1.0, 1.55, True, .32, .2, bars=False)
        with tint(mb, ML_WOOD):
            plank(mb, R, (.75, -.12, 1.02), (1.72, .46, .08))
            for s in (-1, 1): log(mb, R, (.75+s*.7, -.02, .55), (.75+s*.7, -.3, .98), .04)
        for i, (dx, c) in enumerate(((-.45, C3B_PAPER), (-.1, '#D6C9A6'), (.4, C3B_PAPER))):
            with tint(mb, c): plank(mb, R, (.75+dx, -.14, 1.083), (.28, .2, .05), Matrix.Rotation(R.uniform(-.3, .3), 4, 'Z'))
        with put(mb, .75, 0, 2.72): awning(mb, R, 1.95, .75, .34, '#A3322C', '#8C2A26', 8)
        ml_field(mb, R, -X+.3, X-.3, .4, 2.4, 10, ((-1.8, -.3, -1, 2.5), (-.2, 1.7, .5, 2.6)))
        with put(mb, -.22, 0, 1.95): lst_wall_lantern(mb, R)
    with put(mb, cx, Y1, 0, 180): lwall(mb, -X, X, -.3, G, [(0, .42, [(.95, 1.55)])], .9); lopening(mb, R, 0, .42, .95, 1.55, True, .28, .18, room=True)
    for x, rz in ((x0, -90), (x1, 90)):
        with put(mb, x, (Y0+Y1)/2, 0, rz):
            hy = (Y1-Y0)/2
            lwall(mb, -hy, hy, -.3, G, [(0, .42, [(.95, 1.55)])], .92); lopening(mb, R, 0, .42, .95, 1.55, rz > 0, .28, .18, room=True)
            with tint(mb, ML_PL): lst_gable_tri(mb, hy, E, ZR-.08)
            with tint(mb, ML_WOOD):
                for a, b in (((-hy, E), (hy, E)), ((0, E), (0, ZR-.25))): beam(mb, R, a, b, .14, .13)
    for x, y, rz, w in face_sides(x0, x1, Y0, Y1):
        with put(mb, x, y, 0, rz):
            timber_wall(mb, R, w, E-G, G, ML_PL, 4, (0, -3), wood=ML_WOOD); lcourse(mb, 0, w, G-.1, ((.14, .12),))
    with put(mb, cx, Y0, 0):
        for x in (-1.0, 1.0):
            with put(mb, x, -.05, G+.45): town_small(mb, R, .55, .62, frame=HWD, trim=HWD, lit=True)
    for x in (x0, x1):
        for y in (Y0, Y1):
            for i in range(7): lbox(mb, x-(.26 if i % 2 else .2), x+(.26 if i % 2 else .2), y-(.2 if i % 2 else .26), y+(.2 if i % 2 else .26), .34+i*.31, .34+i*.31+.29, 1.0+.1*(i % 2))
    ml_plinth(mb, R, x0, x1, Y0, Y1, ((cx-1.7, cx-.4),))
    with put(mb, cx, (Y0+Y1)/2, 0): slate_gable(mb, R, -X-.38, X+.3, (Y1-Y0)/2+.45, E-.14, ZR, AROOF, sag=-.06, board=(1, 1))
    stack(mb, R, x0+.85, 1.0, 4.4, 6.3, .28, 2)
    # tettoia dei cavalli
    tx = (.7, 2.6, 4.5); ya, yb = -1.45, 1.75
    for x in tx:
        for y, h in ((ya, 2.6), (yb, 3.15)):
            lbox(mb, x-.18, x+.18, y-.18, y+.18, -.1, .26, 1.08)
            with tint(mb, ML_WOOD):
                plank(mb, R, (x, y, (h+.26)/2), (.18, .18, h-.26), long=2)
                log(mb, R, (x, y, h-.6), (x-.55 if x > 1 else x+.55, y, h-.05), .052)
        with tint(mb, ML_DARK): log(mb, R, (x, ya-.35, 2.53), (x, yb+.3, 3.24), .075, wob=.05)
    with tint(mb, ML_DARK):
        for y, h in ((ya, 2.62), (yb, 3.17)): plank(mb, R, ((x1+tx[2])/2+.1, y, h), (tx[2]-x1+.3, .15, .18))
    roof_face(mb, R, lambda u, v: Vector((lerp(x1+.02, tx[2]+.4, u), lerp(ya-.55, yb+.3, v), lerp(2.6, 3.42, v)-.06*math.sin(math.pi*u))), 'slate', AROOF, su=.42, sv=.34, T=.1)
    with tint(mb, ML_WOOD):                                                                         # parete di fondo di assi e greppia
        for i in range(L3(20, 12, 6)):
            k = L3(20, 12, 6); plank(mb, R, (lerp(x1, tx[2], (i+.5)/k), yb+.12, .95), ((tx[2]-x1)/k-.025, .06, 1.9+R.uniform(-.06, .06)), long=2)
        plank(mb, R, (2.6, yb+.04, 1.5), (tx[2]-x1, .08, .12))
        for i in range(12): lst_bar(mb, (.6+i*.2, yb-.02, 1.3), (.6+i*.2, yb-.42, .85), .022)
        plank(mb, R, (1.7, yb-.42, .84), (2.4, .09, .08)); plank(mb, R, (1.7, yb-.3, .58), (2.4, .42, .07))
    with tint(mb, '#C9A860'):
        for i in range(5): boulder(mb, R, (.8+i*.45, yb-.22, .8), (.55, .38, .34), .22)
        for x, y, z in ((3.8, 1.25, 0), (4.0, .55, 0)):
            with put(mb, x, y, z, R.uniform(-20, 20)): cut_box(mb, -.42, .42, -.26, .26, .46, .46, 1., .08); cord(mb, [Vector((-.2, -.28, 0)), Vector((-.2, -.27, .48)), Vector((-.2, .27, .48))], .012, ML_DARK); cord(mb, [Vector((.2, -.28, 0)), Vector((.2, -.27, .48)), Vector((.2, .27, .48))], .012, ML_DARK)
    with tint(mb, ML_WOOD):                                                                         # sbarra per legare
        for x in (-.55, .55): log(mb, R, (x, -2.1, -.1), (x, -2.1, 1.05), .075, wob=.1)
        log(mb, R, (-.72, -2.1, .98), (.72, -2.1, .98), .055)
    with tint(mb, KIRON): cord(mb, [Vector((.55+.09*math.cos(a), -2.18, .8+.09*math.sin(a))) for a in (2*math.pi*i/10 for i in range(11))], .014, KIRON)
    ml_trough(mb, R, 2.7, -2.15)
    # sacchi di posta, casse, insegna col corno
    for x, y, s in ((-1.55, -2.0, 1.0), (-1.15, -2.15, .8), (-.75, -1.75, .9)): sack(mb, R, x, y, s, '#8A6A4C')
    with put(mb, -4.7, -2.05, 0, 8): crate(mb, R, .6, .48)
    with put(mb, -4.68, -2.03, .46, -12): crate(mb, R, .42, .32)
    with put(mb, 5.0, -1.9, 0):
        with tint(mb, ML_DARK): log(mb, R, (0, 0, -.2), (0, 0, 3.0), .09, .075, wob=.1); log(mb, R, (.05, 0, 2.85), (-.95, 0, 2.85), .055); log(mb, R, (0, 0, 2.3), (-.55, 0, 2.82), .04)
        with tint(mb, '#3F5484'): plank(mb, R, (-.55, 0, 2.35), (.66, .06, .62), long=2)
        for s in (-1, 1):
            cord(mb, [Vector((-.55+dx, 0, z)) for dx, z in ((s*.25, 2.82), (s*.25, 2.65))], .01, KIRON)
            cord(mb, [Vector((-.55+.17*math.cos(a)*(1 if s < 0 else -1), s*.055, 2.36+.15*math.sin(a))) for a in (.3+i*.42 for i in range(12))], .03, '#C9A050')
            with tint(mb, '#C9A050'):
                with put(mb, -.55-.17*s*math.cos(.3), s*.055, 2.42, 0, 0, 40*s): lathe(mb, [(.03, 0, .9), (.085, .11, 1.1), (.0, .10, .6)], PLASTER, n=L3(9, 6, 4))
        with put(mb, 0, 0, 3.0): lantern_box(mb, R, .09, .14, .3)
    ml_pigeon(mb, R, -3.0, .2, 5.9, 90)
    tufts_at(mb, R, x0-.3, x0-.15, Y0, Y1, 0, L3(10, 4, 2)); tufts_at(mb, R, x0, tx[2], yb+.35, yb+.5, 0, L3(18, 8, 3))
    B = [((x0, Y0, -.3), (x1, Y1, E+.8))]+[((x-.15, y-.15, 0), (x+.15, y+.15, 2.6)) for x in tx for y in (ya, yb)]
    return mb, B+[((x1, yb-.45, 0), (tx[2], yb+.2, 1.9)), ((1.7, -2.55, 0), (4.05, -1.75, .74)), ((-.65, -2.18, 0), (.65, -2.02, 1.05)), ((4.9, -2.0, 0), (5.1, -1.8, 3.0))]

# ---------- postierla nelle mura: stesso modulo, profilo e quote di hold_city_wall_800
def ml_postern_leaf(R, w, zs):
    """Anta unica ad arco, origine sul cardine sinistro, si estende verso +X."""
    lf = MB(); r = w/2
    plank_wall(lf, R, w, 0, 0, '#6E4A32', top=lambda x: zs+math.sqrt(max(0, r*r-(x-r)**2))-.03, step=.21)
    with tint(lf, KIRON):
        for z in (.35, 1.1, zs-.05):
            plank(lf, R, (r*.8, -.09, z), (w*.82, .035, .09))
            for i in range(4): cut_box(lf, .2+i*w*.22-.02, .2+i*w*.22+.02, -.125, -.09, z+.02, .04, 1., .006)
        cord(lf, [Vector((w*.82+.07*math.cos(a), -.11, .95+.07*math.sin(a))) for a in (2*math.pi*i/10 for i in range(11))], .014, KIRON)
    return lf

def ml_postern(R):
    """Postierla: modulo di 8 m delle mura (fronte y = -1,3, camminamento 7,2, merli fino a 8,28) con un passaggio ad arco largo 1,5 e alto 2,5,
    avancorpo con tettuccio d'ardesia e lanterna fuori, ghiera e lanterna dentro. Anta a parte (porta nelle statistiche)."""
    mb = MB(); X, Y, H, r, zs = 4., 1.3, 7.2, .75, 1.75; PW, PY = 1.35, Y+.42
    cut = lambda hw, top: (lambda p, q: [(0, 4-hw), (4+hw, 8)] if p < top else [(0, 8)])
    with put(mb, -X, -Y, 0):
        with put(mb, 0, -.35, 0):
            cut_wall(mb, R, lambda p, q: [(0, 8)], -1.6, 0, .06, .55, (1.0, 1.7), .04)
            cut_wall(mb, R, lambda p, q: [(0, 4-PW), (4+PW, 8)], 0, 1.3, .06, .65, (.9, 1.4), .04)
        with tint(mb, HS3): [cut_box(mb, a+.004, b-.004, -.46, .02, 1.48, .20, R.uniform(.92, 1.04), .04) for a, b in ((0, 1.35), (1.35, 4-PW), (4+PW, 6.65), (6.65, 8))]
        cut_wall(mb, R, cut(1.0, 3.0), 1.3, H, .05, .50, (.9, 1.5), .03)
        for x in (1.4, 6.6):
            with tint(mb, '#2A2C38'): quad(mb, [(x-.08, -.075, 3.6), (x+.08, -.075, 3.6), (x+.08, -.075, 5.0), (x-.08, -.075, 5.0)], PLASTER, .3)
            with tint(mb, HS3): [cut_box(mb, x+q-.12, x+q+.12, -.13, 0, 5.05, 1.5) for q in (-.22, .22)]; cut_box(mb, x-.42, x+.42, -.15, 0, 5.3, .24); cut_box(mb, x-.42, x+.42, -.15, 0, 3.58, .16)
        for bx in (4-2.1, 4+1.4):                                                                  # due contrafforti bassi ai lati della porta
            with put(mb, bx, -.7, 0):
                cut_wall(mb, R, lambda p, q: [(0, .7)], -1.6, 4.4, .05, .50, (.7, .9), .03)
                for x, rz in ((0, -90), (.7, 90)):
                    with put(mb, x, .7 if rz < 0 else 0, 0, rz): cut_wall(mb, R, lambda p, q: [(0, .7)], -1.6, 4.4, .04, .50, (.7, .7), .03)
                with tint(mb, HS3), put(mb, .35, 0, 4.38, 0, 38): cut_box(mb, -.43, .43, -.08, .98, .16, .18)
        wall_banner(mb, R, 4, 6.35, 2.0, .85, -.5)
        cornice(mb, 0, 8, H-.28, ((.12, .14), (.16, .30)), 1.6); merlons(mb, R, 0, 8, -.05, H)
        if C.lod < 2:
            with tint(mb, HS3): [cut_box(mb, i*1.0+.38, i*1.0+.62, -.26, 0, H-.26, .30) for i in range(8)]
    # avancorpo con l'arco
    with put(mb, -PW, -PY, 0):
        cut_wall(mb, R, arch_gap(0, 2*PW, PW, r+.04, zs), 0, 3.0, .05, .43, (.45, .85), .025); arch_plate(mb, 0, 2*PW, 3.0, PW, r, zs, .02, HS2)
        with put(mb, PW, 0, 0), tint(mb, HS3):
            cut_arch(mb, 0, r, zs, L3(11, 9, 5), .30, .13)
            for s in (-1, 1):
                for i in range(4): cut_box(mb, s*(r+.14)-.14-(.05 if i % 2 else 0)*(s < 0), s*(r+.14)+.14+(.05 if i % 2 else 0)*(s > 0), -.11, .02, (i+1)*zs/4-.008, zs/4-.016, .95+.07*(i % 2), .025)
            cut_box(mb, -PW-.08, PW+.08, -.16, .5, 3.16, .16)
    for s in (-1, 1):
        with put(mb, s*PW, -PY if s > 0 else -Y, 0, 90*s): cut_wall(mb, R, lambda p, q: [(0, PY-Y)], 0, 3.0, .04, .43, (.42, .42), .02)
    for s in (-1, 1):                                                                              # tettuccio a due falde
        roof_face(mb, R, lambda u, v, s=s: Vector((lerp(s*(PW+.3), 0, v), lerp(-PY-.3, -Y+.02, u), lerp(3.14, 3.95, v))), 'slate', AROOF, su=.34, sv=.28, T=.09)
    with tint(mb, HS2): mb.add([(-PW-.05, -PY, 3.16), (PW+.05, -PY, 3.16), (0, -PY, 3.82)], [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, 1)], [.9]*3, smooth=False)
    seal(mb, 0, 3.40, -PY-.02, .14)
    with put(mb, -1.02, -PY, 2.35): lst_wall_lantern(mb, R)
    # passaggio: volta, soglia e lastre
    arch_soffit(mb, 0, r, zs, -PY+.02, Y)
    n = L3(7, 5, 3)
    for i in range(n):
        a, b = lerp(-PY-.25, Y+.2, i/n), lerp(-PY-.25, Y+.2, (i+1)/n)
        with tint(mb, R.choice(AST)): cut_box(mb, -r-.04, r+.04, a+.006, b-.006, .035+R.uniform(-.006, .006), .2, R.uniform(.82, .98), .015)
    # faccia interna
    with put(mb, X, Y, 0, 180):
        cut_wall(mb, R, arch_gap(0, 8, 4, r+.04, zs), -.3, H-.1, .05, .43, (.9, 1.5), .03); arch_plate(mb, 0, 8, H-.1, 4, r, zs, .03, HS2)
        with put(mb, 4, 0, 0), tint(mb, HS3):
            cut_arch(mb, 0, r, zs, L3(11, 9, 5), .32, .14)
            for s in (-1, 1): cut_box(mb, s*(r+.16)-.22, s*(r+.16)+.22, -.16, .02, zs, .18, 1.0, .03)
        cornice(mb, 0, 8, H-.22, ((.18, .22),), 1.6); iron_rail(mb, R, (0, .02, H), (8, .02, H), 1.0, .22)
        with put(mb, 2.75, 0, 2.35): lst_wall_lantern(mb, R)
    for i in range(L3(8, 5, 2)):
        k = L3(8, 5, 2)
        with tint(mb, R.choice(AST)): cut_box(mb, lerp(-X, X, i/k)+.004, lerp(-X, X, (i+1)/k)-.004, -Y+.15, Y, H+.01, .14, R.uniform(.88, 1.02), .02)
    for sg in (-1, 1):
        with tint(mb, HPL): P_ = [(sg*X, -Y, -.3), (sg*X, Y, -.3), (sg*X, Y, H), (sg*X, -Y, H)]; quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .7)
    lf = ml_postern_leaf(R, 2*r, zs); hinge = (-r, -Y+.05, .04)
    if C.lod == 0: DOORS.append((lf, hinge, 0., 2*r, zs+r, 85))
    else: merge(mb, lf, *hinge)
    for x0_, x1_ in ((-X, -PW-.2), (PW+.2, X)):
        tufts_at(mb, R, x0_, x1_, -Y-.95, -Y-.5, 0, L3(12, 6, 2)); tufts_at(mb, R, x0_, x1_, Y+.15, Y+.4, 0, L3(7, 3, 1))
        cushions_(mb, R, [(R.uniform(x0_+.3, x1_-.3), -Y-.55, 0, R.uniform(.14, .26)) for _ in range(3)])
    B = []
    for a, b in ((-X, -r), (r, X)): B += [((a, -Y-.4, -1.6), (b, Y, H))]
    B += [((-r, -Y-.4, -1.6), (r, Y, 0)), ((-r, -Y, zs+r), (r, Y, H)), ((-X, -Y-.3, H), (X, -Y+.2, H+1.1)), ((-X, Y-.05, H), (X, Y+.05, H+1.0))]
    B += [((-PW, -PY, 0), (-r, -Y-.4, 3.0)), ((r, -PY, 0), (PW, -Y-.4, 3.0))]
    return mb, B

# ---------- staccionata
def ml_post_stake(mb, R, x, h=1.18):
    with tint(mb, ML_WOOD): log(mb, R, (x, 0, -.35), (x+R.uniform(-.02, .02), R.uniform(-.02, .02), h), .085, .07, wob=.18)

def ml_fence(R):
    """Staccionata, modulo di 3 m lungo X (da -1,5 a 1,5): paletti a -1,5 e 0, due correnti e una controventatura. Chiudere la fila con hold_mill_fence_post a +1,5."""
    mb = MB()
    for x in (-1.5, 0.): ml_post_stake(mb, R, x)
    with tint(mb, '#8A6444'):
        for z in (.45, .9):
            for a in (-1.5, 0.): log(mb, R, (a-.06, -.085, z+R.uniform(-.04, .04)), (a+1.56, -.085, z+R.uniform(-.04, .04)), .052, wob=.16)
        log(mb, R, (-1.45, .085, .2), (-.05, .085, .92), .038, wob=.14); log(mb, R, (.05, .085, .92), (1.45, .085, .2), .038, wob=.14)
    for x in (-1.5, 0.):
        for z in (.45, .9): cord(mb, [Vector((x+.10*math.cos(a), .10*math.sin(a)-.03, z+.01*math.sin(2*a))) for a in (2*math.pi*i/10 for i in range(11))], .016, ROPE)
    tufts_at(mb, R, -1.45, 1.45, -.12, .1, 0, L3(16, 7, 2))
    return mb, [((-1.55, -.14, 0), (1.5, .12, 1.15))]

def ml_fence_post(R):
    """Paletto di chiusura della staccionata, col rinforzo."""
    mb = MB(); ml_post_stake(mb, R, 0, 1.24)
    with tint(mb, '#8A6444'): log(mb, R, (0, .42, -.05), (0, .04, .72), .045, wob=.12)
    for z in (.45, .9): cord(mb, [Vector((.10*math.cos(a), .10*math.sin(a), z+.012*math.sin(2*a))) for a in (2*math.pi*i/10 for i in range(11))], .018, ROPE)
    tufts_at(mb, R, -.15, .15, -.15, .1, 0, L3(5, 3, 1))
    return mb, [((-.1, -.1, 0), (.1, .1, 1.2))]

def ml_seeded(fn, seed):
    def go(R):
        mb, boxes = fn(random.Random(seed)); tufts_at(mb, random.Random(seed), 0, 0, 0, 0, -.9, 1) if fn not in (ml_wheel, ml_postern) else None
        return mb, boxes
    return go

WEST_MILL = {n: ml_seeded(f, s) for n, f, s in (
    ("hold_mill_house", ml_house, 4101), ("hold_mill_wheel", ml_wheel, 4102), ("hold_mill_dryshed", ml_dryshed, 4103), ("hold_mill_cottage_a", ml_cottage_a, 4104),
    ("hold_mill_cottage_b", ml_cottage_b, 4105), ("hold_mill_pigeontower", ml_pigeontower, 4106), ("hold_mill_post", ml_post, 4107), ("hold_mill_postern", ml_postern, 4108),
    ("hold_mill_fence", ml_fence, 4109), ("hold_mill_fence_post", ml_fence_post, 4110))}
