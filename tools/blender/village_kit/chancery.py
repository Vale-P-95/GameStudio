# ---------- Scrivenhold, il cortile del Grande Archivio (concept 195, 200, 202, 205): lampione a lanterna quadrata, lanterne a muro, gru a calcatrice,
# impalcature e scale, casse e balle di carta col sigillo, cippi, stendardi col libro aperto, lastricato a grandi lastre con le righe color ceralacca.
# Tutto col retro a y = 0 (si appoggia al muro) e sporgente verso -Y, origine a terra.
KIRON, KWOOD, KWOOD2, KPAPER, KGOLD, KSTONE = '#43454E', '#7A5236', '#5E3F2A', '#E9DDC0', '#C9A050', '#A9A49A'

def seal(mb, x, z, y, r=.09):
    """Sigillo di ceralacca tondo sul piano rivolto verso -Y."""
    with put(mb, x, y, z, 0, 90), tint(mb, AWAX): lathe(mb, [(r, 0, .7), (r*.96, r*.22, 1.1), (r*.72, r*.24, .8), (r*.58, r*.34, 1.15), (0, r*.36, 1)], PLASTER, n=L3(16, 10, 6))

def hidden_tuft(mb, R, y, z):
    """Un ciuffo dentro il muro o sotto il pavimento: il kit vuole l'erba come prima superficie (Godot non legge i colori dei vertici sulla prima)."""
    tufts_at(mb, R, 0, 0, y, y, z, 1)

def lantern_box(mb, R, a0, a1, h, roof=AROOF):
    """Lanterna quadrata: vetri accesi rastremati, montanti di ferro, archetti in cima, tetto a padiglione d'ardesia con gronda e guglia. Base a z = 0."""
    with tint(mb, KIRON):
        cut_box(mb, -a0-.035, a0+.035, -a0-.035, a0+.035, .0, .05)
        cut_box(mb, -a1-.045, a1+.045, -a1-.045, a1+.045, h+.05, .05)
    for q in range(4):
        with put(mb, 0, 0, 0, 90*q):
            with tint(mb, '#FFC45C'), fired(True): mb.add([(-a0, -a0, 0), (a0, -a0, 0), (a1, -a1, h), (-a1, -a1, h)], [(0, 1, 2, 3)], [uv(LITC, *z) for z in ((.35, .35), (.65, .35), (.6, .6), (.4, .6))], [1., 1., 1.12, 1.12], smooth=False)
            rod(mb, R, (-a0, -a0, 0), (-a1, -a1, h), .018); rod(mb, R, (-a0, -a0, .005), (a0, -a0, .005), .015); rod(mb, R, (-a1, -a1, h), (a1, -a1, h), .018)
            if C.lod < 2:
                rod(mb, R, (0, -a0-.006, 0), (0, -a1-.006, h), .007)
                for s_ in (-1, 1):                                                                 # archetto gotico in testa a ogni vetro
                    pts = [(s_*a1, -a1-.008, h*.70), (s_*a1*.72, -a1*.99-.008, h*.86), (s_*a1*.40, -a1-.008, h*.95), (s_*.008, -a1-.008, h*.99)]
                    [rod(mb, R, p, q_, .007) for p, q_ in zip(pts, pts[1:])]
    e = a1+.10; t = .045; H = a1*1.25
    with tint(mb, roof):
        for q in range(4):
            with put(mb, 0, 0, h+.05, 90*q):
                mb.add([(-e, -e, 0), (e, -e, 0), (t*1.6, -t*1.6, H*.62), (-t*1.6, -t*1.6, H*.62)], [(0, 1, 2, 3)], [uv(PLASTER, *z) for z in ((0, 0), (1, 0), (.6, .6), (.4, .6))], [.8, .8, 1.15, 1.15], smooth=False)
                mb.add([(-e, -e, -.02), (e, -e, -.02), (e, -e, 0), (-e, -e, 0)], [(0, 1, 2, 3)], [uv(PLASTER, *z) for z in ((0, 0), (1, 0), (1, .1), (0, .1))], [.6]*4, smooth=False)
                mb.add([(-t*1.6, -t*1.6, H*.62), (t*1.6, -t*1.6, H*.62), (t, -t, H), (-t, -t, H)], [(0, 1, 2, 3)], [uv(PLASTER, *z) for z in ((0, 0), (1, 0), (.7, 1), (.3, 1))], [1.]*4, smooth=False)
    with put(mb, 0, 0, h+.05+H), tint(mb, KIRON): lathe(mb, [(.05, -.01, .8), (.065, .03, 1), (.02, .07, 1), (.035, .11, 1.1), (.008, .15, 1), (0, .28, 1.1)], IRON, n=L3(10, 7, 4))

def lamp_200(R):
    """Lampione della tavola 200: plinto di pietra a due gradi col sigillo, fusto di ghisa scanalato con collare, anello e catena, lanterna quadrata. 3,9 m."""
    mb = MB()
    with tint(mb, KSTONE):
        worn_slab(mb, R, -.34, .34, -.34, .34, .14, .24); cut_box(mb, -.25, .25, -.25, .25, .34, .20); cut_box(mb, -.19, .19, -.19, .19, .66, .32, .95); cut_box(mb, -.215, .215, -.215, .215, .73, .07, 1.05)
    seal(mb, 0, .50, -.192, .062)
    with tint(mb, KIRON):
        lathe(mb, [(.165, .72, .7), (.17, .80, 1.1), (.12, .84, .8), (.135, .93, 1.1), (.095, 1.00, .8), (.085, 1.10, 1), (.072, 1.75, 1), (.10, 1.80, 1.15), (.07, 1.86, .8), (.055, 2.45, 1), (.048, 2.62, .9), (.085, 2.68, 1.15), (.05, 2.74, .9), (.05, 2.80, 1), (.15, 2.90, 1.1), (.04, 2.93, .8)], IRON, n=L3(16, 9, 5))
    if C.lod < 2:
        for k in range(L3(8, 6, 0)):                                                                # scanalature
            a = 2*math.pi*k/L3(8, 6, 1); rod(mb, R, (math.cos(a)*.082, math.sin(a)*.082, 1.10), (math.cos(a)*.066, math.sin(a)*.066, 1.73), .010)
        cord(mb, [Vector((.10+.03*math.cos(t), 0, 1.74+.055*math.sin(t))) for t in (math.pi*q/5 for q in range(11))], .012, KIRON)
        cord(mb, sag(Vector((.12, -.02, 1.70)), Vector((.20, -.12, .76)), .08), .013, KIRON)
    for q in range(4):                                                                              # mensole a ricciolo sotto la lanterna
        with put(mb, 0, 0, 0, 90*q+45):
            pts = [(.05, 0, 2.66), (.14, 0, 2.72), (.20, 0, 2.82), (.19, 0, 2.90)]; [rod(mb, R, a, b, .012) for a, b in zip(pts, pts[1:])]
    with put(mb, 0, 0, 2.93): lantern_box(mb, R, .14, .215, .46)
    return mb, [((-.30, -.30, -.1), (.30, .30, 3.0))]

def wall_lantern_200(R):
    """Lanterna a muro della tavola 200: piastra, braccio di ferro battuto col ricciolo, catena corta e lanterna quadrata. Origine sul muro, all'altezza del braccio."""
    mb = MB()
    with tint(mb, KIRON):
        cut_box(mb, -.07, .07, -.035, .0, .16, .52)
        [rod(mb, R, a, b, .022) for a, b in zip([(0, -.03, .06), (0, -.30, .09), (0, -.52, .08), (0, -.60, .02)], [(0, -.30, .09), (0, -.52, .08), (0, -.60, .02), (0, -.56, -.03)])]
        arc = [(0, -.03, -.30), (0, -.20, -.26), (0, -.34, -.12), (0, -.40, .06)]; [rod(mb, R, a, b, .016) for a, b in zip(arc, arc[1:])]
        if C.lod < 2: cord(mb, [Vector((0, -.17-.07*math.cos(t)*(1-t/9), -.07+.07*math.sin(t)*(1-t/9))) for t in (math.pi*q/5 for q in range(14))], .010, KIRON)
    rod(mb, R, (0, -.46, .08), (0, -.46, -.06), .010)
    with put(mb, 0, -.46, -.55): lantern_box(mb, R, .095, .14, .30)
    return mb, []

def bollard_seal(R):
    """Cippo di pietra della tavola 205: zoccolo, corpo rastremato a spalle smussate, testa tonda, sigillo sul fronte e sul retro."""
    mb = MB()
    with tint(mb, KSTONE):
        worn_slab(mb, R, -.36, .36, -.28, .28, .12, .22)
        lathe(mb, [(.36, .12, .75), (.34, .20, 1), (.30, .62, 1.05), (.28, .66, .8), (.26, .74, 1.1), (.17, .82, 1.05), (0, .85, 1)], PLASTER, n=4 if C.lod else 8, inner=False)
    for s_ in (1, -1):
        with put(mb, 0, 0, 0, 0 if s_ > 0 else 180): seal(mb, 0, .46, -.30, .085)
        if C.lod == 0:
            with put(mb, 0, 0, 0, 0 if s_ > 0 else 180), tint(mb, AWAX): plank(mb, R, (0, -.318, .30), (.045, .012, .22), long=2, bev=.002)
    return mb, [((-.36, -.28, -.1), (.36, .28, .85))]

def bollard_iron(R):
    """Paletto di ghisa nera con pomo."""
    mb = MB()
    with tint(mb, KIRON): lathe(mb, [(.19, -.1, .7), (.19, .07, 1.1), (.12, .11, .8), (.105, .62, 1), (.14, .66, 1.15), (.10, .70, .8), (.10, .80, 1), (.135, .86, 1.15), (.11, .93, 1), (0, .97, 1.1)], IRON, n=L3(16, 9, 6))
    return mb, [((-.19, -.19, -.1), (.19, .19, .97))]

def bale(mb, R, x, y, z, w=.55, d=.42, h=.26, rz=0, ribbon=True):
    """Risma legata: fogli sfalsati, nastro rosso in croce e sigillo."""
    n = L3(9, 5, 2)
    with put(mb, x, y, z, rz):
        for i in range(n):
            with tint(mb, R.choice((KPAPER, '#E2D3B2', '#F1E7CF'))):
                j = R.uniform(-.018, .018); k = R.uniform(-.018, .018)
                cut_box(mb, -w/2+j, w/2+j, -d/2+k, d/2+k, h*(i+1)/n, h/n*.93, R.uniform(.9, 1.05), .006)
        if ribbon:
            with tint(mb, AWAX):
                cut_box(mb, -.030, .030, -d/2-.026, d/2+.026, h+.008, .016, 1, .003); cut_box(mb, -w/2-.026, w/2+.026, -.030, .030, h+.012, .016, 1, .003)
                for s_ in (-1, 1): plank(mb, R, (0, s_*(d/2+.022), h/2), (.055, .008, h), long=2, bev=.001); plank(mb, R, (s_*(w/2+.022), 0, h/2), (.008, .055, h), long=2, bev=.001)
            if C.lod < 2:
                with put(mb, 0, 0, h+.02), tint(mb, AWAX): lathe(mb, [(.055, 0, .8), (.052, .016, 1.15), (.03, .018, .9), (0, .026, 1)], PLASTER, n=L3(12, 8, 6))

def scroll(mb, R, x, y, z, L=.6, r=.07, rz=0):
    """Rotolo coricato con nastro e testine."""
    with put(mb, x, y, z+r, rz, 0, 90):
        with tint(mb, KPAPER): lathe(mb, [(0, -L/2, .6), (r*.45, -L/2+.012, .8), (r*.55, -L/2, .7), (r, -L/2+.004, 1.05), (r, L/2-.004, 1.05), (r*.55, L/2, .7), (r*.45, L/2-.012, .8), (0, L/2, .6)], PLASTER, n=L3(14, 9, 6))
        with tint(mb, AWAX): lathe(mb, [(r*1.04, -.035, .9), (r*1.08, 0, 1.1), (r*1.04, .035, .9)], PLASTER, n=L3(14, 9, 6))

def crate_205(mb, R, x, y, z, s=.7, h=.55, rz=0, open_=False):
    """Cassa dell'Archivio: assi, telaio, traversa in diagonale, cantonali di ferro."""
    with put(mb, x, y, z, rz):
        with tint(mb, KWOOD2): quad(mb, [(-s/2, -s/2, h*(.55 if open_ else 1)), (s/2, -s/2, h*(.55 if open_ else 1)), (s/2, s/2, h*(.55 if open_ else 1)), (-s/2, s/2, h*(.55 if open_ else 1))], DARK, 1.)
        for q in range(4):
            with put(mb, 0, 0, 0, 90*q):
                with tint(mb, KWOOD):
                    for i in range(L3(4, 3, 1)): n = L3(4, 3, 1); plank(mb, R, (0, -s/2+.015, h*(i+.5)/n), (s-.02, .026, h/n-.008), long=0, bev=.006)
                with tint(mb, KWOOD2):
                    for zz in (.035, h-.035): plank(mb, R, (0, -s/2-.008, zz), (s+.02, .03, .07), long=0)
                    for xx in (-s/2+.035, s/2-.035): plank(mb, R, (xx, -s/2-.008, h/2), (.07, .03, h), long=2)
                    a = math.atan2(h-.14, s-.14); plank(mb, R, (0, -s/2-.006, h/2), (math.hypot(s-.14, h-.14), .022, .06), Matrix.Rotation(-a, 4, 'Y'), bev=.006)
                if C.lod < 2:
                    with tint(mb, KIRON):
                        for zz in (.06, h-.06):
                            for xx in (-1, 1): cut_box(mb, *sorted((xx*s/2, xx*(s/2-.10))), -s/2-.030, -s/2-.022, zz+.045, .09, 1, .004)
        if not open_:
            with tint(mb, KWOOD):
                for i in range(L3(5, 3, 1)): n = L3(5, 3, 1); plank(mb, R, (-s/2+s*(i+.5)/n, 0, h+.012), (s/n-.008, s, .03), long=1, bev=.006)
    if C.lod == 0 and not rz: seal(mb, x, z+h*.55, y-s/2-.02, .07)

def drape(mb, R, x, y, z, w, d, h, col='#B7AC94'):
    """Telone buttato su un carico: pieghe che scendono fino a terra sui lati."""
    sd = R.uniform(0, 9)
    def f(u, v):
        a, b = (u-.5)*2, (v-.5)*2; m = max(abs(a), abs(b)); k = max(0, m-.62)/.38
        fold = .035*math.sin(u*17+sd)*math.sin(v*13+sd*2)+.05*math.sin((u+v)*23+sd)*k
        return Vector((x+a*w/2*(1+.10*k)+fold*k, y+b*d/2*(1+.10*k), z+h*(1-k**1.6*.88)+fold*(.5+k)-(1-m*m)*.03))
    with tint(mb, col): sheet(mb, f, L3(22, 12, 5), L3(18, 10, 4), PLASTER, lambda u, v: .84+.16*math.sin(u*15+v*9+sd))

def chest_205(mb, R, x, y, z, w=.85, d=.5, h=.45, rz=0):
    """Baule col coperchio bombato, bande di ferro e lucchetto."""
    with put(mb, x, y, z, rz):
        with tint(mb, KWOOD2):
            cut_box(mb, -w/2, w/2, -d/2, d/2, h, h, 1, .02)
            m = L3(8, 5, 3)
            for i in range(m):
                a0, a1 = math.pi*i/m, math.pi*(i+1)/m
                quad(mb, [(-w/2, -d/2*math.cos(a0), h+math.sin(a0)*d*.32), (w/2, -d/2*math.cos(a0), h+math.sin(a0)*d*.32), (w/2, -d/2*math.cos(a1), h+math.sin(a1)*d*.32), (-w/2, -d/2*math.cos(a1), h+math.sin(a1)*d*.32)], PLASTER, .8+.3*math.sin(a0))
        with tint(mb, KIRON):
            for xx in (-w*.34, 0, w*.34):
                pts = [(xx, -d/2-.012, 0), (xx, -d/2-.012, h)]+[(xx, -(d/2+.012)*math.cos(math.pi*i/8), h+math.sin(math.pi*i/8)*(d*.32+.012)) for i in range(1, 9)]+[(xx, d/2+.012, 0)]
                [rod(mb, R, a, b, .022) for a, b in zip(pts, pts[1:])]
        with tint(mb, KGOLD): cut_box(mb, -.06, .06, -d/2-.045, -d/2-.012, h+.02, .13, 1, .006)

def ladder_run(mb, R, a, b, w=.46):
    """Scala a pioli tra due punti: montanti e pioli."""
    a, b = Vector(a), Vector(b); n = max(3, int((b-a).length/.30))
    with tint(mb, KWOOD):
        for s_ in (-1, 1): log(mb, R, a+Vector((s_*w/2, 0, 0)), b+Vector((s_*w/2, 0, 0)), .042, .036, wob=.06)
        for i in range(1, L3(n, n, n//2)):
            p = a.lerp(b, i/L3(n, n, n//2)); log(mb, R, p+Vector((-w/2, 0, 0)), p+Vector((w/2, 0, 0)), .022, .022, wob=.05, seg=1)

def archive_ladder(R):
    """Scala lunga appoggiata al muro (5,6 m), con gancio di ferro in cima e risme al piede."""
    mb = MB(); ladder_run(mb, R, (0, -1.55, 0), (0, -.12, 5.4), .52)
    with tint(mb, KIRON): [rod(mb, R, (s_*.26, -.13, 5.38), (s_*.26, .02, 5.30), .014) for s_ in (-1, 1)]
    bale(mb, R, .75, -.45, 0, rz=12); bale(mb, R, .78, -.47, .29, .46, .36, .2, -8)
    return mb, [((-.34, -1.6, -.1), (.34, 0, 2.4)), ((.45, -.72, -.1), (1.08, -.2, .5))]

def scaffold(kind):
    def go(R):
        """Impalcatura di legno contro il muro: montanti, saette, mensole, tavolati con ringhiera, scale, casse e risme. 'a' due piani (4,6 m), 'b' un piano (3 m)."""
        mb = MB(); W = 3.4; D = 1.35; decks = (2.45, 4.55) if kind == 'a' else (3.0,)
        top = decks[-1]+1.0
        with tint(mb, KWOOD2):
            for x in (-W/2, 0, W/2):
                if x or kind == 'a': log(mb, R, (x, -D, -.2), (x, -D, top), .085, .07, wob=.05)
                log(mb, R, (x, -.09, -.2), (x, -.09, top-.35), .07, .06, wob=.05)
            for zd in decks:
                for x in (-W/2, 0, W/2):
                    log(mb, R, (x, -.02, zd-.14), (x, -D-.14, zd-.14), .06, wob=.05); log(mb, R, (x, -.09, zd-.95), (x, -D*.78, zd-.18), .048, wob=.05)
                log(mb, R, (-W/2-.12, -D, zd-.09), (W/2+.12, -D, zd-.09), .055, wob=.05)
            if kind == 'a': log(mb, R, (-W/2, -D, .25), (0, -D, decks[0]-.3), .042); log(mb, R, (W/2, -D, decks[0]+.2), (0, -D, decks[1]-.3), .042)
        way_up, hatch = (-1.55, -.85), (.88, 1.52, -.86)                                          # varco nella ringhiera davanti alla scala; botola del secondo piano (x, x, y da cui parte)
        for k, zd in enumerate(decks):
            m = L3(6, 4, 2)
            with tint(mb, KWOOD):
                for i in range(m):
                    deck_y = -D-.12+(D+.10)*(i+.5)/m; c_, w_ = R.uniform(-.03, .03), W+.22+R.uniform(-.06, .08)
                    runs = ((c_-w_/2, c_+w_/2),) if k == 0 or deck_y < hatch[2] else ((c_-w_/2, hatch[0]), (hatch[1], c_+w_/2))
                    for x0, x1 in runs: plank(mb, R, ((x0+x1)/2, deck_y, zd-.03), (x1-x0, (D+.10)/m-.012, .06), long=0)
            rail(mb, R, (-W/2 if k else way_up[1], -D, zd), (W/2, -D, zd), .92)
            for s_ in (-1, 1): rail(mb, R, (s_*W/2, -D, zd), (s_*W/2, -.12, zd), .92)
        ladder_run(mb, R, (-1.2, -D-.95, 0), (-1.2, -D-.05, decks[0]+.55))
        if kind == 'a': ladder_run(mb, R, (1.2, -D+.55, decks[0]), (1.2, -.14, decks[1]+.70), .40)
        for k, zd in enumerate(decks):
            x = -.10 if k == 0 else -.9
            crate_205(mb, R, x, -.52, zd, .62, .46); bale(mb, R, x, -.52, zd+.50, .46, .36, .22, 9)
            bale(mb, R, x+.78, -.45, zd, rz=-7); bale(mb, R, x+.80, -.44, zd+.29, .5, .4, .2, 11); scroll(mb, R, x-.55, -.75, zd, .55, .065, 70); scroll(mb, R, x-.62, -.58, zd, .48, .06, 62)
        with tint(mb, ROPE):
            cord(mb, [Vector((W/2+.02, -D, top-.05)), Vector((W/2+.02, -D-.25, decks[0])), Vector((W/2+.02, -D-.28, 1.2))], .018)
        sack_x = W/2+.02
        with put(mb, sack_x, -D-.28, .78), tint(mb, '#B7A683'): lathe(mb, [(0, 0, .7), (.17, .05, .9), (.20, .22, 1), (.12, .38, .9), (.045, .44, .8), (.08, .50, 1)], PLASTER, n=L3(12, 8, 5))
        crate_205(mb, R, .75, -.62, 0, .72, .56); crate_205(mb, R, .72, -.62, .60, .52, .42); bale(mb, R, 1.55, -.55, 0, rz=18); bale(mb, R, 1.56, -.53, .29, .48, .38, .22, -6); bale(mb, R, -.25, -.45, 0, .6, .45, .3, -4)
        boxes = [((-W/2-.1, -D-.1, -.2), (W/2+.1, 0, 1.2)), ((-1.8, -1.47, decks[0]-.2), (1.8, 0, decks[0]))]
        if kind == 'a': z1 = decks[1]; boxes += [((-1.8, -1.47, z1-.2), (hatch[0], 0, z1)), ((hatch[1], -1.47, z1-.2), (1.8, 0, z1)), ((hatch[0], -1.47, z1-.2), (hatch[1], hatch[2], z1))]
        for k, zd in enumerate(decks): boxes += [((-W/2 if k else way_up[1], -D-.06, zd), (W/2, -D+.06, zd+.92))]+[((s_*W/2-.06, -D, zd), (s_*W/2+.06, 0, zd+.92)) for s_ in (-1, 1)]
        return mb, boxes
    return go

def timber_frame(R):
    """Castello di travi del cantiere accanto al portale (tavola 205): quattro montanti alti 11 m, tre impalcati, croci di Sant'Andrea, scala e paranco."""
    mb = MB(); a = 1.25; D = 2.0; H = 11.0
    with tint(mb, KWOOD2):
        for x in (-a, a):
            for y in (-D, -.18): log(mb, R, (x, y, -.3), (x, y, H), .13, .11, wob=.04)
        for z in (3.4, 6.8, 10.1):
            for y in (-D, -.18): log(mb, R, (-a-.3, y, z), (a+.3, y, z), .09, wob=.04)
            for x in (-a, a): log(mb, R, (x, -D-.3, z-.16), (x, .0, z-.16), .08, wob=.04)
        for z0, z1 in ((0, 3.3), (3.5, 6.7), (6.9, 10.0)):
            for x in (-a, a): log(mb, R, (x, -D, z0), (x, -.18, z1), .05); log(mb, R, (x, -.18, z0), (x, -D, z1), .05)
        log(mb, R, (-a-1.3, -D*.5, H+.05), (a+.4, -D*.5, H+.05), .12, wob=.03); [log(mb, R, (x, -D, H-.15), (x, -.18, H-.15), .09) for x in (-a, a)]
        log(mb, R, (-a-1.15, -D*.5, H), (-a, -D*.5, H-1.4), .075)
    for z in (3.5, 6.9, 10.2):
        with tint(mb, KWOOD):
            for i in range(L3(7, 5, 2)):
                n = L3(7, 5, 2); y = -D-.05+(D-.1)*(i+.5)/n
                for x0, x1 in ((-a-.25, -.90), (-.20, a+.25)) if z == 6.9 and y > -1.36 else ((-a-.25, a+.25),): plank(mb, R, ((x0+x1)/2, y, z), (x1-x0, (D-.1)/n-.012, .07), long=0)      # botola per la seconda scala
        for x0, x1 in ((-a, .18), (.92, a)) if z == 3.5 else ((-a, a),): rail(mb, R, (x0, -D, z+.03), (x1, -D, z+.03), .95)                                   # varco davanti alla prima
    ladder_run(mb, R, (.55, -D-.55, 0), (.55, -D-.02, 4.4)); ladder_run(mb, R, (-.55, -D+.6, 3.55), (-.55, -.35, 7.8), .42)
    with put(mb, -a-1.15, -D*.5, H-.35), tint(mb, KWOOD): wheel(mb, R, .26, .09)
    cord(mb, [Vector((-a-1.4, -D*.5, H-.35)), Vector((-a-1.4, -D*.5, 4.1))], .022, ROPE)
    with tint(mb, KIRON): [rod(mb, R, p, q, .025) for p, q in (((-a-1.4, -D*.5, 4.1), (-a-1.4, -D*.5, 3.9)), ((-a-1.4, -D*.5, 3.9), (-a-1.3, -D*.5, 3.82)), ((-a-1.3, -D*.5, 3.82), (-a-1.23, -D*.5, 3.95)))]
    crate_205(mb, R, .10, -.46, 3.54, .7, .55); bale(mb, R, .95, -.48, 3.54, rz=14); bale(mb, R, .85, -1.25, 6.94, rz=-9); crate_205(mb, R, .85, -.62, 6.94, .55, .45)
    crate_205(mb, R, -.35, -1.05, 0, .9, .7); crate_205(mb, R, -.3, -1.02, .74, .6, .46); bale(mb, R, .65, -.8, 0, rz=8)
    return mb, [((x-.14, y-.14, -.3), (x+.14, y+.14, 3.4)) for x in (-a, a) for y in (-D, -.18)]+[((-.85, -1.55, -.3), (.2, -.55, 1.2)),
        ((-1.5, -2.1, 3.34), (1.5, -.1, 3.54)), ((-1.5, -2.1, 6.74), (-.9, -.1, 6.94)), ((-.2, -2.1, 6.74), (1.5, -.1, 6.94)), ((-.9, -2.1, 6.74), (-.2, -1.36, 6.94)),
        ((-a, -D-.06, 3.54), (.18, -D+.06, 4.48)), ((.92, -D-.06, 3.54), (a, -D+.06, 4.48)), ((-a, -D-.06, 6.94), (a, -D+.06, 7.88))]

def archive_crane(R):
    """Gru dell'Archivio (tavola 205): basamento di conci col tavolato, ritto a cavalletto, braccio inclinato con tiranti e carrucole, argano con ruota a pioli, cassa di rotoli appesa a tre catene."""
    mb = MB(); X, D, zb = 2.0, 2.6, .72
    with tint(mb, KSTONE):
        for x, y, rz, wl in face_sides(-X, X, -D, 0):
            with put(mb, x, y, 0, rz):
                for r_, (a, b) in enumerate(((-.2, .28), (.28, .60))):
                    n = max(2, round(wl/.8))
                    for i in range(n): cut_box(mb, wl*i/n+.006, wl*(i+1)/n-.006, -.04-R.uniform(0, .02), .14, b, b-a-.012, R.uniform(.86, 1.06))
    with tint(mb, KWOOD):
        for i in range(L3(10, 7, 3)): n = L3(10, 7, 3); plank(mb, R, (0, -D+D*(i+.5)/n, zb-.06), (2*X+.12, D/n-.014, .13), long=0)
    seal(mb, -1.2, .36, -D-.07, .11); seal(mb, 1.2, .36, -D-.07, .11)
    mx, my, H = .75, -1.05, 5.6                                                                      # ritto a cavalletto
    with tint(mb, KWOOD2):
        for y in (my-.42, my+.42):
            log(mb, R, (mx, y, zb), (mx, y, H), .15, .12, wob=.03); log(mb, R, (mx+1.05, y, zb), (mx+.08, y, H-1.0), .11, .10, wob=.04)
            log(mb, R, (mx-.75, y, zb), (mx-.05, y, 2.3), .075)
        for z in (2.35, 4.2, H-.08): log(mb, R, (mx, my-.62, z), (mx, my+.62, z), .09, wob=.03)
        tip = Vector((mx-3.5, my, 7.15)); foot = Vector((mx-.05, my, 2.45))                                # braccio
        for y in (-.17, .17): log(mb, R, foot+Vector((0, y, 0)), tip+Vector((0, y*.5, 0)), .10, .075, wob=.02)
        for t in (.25, .55, .85): p = foot.lerp(tip, t); log(mb, R, p+Vector((0, -.22, 0)), p+Vector((0, .22, 0)), .045)
    with tint(mb, KIRON):
        for z in (1.0, 2.35, 4.2, H-.08):
            for y in (my-.42, my+.42): cut_box(mb, mx-.17, mx+.17, y-.17, y+.17, z+.08, .16, 1, .012)
        for p in (tip, foot): rod(mb, R, p+Vector((0, -.34, 0)), p+Vector((0, .34, 0)), .045)
    for y in (-.12, .12):                                                                            # tiranti e fune
        cord(mb, [Vector((mx, my+y, H)), tip+Vector((0, y, .06))], .022, ROPE); cord(mb, [Vector((mx, my+y, H)), Vector((mx+1.6, my+y*4, zb+.1))], .022, ROPE)
    for p, r in ((tip+Vector((0, 0, -.12)), .24), (Vector((mx, my, H-.42)), .28)):
        with put(mb, p.x, p.y, p.z), tint(mb, KWOOD2): wheel(mb, R, r, .10)
    drum_z = zb+.85
    with tint(mb, KWOOD):
        with put(mb, mx, my, drum_z, 0, 90): lathe(mb, [(0, -.42, .7), (.24, -.42, .8), (.20, -.36, 1), (.20, .36, 1), (.24, .42, .8), (0, .42, .7)], WOODS[1], n=L3(16, 10, 7))
    with put(mb, mx, my-.68, drum_z), tint(mb, KWOOD2): wheel(mb, R, .80, .12)
    for i in range(L3(9, 6, 0)): y = my-.34+.085*i; cord(mb, [Vector((mx+.215*math.cos(t), y+t*.0135, drum_z+.215*math.sin(t))) for t in (math.pi*q/4 for q in range(9))], .018, ROPE)
    cord(mb, [Vector((mx-.05, my, drum_z+.22)), Vector((mx-.14, my, H-.45)), tip+Vector((.05, 0, .10))], .024, ROPE)
    hook = Vector((tip.x, my, 3.95)); cord(mb, [tip+Vector((-.24, 0, -.12)), hook], .026, ROPE)
    with put(mb, hook.x, hook.y, hook.z+.10), tint(mb, KWOOD2): wheel(mb, R, .15, .08)
    cz = 2.45
    with tint(mb, KIRON):
        rod(mb, R, hook+Vector((0, 0, -.05)), hook+Vector((0, 0, -.22)), .03)
        for cx_, cy_ in ((-.44, -.44), (.44, -.44), (.44, .44), (-.44, .44)):
            a = hook+Vector((0, 0, -.22)); b = Vector((tip.x+cx_, my+cy_, cz+.60)); n = L3(14, 7, 3)
            for i in range(n):
                p, q = a.lerp(b, i/n), a.lerp(b, (i+.85)/n); rod(mb, R, p, q, .022 if i % 2 else .015)
    crate_205(mb, R, tip.x, my, cz, .95, .60, 0, open_=True)
    for i in range(5): scroll(mb, R, tip.x-.26+.13*i, my+R.uniform(-.1, .1), cz+.36+.05*(i % 2), .80, .07, 90+R.uniform(-14, 14))
    crate_205(mb, R, 1.35, -1.95, zb, .72, .56); crate_205(mb, R, -.6, -.55, zb, .80, .60); crate_205(mb, R, -.55, -.55, zb+.64, .55, .42); chest_205(mb, R, 1.5, -.45, zb, rz=8)
    for x, y, z, r in ((-1.45, -1.85, zb, -8), (-1.42, -1.86, zb+.29, 14), (-1.5, -1.1, zb, 5)): bale(mb, R, x, y, z, rz=r)
    drape(mb, R, -1.15, -D-.75, 0, 1.35, .95, .62); crate_205(mb, R, -1.15, -D-.75, 0, .8, .5)
    with put(mb, X+.42, -.5, 0): barrel(mb, R, .32, .82)
    with put(mb, X+.45, -1.25, 0): barrel(mb, R, .28, .70)
    for i, z in enumerate((.48, .24)):
        with tint(mb, KSTONE): cut_box(mb, -.5, .5, -D-.36*(i+1), -D-.36*i+.02, z, z+.1)
    return mb, [((-X, -D, -.2), (X, 0, zb)), ((mx-.2, my-.55, zb), (mx+1.1, my+.55, 3.0)), ((-.5, -D-.72, -.2), (.5, -D, .26)), ((X+.1, -1.55, -.2), (X+.75, -.2, .8))]

def bales_cluster(kind):
    def go(R):
        """Carico lasciato al muro: 'a' casse e risme, 'b' baule, risme e rotoli, 'c' carico sotto il telone."""
        mb = MB()
        if kind == 'a':
            crate_205(mb, R, -.45, -.50, 0, .78, .60); bale(mb, R, -.45, -.50, .65, rz=9); bale(mb, R, -.43, -.48, .94, .46, .36, .2, -11)
            for x, y, z, r in ((.35, -.45, 0, -6), (.37, -.44, .29, 12), (.34, -.46, .58, -3), (.95, -.62, 0, 24), (.96, -.60, .27, 4), (.15, -.98, 0, 31)): bale(mb, R, x, y, z, .52, .40, .24, r)
            scroll(mb, R, -.55, -1.05, 0, .72, .08, 18); scroll(mb, R, -.45, -1.22, 0, .60, .07, 34)
        elif kind == 'b':
            chest_205(mb, R, -.55, -.42, 0, .95, .55, .48, 4); crate_205(mb, R, .45, -.55, 0, .66, .52)
            bale(mb, R, .45, -.55, .57, .50, .40, .22, -14)
            for i in range(4): bale(mb, R, -.85+.05*(i % 2), -1.05, .25*i, .50, .38, .23, R.uniform(-10, 10))
            for x, y, z in ((1.05, -.35, 0), (1.20, -.45, 0), (1.12, -.40, .13)):
                with put(mb, x, y, z, 0, -12):
                    with tint(mb, KPAPER): lathe(mb, [(.06, 0, .8), (.06, .82, 1.05), (.03, .83, .6), (0, .83, .6)], PLASTER, n=L3(12, 8, 6))
                    with tint(mb, AWAX): lathe(mb, [(.064, .30, 1), (.064, .37, 1)], PLASTER, n=L3(12, 8, 6))
        else:
            crate_205(mb, R, -.3, -.65, 0, .85, .55); crate_205(mb, R, .55, -.55, 0, .62, .44)
            drape(mb, R, .05, -.62, 0, 1.75, 1.0, .68); bale(mb, R, -1.15, -.45, 0, rz=16); scroll(mb, R, .9, -1.12, 0, .66, .075, -24)
        return mb, [((-.95, -.95, -.1), (.85, -.1, .9))]
    return go

def open_book(mb, R, z, y, s):
    """Libro aperto in rilievo, rivolto verso -Y: due pagine incurvate, dorso, righe."""
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((sg*s*(.04+.96*u), y-s*.10*math.sin(math.pi*u)*.9-.012, z+s*(-.62+1.24*v)+s*.16*math.sin(math.pi*u*.8)-s*.10*u))
        with tint(mb, KPAPER): sheet(mb, f, L3(8, 5, 2), 2, PLASTER, lambda u, v: .9+.16*math.sin(math.pi*u), flip=sg < 0)
        with tint(mb, KGOLD):
            pts = [f(i/6, 0) for i in range(7)]+[f(1, 1)]+[f(i/6, 1) for i in range(5, -1, -1)]
            [rod(mb, R, p+Vector((0, -.012, 0)), q+Vector((0, -.012, 0)), s*.035) for p, q in zip(pts, pts[1:])]
            if C.lod < 2:
                for k in (.28, .50, .72): [rod(mb, R, f(i/5, k)+Vector((0, -.008, 0)), f((i+1)/5, k)+Vector((0, -.008, 0)), s*.016) for i in range(1, 4)]
    with tint(mb, KGOLD): rod(mb, R, (0, y-.03, z-s*.62), (0, y-.03, z+s*.62), s*.04)

def archive_medallion(R):
    """Medaglione dell'Archivio sul portale: disco di ceralacca con doppia ghiera dorata e libro aperto, raggio 1,05 m. Origine al centro, sul muro."""
    mb = MB(); r = 1.05
    with put(mb, 0, 0, 0, 0, 90):
        with tint(mb, AWAX): lathe(mb, [(r, 0, .7), (r*.98, .12, 1.05), (r*.80, .14, .8), (r*.76, .10, .9), (0, .11, 1)], PLASTER, n=L3(48, 24, 12))
        with tint(mb, KGOLD): lathe(mb, [(r*1.02, .09, .8), (r*.98, .17, 1.1), (r*.92, .12, .8)], PLASTER, n=L3(48, 24, 12)); lathe(mb, [(r*.80, .12, .8), (r*.76, .16, 1.1), (r*.72, .10, .8)], PLASTER, n=L3(48, 24, 12))
    open_book(mb, R, 0, -.15, r*.54)
    return mb, []

def archive_banner(R):
    """Stendardo lungo dell'Archivio: drappo di ceralacca a coda di rondine, bordo dorato, libro aperto, asta di ferro su due mensole. Origine sull'asta, al muro."""
    mb = MB(); w, h = 1.25, 4.2; y = -.34
    with tint(mb, KIRON):
        rod(mb, R, (-w/2-.22, y, .04), (w/2+.22, y, .04), .032)
        for s_ in (-1, 1):
            rod(mb, R, (s_*(w/2+.10), .0, .04), (s_*(w/2+.10), y, .04), .026); rod(mb, R, (s_*(w/2+.10), .0, -.34), (s_*(w/2+.10), y*.85, .02), .018)
            with put(mb, s_*(w/2+.25), y, .04): lathe(mb, [(0, -.06, .8), (.06, 0, 1.1), (0, .07, 1)], IRON, n=L3(10, 7, 5))
    def f(u, v):
        hem = .34*(1-abs(2*u-1)) if v > .999 else 0
        return Vector((w*(u-.5)*(1-.03*math.sin(math.pi*v)), y+.07*math.sin(u*7.5+v*3)*v+.03*math.sin(v*11)*v, -h*v+hem))
    for s_ in (1, -1):
        with tint(mb, AWAX): sheet(mb, lambda u, v: f(u, v)+Vector((0, .010*s_, 0)), L3(16, 8, 4), L3(20, 10, 4), PLASTER, lambda u, v: .80+.22*math.sin(u*8+v*3), flip=s_ > 0)
    with tint(mb, KGOLD):
        for k in (.07, .93):
            pts = [f(k, i/12)+Vector((0, -.02, 0)) for i in range(12)]; [rod(mb, R, p, q, .016) for p, q in zip(pts, pts[1:])]
        pts = [f(i/10, .10)+Vector((0, -.02, 0)) for i in range(11)]; [rod(mb, R, p, q, .016) for p, q in zip(pts, pts[1:])]
    with put(mb, 0, y-.075, -h*.36, 0, 90):
        with tint(mb, '#B5483E'): lathe(mb, [(w*.34, 0, .7), (w*.33, .02, 1.1), (0, .025, 1)], PLASTER, n=L3(24, 14, 8))
        with tint(mb, KGOLD): lathe(mb, [(w*.35, .005, .8), (w*.33, .035, 1.1), (w*.30, .02, .8)], PLASTER, n=L3(24, 14, 8))
    open_book(mb, R, -h*.36, y-.11, w*.19)
    return mb, []

def flags_400(seed):
    def go(R):
        """Lastricato del cortile (tavola 195): modulo 4 x 4 m di grandi lastre squadrate a giunti sfalsati, con qualche lastra spaccata."""
        rr = random.Random(seed); mb = MB()
        with tint(mb, '#6F6C68'): quad(mb, [(-2, -2, -.02), (2, -2, -.02), (2, 2, -.02), (-2, 2, -.02)], PLASTER, .8)
        rows = 3 if seed % 2 else 4; h = 4/rows
        for j in range(rows):
            cuts = [-2, -2+rr.uniform(1.0, 1.9)]
            while cuts[-1] < .8: cuts.append(cuts[-1]+rr.uniform(1.1, 1.8))
            cuts.append(2)
            for a, b in zip(cuts, cuts[1:]):
                with tint(mb, rr.choice(('#A7A29C', '#9D9995', '#B0AAA1', '#99958F'))):
                    if rr.random() < .12:
                        m = a+(b-a)*rr.uniform(.35, .65); g = rr.uniform(-.12, .12); y0, y1 = -2+h*j+.008, -2+h*(j+1)-.008
                        for pl in ([(a+.008, y0), (m+g-.006, y0), (m-g-.006, y1), (a+.008, y1)], [(m+g+.006, y0), (b-.008, y0), (b-.008, y1), (m-g+.006, y1)]):
                            quad(mb, [(x, y, rr.uniform(-.003, .003)) for x, y in pl], PLASTER, rr.uniform(.88, 1.02), [(x*.23 % 1, y*.23 % 1) for x, y in pl])
                    else: worn_slab(mb, R, a+.008, b-.008, -2+h*j+.008, -2+h*(j+1)-.008, rr.uniform(-.004, .004), .10, .012)
        return mb, [((-2, -2, -.3), (2, 2, 0))]
    return go

def square_inlay(R):
    """Righe del cortile (tavole 195 e 205): cornici di pietra scura listate di ceralacca, incassate nel lastricato. Due riquadri concentrici 30 x 22 e 18 x 12 m e quattro raccordi."""
    mb = MB()
    def run(a, b):
        a, b = Vector(a), Vector(b); d = b-a; L = d.length; n = max(1, round(L/1.6)); ang = math.degrees(math.atan2(d.y, d.x))
        with put(mb, a.x, a.y, 0, ang):
            for i in range(n):
                x0, x1 = L*i/n+.006, L*(i+1)/n-.006
                with tint(mb, '#55525A'): cut_box(mb, x0, x1, -.17, .17, .012, .03, R.uniform(.9, 1.05), .004)
                with tint(mb, AWAX):
                    for y0 in (-.29, .18): cut_box(mb, x0, x1, y0, y0+.11, .014, .03, 1.15, .003)
    for hx_, hy_ in ((15, 11), (9, 6)):
        for p, q in (((-hx_, -hy_, 0), (hx_, -hy_, 0)), ((hx_, -hy_, 0), (hx_, hy_, 0)), ((hx_, hy_, 0), (-hx_, hy_, 0)), ((-hx_, hy_, 0), (-hx_, -hy_, 0))): run(p, q)
    for p, q in (((0, -11, 0), (0, -6, 0)), ((0, 6, 0), (0, 11, 0)), ((-15, 0, 0), (-9, 0, 0)), ((9, 0, 0), (15, 0, 0))): run(p, q)
    return mb, []

CHANCERY = {"hold_street_lamp": lamp_200, "hold_wall_lantern": wall_lantern_200, "hold_bollard_seal": bollard_seal, "hold_bollard_iron": bollard_iron,
            "hold_archive_ladder": archive_ladder, "hold_scaffold_a": scaffold('a'), "hold_scaffold_b": scaffold('b'), "hold_timber_frame": timber_frame, "hold_archive_crane": archive_crane,
            "hold_bales_a": bales_cluster('a'), "hold_bales_b": bales_cluster('b'), "hold_bales_c": bales_cluster('c'),
            "hold_archive_medallion": archive_medallion, "hold_archive_banner": archive_banner,
            "hold_flags_400": flags_400(71), "hold_flags_400_b": flags_400(74), "hold_square_inlay": square_inlay}

def clean(fn):
    """Il cortile e' pulito (tavola 205): niente erba al piede, solo il ciuffo nascosto che il kit richiede."""
    def go(R):
        mb, boxes = fn(R); hidden_tuft(mb, R, .35, -1.0); return mb, boxes
    return go
CHANCERY = {n_: clean(f_) for n_, f_ in CHANCERY.items()}
