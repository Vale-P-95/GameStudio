# ---------- Scrivenhold, la citta' attorno al viale e al mercato: muri alti tra le terrazze, chiuse del canale, porta coi due basamenti, mura, androne passante
# Stessa pietra grigia, ardesia blu e ceralacca del viale (avenue.py). Le quote sono quelle del livello: salti di 1,6, 3,2 e 4,8 m.
def rampart(H, kind='a'):
    def go(R):
        """Muro tra due terrazze, modulo di 3 m lungo X, fronte a y = 0 verso -Y, alto H, con zoccolo, nicchia cieca ad arco e balaustra in cima. b = lampada e stendardo al posto della nicchia."""
        mb = MB(); r = .72; zs = H-1.25-.30
        with put(mb, -1.5, 0, 0):
            span = arch_gap(0, 3, 1.5, r+.02, zs) if kind == 'a' else (lambda p, q: [(0, 3)])
            cut_wall(mb, R, lambda p, q: [(0, 3)], -.3, .55, .14, .42, (.8, 1.3), .035); cut_wall(mb, R, span, .55, H-.2, .05, .40, (.7, 1.2))
            if kind == 'a':
                arch_plate(mb, 0, 3, H-.2, 1.5, r, zs, .03, HS2); arch_soffit(mb, 1.5, r, zs, -.01, .30, '#A29D94', .8, .6)
                with put(mb, 1.5-r, .30, .5): cut_wall(mb, R, lambda p, q: [(0, 2*r)], 0, zs+r-.45, .02, .34, (.5, .8))
                with put(mb, 1.5, 0, 0), tint(mb, HS3): cut_arch(mb, 0, r, zs, L3(9, 7, 5), .24, .12)
            else:
                wall_lamp(mb, R, .75, H-1.35, -.04)
                if H > 4: wall_banner(mb, R, 2.1, H-.75, 2.6, .85, -.55)
            cornice(mb, 0, 3, .55, ((.10, .19),)); cornice(mb, 0, 3, H-.30, ((.10, .13), (.12, .24)))
        with put(mb, 0, .10, H-.06): balustrade(mb, R, -1.5, 1.5, 0, (1, 0))
        tufts_at(mb, R, -1.5, 1.5, -.42, -.18, 0, L3(12, 6, 2)); cushions_(mb, R, [(R.uniform(-1.4, 1.4), -.22, 0, R.uniform(.10, .18)) for _ in range(3)])
        return mb, [((-1.5, -.12, -.3), (1.5, .4, H+1.05))]
    return go
def low_wall(R):
    """Muro grigio di 1,6 m tra due terrazze vicine: modulo di 3 m, zoccolo e balaustra."""
    mb = MB(); H = 1.6
    with put(mb, -1.5, 0, 0): cut_wall(mb, R, lambda p, q: [(0, 3)], -.3, H-.2, .06, .40, (.7, 1.2)); cornice(mb, 0, 3, H-.28, ((.10, .13), (.10, .22)))
    with put(mb, 0, .10, H-.06): balustrade(mb, R, -1.5, 1.5, 0, (1, 0))
    tufts_at(mb, R, -1.5, 1.5, -.42, -.18, 0, L3(12, 6, 2)); cushions_(mb, R, [(R.uniform(-1.4, 1.4), -.2, 0, R.uniform(.10, .18)) for _ in range(3)]); return mb, [((-1.5, -.12, -.3), (1.5, .4, H+1.05))]
def stair_block(H):
    def go(R):
        """Basamento sotto le rampe alte della scalea (9 m x 5,2 m, alto H): davanti 1,6 m di pianerottolo lastricato, dietro ci si appoggia la rampa seguente. Origine al centro dello spigolo davanti."""
        mb = MB(); X, L = 4.5, 5.2
        for sg in (-1, 1):
            with put(mb, sg*X, 0 if sg > 0 else L, 0, 90*sg): cut_wall(mb, R, lambda p, q: [(0, L)], -.3, H, .03, .40, (.7, 1.2))
            with put(mb, sg*(X-.25), 0, H-.02, 90), tint(mb, HS3): coping(mb, R, 0, 1.62, .33, 0, .9, .14)
            with put(mb, sg*(X-.25), .82, H), tint(mb, HS3): worn_slab(mb, R, -.34, .34, -.34, .34, .85, 1.1); worn_slab(mb, R, -.42, .42, -.42, .42, 1.0, .16)
            with put(mb, sg*(X-.25), .82, 0): planter(mb, R, 0, 0, H+1.0, .28, .34, 80)
        k = L3(6, 6, 3)
        for i in range(k):
            for j in range(L3(2, 2, 1)):
                m = L3(2, 2, 1)
                with tint(mb, R.choice(AST)): cut_box(mb, lerp(-4, 4, i/k)+.004, lerp(-4, 4, (i+1)/k)-.004, lerp(-.02, 1.7, j/m)+.004, lerp(-.02, 1.7, (j+1)/m)-.004, H+R.uniform(-.004, .004), .2, R.uniform(.88, 1.05), .02)
        return mb, [((-X, 0, -.3), (X, L, H))]+[((min(sg*4, sg*X), 0, H), (max(sg*4, sg*X), 1.6, H+1.0)) for sg in (-1, 1)]
    return go
def terrace_stair(R):
    """La terrazza del mercato (hold_terrace_400) dove arriva la scala esterna: la balaustra lascia un varco di 1,7 m, il retro e' aperto verso il giardino alto."""
    mb = MB(); w, Y, F = 4., 2.4, 3.6
    with put(mb, -2, -Y, 0): ashlar(mb, R, lambda p, q: [(0, w)], -.3, F-.18); string_course(mb, R, 0, w, F-.18, .20, .24)
    with put(mb, 0, -Y+.12, F): balustrade(mb, R, -2, -.98, 0); balustrade(mb, R, .98, 2, 0)
    n, m = L3(5, 4, 2), L3(5, 4, 2)
    for i in range(n):
        for j in range(m):
            with tint(mb, R.choice((HS, HS2, HS3))): worn_slab(mb, R, lerp(-2, 2, i/n)+.012, lerp(-2, 2, (i+1)/n)-.012, lerp(-Y, Y, j/m)+.012, lerp(-Y, Y, (j+1)/m)-.012, F-R.uniform(0, .025), .16)
    with put(mb, 2, Y, 0, 180): ashlar(mb, R, lambda p, z_: [(0, w)], -.3, F-.02)
    for sg in (-1, 1):
        P_ = [(sg*2, -Y, -.3), (sg*2, Y, -.3), (sg*2, Y, F-.1), (sg*2, -Y, F-.1)]
        with tint(mb, HPL): quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .7)
        planter(mb, R, sg*1.5, -1.3, F, .26, .34)
    tufts_at(mb, R, -2, 2, -Y-.35, -Y-.15, 0, L3(16, 7, 2)); return mb, [((-2, -Y, -.3), (2, Y, F))]+[((min(sg*.98, sg*2), -Y, F), (max(sg*.98, sg*2), -Y+.3, F+1.1)) for sg in (-1, 1)]
def ramp_pier(H):
    def go(R):
        """Pilastro in testa al muro alto: copre lo spigolo accanto alla scalea e porta un vaso."""
        mb = MB()
        for x, y, rz, w in face_sides(-.42, .42, -.34, .50):
            with put(mb, x, y, 0, rz): cut_wall(mb, R, lambda p, q: [(0, w)], -.3, H+1.05, .05, .42, (.5, .84), .03)
        with put(mb, 0, .08, 0), tint(mb, HS3): worn_slab(mb, R, -.56, .56, -.54, .54, H+1.22, .20); worn_slab(mb, R, -.52, .52, -.50, .50, .60, .16)
        planter(mb, R, 0, .08, H+1.21, .36, .46, 120); tufts_at(mb, R, -.5, .5, -.6, -.45, 0, L3(8, 4, 1)); return mb, [((-.47, -.42, -.3), (.47, .55, H+1.4))]
    return go
def lock(H):
    def go(R):
        """Chiusa tra due tratti di canale: il fondo sale di H. Spalle di conci, porte vinciane di legno con traverse di ferro, passerella con ringhiera; l'acqua trabocca nel mezzo (la mette il livello). Fronte a y = 0 verso -Y, origine alla quota bassa."""
        mb = MB(); a = CW/2; Z = H-1.0
        for sg in (-1, 1):
            with put(mb, -a-.62 if sg < 0 else a, 0, 0): cut_wall(mb, R, lambda p, q: [(0, .62)], -CD, H-.12, .07, .42, (.62, .62), .035)
            with put(mb, sg*a, .92 if sg > 0 else 0, 0, -90*sg): cut_wall(mb, R, lambda p, q: [(0, .92)], -CD, H-.12, .03, .42, (.45, .92), .03)
            with tint(mb, HS3): cut_box(mb, sg*(a+.31)-.42, sg*(a+.31)+.42, -.16, .95, H+.06, .20)
        for sg in (-1, 1):                                                                         # battenti a V verso monte, tavole verticali
            with put(mb, sg*a, .30, 0, -14*sg):
                w = a/math.cos(math.radians(14)); s_ = -sg
                m = L3(7, 5, 3)
                for i in range(m):
                    x0, x1 = sorted((s_*w*i/m, s_*w*(i+1)/m))
                    with tint(mb, R.choice(('#5E4A38', '#6A5440', '#54422F'))): plank(mb, R, ((x0+x1)/2, 0, (Z-CD)/2), (x1-x0-.012, .12, Z+CD), long=2)
                with tint(mb, '#4A3A2C'): [plank(mb, R, (s_*w/2, -.10, z), (w, .10, .20), long=0) for z in (-1.0, Z*.35, Z-.16)]
                for z in (-1.0+.0, Z-.16): rod(mb, R, (s_*.1, -.17, z), (s_*w*.8, -.17, z), .022)
        with tint(mb, '#6A5440'):                                                                  # passerella
            n = L3(16, 9, 4); [plank(mb, R, (lerp(-a, a, (i+.5)/n), .52, H-.02), (2*a/n-.012, .92, .07), long=1) for i in range(n)]
            [beam(mb, R, (-a, y, H-.14), (a, y, H-.14), .16, .18) for y in (.16, .88)]
        iron_rail(mb, R, (-a-.2, .06, H+.03), (a+.2, .06, H+.03), .95, .16)
        cushions_(mb, R, [(sg*(a+.3), -.12, z, .12) for sg in (-1, 1) for z in (.05, .5)]); tufts_at(mb, R, -a-.6, -a-.1, -.2, -.05, .02, L3(4, 2, 1))
        return mb, [((-a-.62, -.05, -CD-.2), (a+.62, .98, H))]+[((-a-.62, .0, H), (a+.62, .10, H+1.0))]
    return go
def canal_mouth(H):
    def go(R):
        """Dove il canale esce da sotto la piazza alta: muro alto H con arco e inferriata, balaustra in cima. Largo 5 m."""
        mb = MB(); a = CW/2; r = 1.45; zs = -.05
        with put(mb, -2.5, 0, 0):
            cut_wall(mb, R, arch_gap(0, 5, 2.5, r+.03, zs), -CD, H-.2, .06, .44, (.8, 1.3), .035); arch_plate(mb, 0, 5, H-.2, 2.5, r+.02, zs, .02, HS2); arch_soffit(mb, 2.5, r, zs, -.01, 2.6, '#8A857C', .7, .16)
            with put(mb, 2.5, 0, 0), tint(mb, HS3): cut_arch(mb, 0, r, zs, L3(11, 9, 7), .34, .18)
            with tint(mb, '#1C2030'): quad(mb, [(2.5-r-.1, 2.6, -CD), (2.5+r+.1, 2.6, -CD), (2.5+r+.1, 2.6, zs+r+.1), (2.5-r-.1, 2.6, zs+r+.1)], PLASTER, .25)
            for i in range(1, 9): x = 2.5-r+2*r*i/9; rod(mb, R, (x, .30, -1.5), (x, .30, zs+math.sqrt(max(0, r*r-(x-2.5)**2))), .026)
            [rod(mb, R, (2.5-r, .30, z), (2.5+r, .30, z), .022) for z in (-.9, .1)]
            cornice(mb, 0, 5, H-.30, ((.10, .13), (.12, .24)))
            if H > 4: wall_banner(mb, R, .55, H-.8, 2.6, .85, -.55); wall_banner(mb, R, 4.45, H-.8, 2.6, .85, -.55)
        with put(mb, 0, .10, H-.06): balustrade(mb, R, -2.5, 2.5, 0, (1, 0))
        ripple(mb, R, lambda u, v: (lerp(-r, r, v), lerp(2.6, 0, u)), -1.3, '#1E2E5C', '#6F7FB8', cx=99, cy=0)
        cushions_(mb, R, [(R.uniform(-2.3, 2.3), -.12, .02, R.uniform(.1, .2)) for _ in range(5)]); return mb, [((-2.5, -.12, -CD), (-1.8, .4, H+1.05)), ((1.8, -.12, -CD), (2.5, .4, H+1.05)), ((-1.8, -.12, -.6), (1.8, .4, H+1.05))]
    return go
def merlons(mb, R, x0, x1, y, z, d=.5, step=1.6):
    """Merli guelfi lungo X, con copertina di pietra."""
    n = max(1, round((x1-x0)/step))
    for i in range(n):
        c = lerp(x0, x1, (i+.5)/n)
        with tint(mb, R.choice(AST)): cut_box(mb, c-.46, c+.46, y-d/2, y+d/2, z+.95, .95, R.uniform(.92, 1.04), .03)
        with tint(mb, HS3): cut_box(mb, c-.53, c+.53, y-d/2-.07, y+d/2+.07, z+1.08, .14)
def city_wall(R):
    """Mura della citta', modulo di 8 m, fronte a y = -1,3: scarpa al piede, contrafforte, feritoie, camminamento a 7,2 m e merli."""
    mb = MB(); X, Y, H = 4., 1.3, 7.2
    with put(mb, -X, -Y, 0):
        with put(mb, 0, -.35, 0): cut_wall(mb, R, lambda p, q: [(0, 8)], -1.6, 1.3, .06, .55, (1.0, 1.7), .04)
        with tint(mb, HS3): [cut_box(mb, i*2+.004, i*2+1.996, -.46, .02, 1.48, .20, R.uniform(.92, 1.04), .04) for i in range(4)]
        cut_wall(mb, R, lambda p, q: [(0, 8)], 1.3, H, .05, .50, (.9, 1.5), .03)
        for x in (2., 6.):
            with tint(mb, '#2A2C38'): quad(mb, [(x-.08, -.075, 3.6), (x+.08, -.075, 3.6), (x+.08, -.075, 5.0), (x-.08, -.075, 5.0)], PLASTER, .3)
            with tint(mb, HS3): [cut_box(mb, x+q-.12, x+q+.12, -.13, 0, 5.05, 1.5) for q in (-.22, .22)]; cut_box(mb, x-.42, x+.42, -.15, 0, 5.3, .24); cut_box(mb, x-.42, x+.42, -.15, 0, 3.58, .16)
        with put(mb, 3.4, -.75, 0):                                                                # contrafforte
            cut_wall(mb, R, lambda p, q: [(0, 1.2)], -1.6, 5.4, .05, .50, (.6, 1.2), .03)
            for x, rz in ((0, -90), (1.2, 90)):
                with put(mb, x, .75 if rz < 0 else 0, 0, rz): cut_wall(mb, R, lambda p, q: [(0, .75)], -1.6, 5.4, .04, .50, (.75, .75), .03)
            with tint(mb, HS3), put(mb, .6, 0, 5.38, 0, 38): cut_box(mb, -.70, .70, -.08, 1.05, .16, .18)
        cornice(mb, 0, 8, H-.28, ((.12, .14), (.16, .30)), 1.6); [merlons(mb, R, 0, 8, -.05, H)]
        if C.lod < 2:
            with tint(mb, HS3): [cut_box(mb, i*1.0+.38, i*1.0+.62, -.26, 0, H-.26, .30) for i in range(8)]
    with put(mb, X, Y, 0, 180): cut_wall(mb, R, lambda p, q: [(0, 8)], -.3, H-.1, .05, .50, (.9, 1.5), .03); cornice(mb, 0, 8, H-.22, ((.18, .22),), 1.6); iron_rail(mb, R, (0, .02, H), (8, .02, H), 1.0, .22)
    for i in range(L3(8, 5, 2)):
        k = L3(8, 5, 2)
        with tint(mb, R.choice(AST)): cut_box(mb, lerp(-X, X, i/k)+.004, lerp(-X, X, (i+1)/k)-.004, -Y+.15, Y, H+.01, .14, R.uniform(.88, 1.02), .02)
    for sg in (-1, 1):
        with tint(mb, HPL): P_ = [(sg*X, -Y, -.3), (sg*X, Y, -.3), (sg*X, Y, H), (sg*X, -Y, H)]; quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .7)
    tufts_at(mb, R, -X, X, -Y-.95, -Y-.5, 0, L3(26, 12, 4)); tufts_at(mb, R, -X, X, Y+.15, Y+.4, 0, L3(12, 6, 2)); cushions_(mb, R, [(R.uniform(-3.8, 3.8), -Y-.55, 0, R.uniform(.14, .28)) for _ in range(6)])
    return mb, [((-X, -Y-.4, -1.6), (X, Y, H)), ((-X, -Y-.3, H), (X, -Y+.2, H+1.1)), ((-X, Y-.05, H), (X, Y+.05, H+1.0))]
def turret(mb, R, a, H, cap, face=(1, 1, 1, 1)):
    """Torre quadrata di lato 2a con cornicione, merli e tetto d'ardesia; face = quali lati hanno finestre."""
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz):
            with put(mb, 0, -.18, 0): cut_wall(mb, R, lambda p, z_: [(-.18, w+.18)], -1.6, 1.3, .06, .55, (1.0, 1.7), .04)
            cornice(mb, -.24, w+.24, 1.3, ((.16, .28),)); cut_wall(mb, R, lambda p, z_: [(0, w)], 1.3, H, .05, .50, (.8, 1.4), .03)
            with tint(mb, HS3): [cut_box(mb, k*(w-.52)-.04+k*.08, k*(w-.52)+.52-.04+k*.08, -.14, 0, i*1.0+2.2, .48) for k in (0, 1) for i in range(int(H-2))]
            if face[q]:
                for z in (H*.36, H*.62): cut_win(mb, R, w/2, z, .62, 1.25)
            cornice(mb, -.2, w+.2, H-.2, ((.12, .16), (.14, .30), (.16, .46)), 1.6)
            if C.lod < 2: 
                with tint(mb, HS3): [cut_box(mb, lerp(.2, w-.2, i/6)-.12, lerp(.2, w-.2, i/6)+.12, -.34, 0, H-.18, .34) for i in range(7)]
            merlons(mb, R, -.3, w+.3, -.12, H+.2, .42, 1.3)
    b = a-.55
    for q, (x, y, rz, w) in enumerate(face_sides(-b, b, -b, b)):
        with put(mb, x, y, 0, rz):
            with tint(mb, HPL): plaster_wall(mb, R, w, 2.0, H)
            cut_win(mb, R, w/2, H+.75, .7, .85, True, None, False)
    with tint(mb, HS2): quad(mb, [(-a-.3, -a-.3, H+.2), (a+.3, -a-.3, H+.2), (a+.3, a+.3, H+.2), (-a-.3, a+.3, H+.2)], PLASTER, .6)
    swept_hip(mb, R, b, b, .55, H+1.85, cap, .05, .05, HROOF, .22, su=.44, sv=.38); rod(mb, R, (0, 0, H+cap+1.9), (0, 0, H+cap+3.4), .035)
    with put(mb, 0, 0, H+cap+2.1), tint(mb, '#C9A050'): lathe(mb, [(0, 0, .8), (.15, .12, 1), (.15, .20, 1.1), (0, .32, 1.1)], PLASTER, n=L3(10, 7, 5))
def wall_tower(R):
    """Torre delle mura, 6 m di lato, 11 m piu' il tetto: agli angoli e a meta' dei lati lunghi."""
    mb = MB(); turret(mb, R, 3., 11., 5.5); tufts_at(mb, R, -3, 3, -3.7, -3.35, 0, L3(16, 8, 3)); return mb, [((-3.2, -3.2, -1.6), (3.2, 3.2, 12.5))]
def city_gate(R):
    """Porta della citta': due torri di 6 m e un corpo largo 9 m con l'arco di 5 m, saracinesca alzata, stendardi e un grande sigillo sopra l'arco. Fronte a y = -3 verso -Y."""
    mb = MB(); r, zs = 2.5, 3.6; D = 2.4; H = 9.4; w = 9.
    for sg in (-1, 1):
        with put(mb, sg*7.4, 0, 0): turret(mb, R, 3., 13.2, 6.5)
    for rz in (0, 180):
        with put(mb, 0, 0, 0, rz), put(mb, -w/2, -D, 0):
            cut_wall(mb, R, arch_gap(0, w, w/2, r+.03, zs), -.3, H, .08, .52, (1.0, 1.6), .04); arch_plate(mb, 0, w, H, w/2, r+.02, zs, .02, HS2)
            with put(mb, w/2, 0, 0), tint(mb, HS3): cut_arch(mb, 0, r, zs, L3(15, 13, 9), .52, .26)
            cornice(mb, 0, w, 6.9, ((.12, .16), (.12, .28))); cornice(mb, 0, w, H-.28, ((.12, .14), (.16, .32)), 1.6)
            if C.lod < 2:
                with tint(mb, HS3): [cut_box(mb, i*1.0+.38, i*1.0+.62, -.28, 0, H-.26, .32) for i in range(9)]
            merlons(mb, R, 0, w, -.05, H); [cut_win(mb, R, x, 7.35, .7, 1.2) for x in (2.2, 4.5, 6.8)]
            if rz == 0:
                [wall_banner(mb, R, x, 6.7, 3.4, 1.05, -.62) for x in (.95, 8.05)]; [wall_lamp(mb, R, x, 2.6, -.05) for x in (1.55, 7.45)]
    arch_soffit(mb, 0, r, zs, -D+.02, D-.02, '#B0AA9F', .86, .86)
    for sg in (-1, 1):
        with put(mb, sg*r, D if sg > 0 else -D, 0, -90*sg): cut_wall(mb, R, lambda p, q: [(0, 2*D)], -.3, zs, .04, .50, (.9, 1.4), .03)
    for y in (-1.3, 1.3):
        with put(mb, 0, y, 0), tint(mb, HS3): cut_arch(mb, 0, r-.16, zs, L3(15, 13, 9), .18, .30)
    for i in range(1, L3(12, 12, 6)):                                                             # saracinesca alzata nell'arco
        x = -r+2*r*i/L3(12, 12, 6); t = zs+math.sqrt(max(0, r*r-x*x)); b = 4.75
        if t > b: rod(mb, R, (x, -1.75, b), (x, -1.75, t), .045)
    [rod(mb, R, (-math.sqrt(max(.1, r*r-(z-zs)**2)), -1.75, z), (math.sqrt(max(.1, r*r-(z-zs)**2)), -1.75, z), .04) for z in (4.95, 5.4)]
    log_iron(mb, R, (0, 0, zs+r), (0, 0, zs+r-.6)); lantern(mb, R, 0, 0, zs+r-.62)
    with tint(mb, HS2): cut_box(mb, -w/2, w/2, -D+.1, D-.1, H, .2)
    tufts_at(mb, R, -10.4, -2.7, -3.75, -3.4, 0, L3(22, 10, 3)); tufts_at(mb, R, 2.7, 10.4, -3.75, -3.4, 0, L3(22, 10, 3))
    return mb, [((sg*7.4-3.2, -3.2, -1.6), (sg*7.4+3.2, 3.2, 14.5)) for sg in (-1, 1)]+[((-4.5, -D-.05, -.3), (-r, D+.05, H)), ((r, -D-.05, -.3), (4.5, D+.05, H)), ((-4.5, -D-.05, zs+r*.8), (4.5, D+.05, H+1))]
def guardian_plinth(R):
    """Basamento di uno dei due guardiani della porta (3 x 4,4 m, alto 1,5): vuoto, il lamassu lo mette il livello."""
    mb = MB()
    for x, y, rz, w in face_sides(-1.5, 1.5, -2.2, 2.2):
        with put(mb, x, y, 0, rz):
            with put(mb, 0, -.16, 0): cut_wall(mb, R, lambda p, q: [(-.16, w+.16)], -.4, .40, .05, .40, (.9, 1.5), .035)
            cornice(mb, -.2, w+.2, .40, ((.12, .22),)); cut_wall(mb, R, lambda p, q: [(0, w)], .50, 1.28, .04, .39, (.8, 1.3), .03)
    with tint(mb, HS3):
        for i in range(2):
            for j in range(3): cut_box(mb, lerp(-1.72, 1.72, i/2)+.004, lerp(-1.72, 1.72, (i+1)/2)-.004, lerp(-2.42, 2.42, j/3)+.004, lerp(-2.42, 2.42, (j+1)/3)-.004, 1.50, .24, R.uniform(.94, 1.04), .035)
    tufts_at(mb, R, -1.6, 1.6, -2.75, -2.5, 0, L3(10, 5, 2)); cushions_(mb, R, [(R.uniform(-1.4, 1.4), -2.5, 0, .16) for _ in range(3)]); return mb, [((-1.7, -2.4, -.4), (1.7, 2.4, 1.5))]
def cobbles(seed):
    def go(R):
        """Selciato del viale, 4 x 4 m esatti: cubetti squadrati a file sfalsate, bombati, fughe scure. Le file corrono di traverso alla strada."""
        mb = MB(); V = random.Random(seed); n = 14; d = 4/n
        quad(mb, [(-2, -2, .008), (2, -2, .008), (2, 2, .008), (-2, 2, .008)], PLASTER, .26 if C.lod < 2 else .55)
        for r_ in range(n):
            X_ = [-2.]; x = -2+V.uniform(.18, .40)
            while x < 1.84: X_.append(x); x += V.uniform(.27, .44)
            X_.append(2.); y0, y1 = -2+d*r_, -2+d*(r_+1)
            if C.lod == 2: X_ = X_[::3]+[2.] if r_ % 2 == 0 else []; y1 = y0+2*d
            for a, b in zip(X_, X_[1:]):
                if b-a < .05: continue
                z = .050+V.uniform(-.010, .010); e = V.uniform(.80, 1.10); g = .012 if C.lod < 2 else 0; c = min(.045, (b-a)*.25); u0, v0 = V.uniform(0, .8), V.uniform(0, .8); tx, ty = V.uniform(-.006, .006), V.uniform(-.006, .006)
                O = [(a+g, y0+g), (b-g, y0+g), (b-g, y1-g), (a+g, y1-g)]; I = [(a+g+c, y0+g+c), (b-g-c, y0+g+c), (b-g-c, y1-g-c), (a+g+c, y1-g-c)]; um = lambda P: uv(PLASTER, u0+.2*(P[0]-a)/.4, v0+.2*(P[1]-y0)/d)
                with tint(mb, V.choice(('#8E8F96', '#7F828C', '#9C9A98', '#747985'))):
                    if C.lod == 0: vs = [(*P, .0) for P in O]+[(*P, z-.022) for P in O]+[(P[0], P[1], z+tx*k+ty*q) for P, k, q in zip(I, (-1, 1, 1, -1), (-1, -1, 1, 1))]; mb.add(vs, [(q_*4+i, q_*4+(i+1) % 4, q_*4+4+(i+1) % 4, q_*4+4+i) for q_ in (0, 1) for i in range(4)]+[(8, 9, 10, 11)], [um(P) for P in O+O+I], [.35*e]*4+[.78*e]*4+[1.02*e]*4, smooth=True)
                    else: mb.add([(*P, z) for P in O], [(0, 1, 2, 3)], [um(P) for P in O], [.92*e]*4, smooth=False)
        return mb, []
    return go
def kerb(R):
    """Cordolo tra il viale e il marciapiede, 4 m lungo Y: conci di pietra chiara consunti e canaletta scura."""
    mb = MB(); n = L3(5, 4, 2)
    for i in range(n):
        with tint(mb, R.choice(AST)): cut_box(mb, -.16, .16, lerp(-2, 2, i/n)+.004, lerp(-2, 2, (i+1)/n)-.004, .125+R.uniform(-.006, .006), .2, R.uniform(.9, 1.06), .03)
    with tint(mb, '#5C606C'): cut_box(mb, .16, .42, -2, 2, .062, .1, .8, .02)
    tufts_at(mb, R, -.24, -.16, -1.9, 1.9, .02, L3(5, 2, 1)); return mb, []
def palazzo_end(R):
    """Testata di una fila di palazzi: fianco di conci fino al profilo della mansarda, tre finestre per piano, cantonali e due comignoli. Origine sul giunto, sporge verso +X."""
    mb = MB(); Y = 2.6; w = 2*Y; F = AFL; top = F[-1]
    half = lambda z: Y if z < top else lerp(Y+.12, 1.70, (z-top)/2.5) if z < top+2.5 else max(0, lerp(1.70, .1, (z-top-2.5)/.95))
    with put(mb, .02, -Y, 0, 90):
        cut_wall(mb, R, lambda p, q: [(0, w)], -.6, F[0]-.2, .12, .50, (.9, 1.5), .040); cut_wall(mb, R, lambda p, q: [(Y-half(q), Y+half(q))], F[0], top+3.4, .05, .40, (.7, 1.2))
        P_ = [(Y-half(z), .004, z) for z in (top, top+2.5, top+3.4)]+[(Y+half(z), .004, z) for z in (top+3.4, top+2.5, top)]
        with tint(mb, HS2): mb.add(P_[::-1], [tuple(range(6))], [uv(PLASTER, p[0]/6, (p[2]-top)/4) for p in P_[::-1]], [.5]*6, smooth=False)
        for i, z in enumerate(F[:-1]): cornice(mb, 0, w, z-.24, ((.10, .13), (.07, .20), (.09, .30)) if i == 0 else ((.08, .12), (.09, .20)), 1.8)
        cornice(mb, -.1, w+.1, top-.36, ((.12, .14), (.10, .24), (.14, .36)), 1.8)
        for fl in range(3): [town_win(mb, R, x, F[fl]+.80, .78, town_front('a', fl)[0], R.random() < .6, ABLUE if x != Y else None, ('hood', 'tri', 'hood')[k] if fl == 0 else 'hood' if fl == 1 else 'key') for k, x in enumerate((1.05, Y, w-1.05))]
        town_win(mb, R, Y, top+.75, .66, 1.05, True, None, 'hood', arch=False); [town_win(mb, R, x, 1.12, .84, 1.35, True, None, 'key', wall=.12, grate=True) for x in (1.3, w-1.3)]
        with tint(mb, HS3):
            [cut_box(mb, k*(w-.44), k*(w-.44)+.44, -.17, 0, i*.5+.27, .47) for k in (0, 1) for i in range(-1, 26) if i*.5+.27 < top-.4]
            for sg in (-1, 1):                                                                     # copertina lungo la mansarda
                for za, zb in ((top, top+2.5), (top+2.5, top+3.42)):
                    a, b = Vector((Y+sg*(half(za)+.02), 0, za)), Vector((Y+sg*(half(zb)+.02 if zb < top+3 else .0), 0, zb)); L = (b-a).length; an = math.degrees(math.atan2(b.z-a.z, b.x-a.x))
                    with put(mb, a.x, 0, a.z, 0, 0, -an): cut_box(mb, 0, L, -.20, .30, .10 if sg < 0 else .16, .22, 1., .03)
    for y in (-1.0, 1.0): stack(mb, R, -.45, y, top+2.2, top+4.7, .34, 3)
    tufts_at(mb, R, .1, .4, -Y, Y, 0, L3(12, 5, 2)); return mb, [((0, -Y, -.6), (.12, Y, top+1))]
CITY = {"hold_palazzo_800_arch": palazzo('d'), "hold_palazzo_800_bay": palazzo('e'), "hold_palazzo_800_tall": palazzo('f'), "hold_rampart_300": rampart(3.2), "hold_rampart_300_b": rampart(3.2, 'b'), "hold_rampart_480": rampart(4.8), "hold_rampart_480_b": rampart(4.8, 'b'), "hold_rampart_pier": ramp_pier(3.2), "hold_rampart_pier_480": ramp_pier(4.8),
        "hold_lock_160": lock(1.6), "hold_lock_320": lock(3.2), "hold_canal_mouth": canal_mouth(4.8), "hold_city_wall_800": city_wall, "hold_wall_tower": wall_tower, "hold_city_gate": city_gate, "hold_guardian_plinth": guardian_plinth,
        "hold_rampart_160": low_wall, "hold_rampart_pier_160": ramp_pier(1.6), "hold_stair_block_160": stair_block(1.6), "hold_stair_block_320": stair_block(3.2)}
CITY = {n_: grey(weathered(f_, .4, .7)) for n_, f_ in CITY.items()}; CITY.update(hold_cobbles_400=cobbles(61), hold_cobbles_400_b=cobbles(67), hold_kerb_400=grey(kerb), hold_palazzo_end=grey(weathered(palazzo_end, .35, .7))); CITY["hold_terrace_400_stair"] = weathered(terrace_stair, .55, .8)
