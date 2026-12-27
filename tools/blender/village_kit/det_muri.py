"""Tavole di dettaglio di Stillmere: moduli di muri, pontili e recinti (tavola 5).
Moduli su griglia di 2 m lungo X, fronte verso -Y, suolo a z=0; le testate stanno entro x = +-1, cosi' si affiancano senza compenetrarsi."""

MU_WOOD = ('#7D6A4E', '#6F5D45', '#887355', '#66563F')
MU_PALE = '#9C835C'
MU_DARK = '#54442F'
MU_GREEN = '#6B6C38'
MU_STRAW = ('#B99C55', '#A8884A', '#C9AE64', '#96793E', '#BFA158')
MU_WITHY = ('#7A6040', '#6A5136', '#8B7049', '#5C452E', '#94784E')
MU_PEAT = ('#4A3627', '#3E2D20', '#56402C', '#382A1E', '#5C452F')
MU_STONE = ('#7E8274', '#8C8F7E', '#727766', '#999A88', '#6B6A5C', '#A39C86')


def mu_board(mb, R, c, size, col=None, long=0, rx=0, ry=0, rz=0, bev=.012):
    """Asse o trave squadrata, fibra lungo l'asse `long`."""
    with tint(mb, col or R.choice(MU_WOOD)): plank(mb, R, c, size, tilt3(rx, ry, rz), long=long, bev=bev)


def mu_moss(mb, R, p, s, flat=.45, hang=.04):
    moss(mb, R, p, s, R.choice(SMUSCHIO + ('#8A8C3A',)), flat, hang)


def mu_tufts(mb, R, x0, x1, y0, y1, z, k, h=.2):
    """Ciuffetti corti sulle cime (tufts_at del kit e' troppo alto per questi moduli)."""
    for _ in range(k):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        for _ in range(L3(7, 4, 2)): blade(mb, R, (x+R.gauss(0, .03), y+R.gauss(0, .03), z-.02), R.uniform(.5, 1.1)*h, L3(.018, .035, .06), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((1, 1, 3, 0)), .75)


def mu_post(mb, R, x, y, z0, z1, r=.08, col=None, lean=.008):
    """Palo tondo sbozzato: piede verdastro di muschio, testa a taglio chiaro."""
    a = Vector((x+R.gauss(0, lean), y+R.gauss(0, lean), z0)); b = Vector((x, y, z1)); m = a.lerp(b, (.26-z0)/(z1-z0))
    with tint(mb, MU_GREEN): log(mb, R, a, m, r*1.12, r*1.06, wob=.10, seg=2, ends=(0, 0))
    with tint(mb, col or R.choice(MU_WOOD)): log(mb, R, m, b, r*1.05, r*.94, wob=.11, ends=(0, 0))
    with tint(mb, MU_PALE): log(mb, R, b-Vector((0, 0, .012)), b+Vector((0, 0, .025)), r*.97, r*.86, wob=.07, seg=1, ends=(0, 1))
    if C.lod < 2:
        for _ in range(L3(3, 2, 0)):
            t = R.uniform(0, 6.28); mu_moss(mb, R, (x+math.cos(t)*r, y+math.sin(t)*r, R.uniform(.02, .24)), R.uniform(.035, .06), .7, .06)


def mu_square_post(mb, R, x, y, z0, z1, w=.13, d=.14):
    mu_board(mb, R, (x, y, (z0+z1)/2), (w, d, z1-z0), R.choice(MU_WOOD), long=2, ry=R.uniform(-.008, .008), bev=.018)
    mu_board(mb, R, (x, y, .11), (w+.012, d+.012, .22), MU_GREEN, long=2, bev=.018)
    if C.lod < 2:
        for sg in (-1, 1): mu_moss(mb, R, (x+R.uniform(-.03, .03), y+sg*d*.55, R.uniform(.05, .25)), R.uniform(.04, .065), .7, .07)


def mu_lash(mb, x, y, z, r, k=4):
    wrap(mb, x, y, z, r*1.12, k)
    if C.lod == 0:
        for s in (-1, 1): cord(mb, [Vector((x-r*s, y-r*1.2, z-.11)), Vector((x, y-r*1.45, z)), Vector((x+r*s, y-r*1.2, z+.11))], .016)


def mu_foot(mb, R, x0, x1, y, k=5, s=.8):
    """Ciuffi d'erba e cuscinetti di muschio lungo il piede, davanti e dietro."""
    tufts(mb, R, [(x0+(x1-x0)*(i+R.random())/k, sg*(y+R.uniform(0, .07))) for i in range(k) for sg in (-1, 1) if R.random() < .7], s)
    for _ in range(L3(8, 4, 0)): mu_moss(mb, R, (R.uniform(x0, x1), R.choice((-1, 1))*y*R.uniform(.7, 1.05), .012), R.uniform(.05, .11), .35, .01)


def mu_weave(mb, R, x0, x1, stakes, z0, z1, step, r, off, rag=0.):
    """Vimini intrecciati tra i paletti: ogni corso passa davanti e dietro, alternato."""
    n = max(2, int((z1-z0)/(step*L3(1, 1.5, 2.8)))); r_ = r*L3(1, 1.45, 2.6)
    pts = [x0]+[x for x in stakes if x0 < x < x1]+[x1]
    for j in range(n+1):
        z = lerp(z0, z1, j/n); P_ = []
        for i, x in enumerate(pts):
            s = off if (i+j) % 2 else -off; zz = z+R.uniform(-.014, .014)+rag*(j/n)*n3((x*1.7, j*.13, 0), 1.6)
            P_.append((x, s if 0 < i < len(pts)-1 else s*.3, zz))
        limb(mb, R, P_, lambda t: r_*(1-.25*t if j % 2 else .75+.25*t), R.choice(MU_WITHY), 5, .17, .10, .3, j*1.7, tip=False)


def marsh_mod_frame(R):
    """Telaio controventato: quattro pali, due travi legate e le croci di Sant'Andrea sui fianchi (tav. 5)."""
    mb = MB()
    for x in (-.86, .86):
        for y in (-.86, .86):
            mu_post(mb, R, x, y, -.45, 2.25, .085)
            mu_lash(mb, x, y, 1.99, .10)
            tufts(mb, R, [(x-.08, y-.09), (x+.09, y+.06)], .85)
            mu_moss(mb, R, (x, y, .02), .13, .4)
    for y in (-.86, .86):
        mu_board(mb, R, (0, y-.135*(1 if y < 0 else -1), 1.99), (2.0, .11, .15), None, ry=R.uniform(-.008, .008), bev=.02)
    for x in (-.86, .86):
        sx = 1 if x > 0 else -1
        for k, (za, zb) in enumerate(((.28, 1.78), (1.78, .28))):
            xx = x+sx*(.035 if k else -.035)
            with tint(mb, R.choice(MU_WOOD)): log(mb, R, (xx, -.86, za), (xx, .86, zb), .047, .043, wob=.07)
        if C.lod < 2:
            for yy, zz in ((-.82, .32), (.82, .32), (-.82, 1.74), (.82, 1.74), (0, 1.03)): ring_cord(mb, x, yy*1.03, zz, .095 if yy else .065, .016)
        for _ in range(L3(3, 2, 0)):
            t = R.uniform(.1, .9); mu_moss(mb, R, (x, lerp(-.86, .86, t), lerp(.28, 1.78, t)+.04), R.uniform(.035, .055))
    return mb, [((x-.09, y-.09, -.2), (x+.09, y+.09, 2.25)) for x in (-.86, .86) for y in (-.86, .86)]


def marsh_mod_plankwall(R):
    """Parete di assi su soglia e architrave, con due traverse e le fessure del legno vecchio (tav. 5)."""
    mb = MB()
    for x in (-.90, .90): mu_square_post(mb, R, x, 0, -.25, 2.14, .14, .16)
    x = -.83; i = 0
    while x < .828:
        w = min(R.uniform(.15, .23), .83-x)
        if .83-x-w < .09: w = .83-x
        yy = R.uniform(-.012, .012); c = R.choice(MU_WOOD)
        if -.22 < x+w/2 < .12:                                                                       # la tavola spaccata: due monconi e la fessura
            mu_board(mb, R, (x+w*.36, yy, 1.12), (w*.70, .055, 2.0), c, long=2)
            mu_board(mb, R, (x+w*.86, yy, .48), (w*.24, .05, .72), c, long=2, ry=.012)
            mu_board(mb, R, (x+w*.87, yy, 1.66), (w*.20, .05, .92), c, long=2, ry=-.02)
        else:
            mu_board(mb, R, (x+w/2, yy, 1.12+R.uniform(-.01, .01)), (w-R.uniform(.010, .022), .058, 2.0), c, long=2, ry=R.uniform(-.006, .006))
        if C.lod == 0:
            for z in (.20, 1.08, 1.62, 2.04):
                with tint(mb, '#3A332C'): log(mb, R, (x+w/2+R.uniform(-.02, .02), -.07 if z in (.20, 2.04) else -.085, z), (x+w/2, -.02, z), .013, .013, wob=.02, seg=1, ends=(1, 0))
        x += w; i += 1
    for z, t in ((1.62, .012), (1.10, -.008)):
        mu_board(mb, R, (0, -.058, z), (1.70, .055, .15), '#8A7658', ry=t)
        mu_board(mb, R, (0, .052, z), (1.70, .045, .13), ry=-t)
    mu_board(mb, R, (0, 0, .10), (2.0, .24, .20), '#66563F', bev=.025)
    mu_board(mb, R, (0, 0, 2.19), (2.0, .22, .16), '#7D6A4E', bev=.025)
    for x, z, s in ((-.92, .21, .10), (.6, .21, .085), (.93, .21, .07), (-.45, .20, .06), (-.93, 2.27, .06), (.35, 2.27, .07)):
        mu_moss(mb, R, (x, -.09, z), s, .45, .07)
    for x in (-.55, .1, .72): mu_moss(mb, R, (x, -.02, 2.268), R.uniform(.07, .12), .3, .07)
    mu_foot(mb, R, -.95, .95, .15, 6)
    return mb, [((-1.0, -.12, -.2), (1.0, .12, 2.27))]


def mu_daub(mb, R, cx, cz, rx, rz, y, side):
    """Toppa di fango secco: lastra irregolare, leggermente bombata, dal bordo sfrangiato. side = -1 davanti, +1 dietro."""
    n = L3(30, 16, 8); sd = R.uniform(0, 60); O = []
    for i in range(n):
        a = 6.2832*i/n; k = 1+.22*n3((math.cos(a)*1.3, math.sin(a)*1.3, sd), 1.)+R.uniform(-.045, .045)
        O.append((max(-.83, min(.83, cx+math.cos(a)*rx*k)), max(.22, min(2.0, cz+math.sin(a)*rz*k))))
    rings = [[(px, y, pz) for px, pz in O], [(px, y+side*.022, pz) for px, pz in O],
             [(cx+(px-cx)*.62, y+side*(.036+.012*n3((px*7, pz*7, sd), 1.)), cz+(pz-cz)*.62) for px, pz in O]]
    vs = [p for r_ in rings for p in r_]+[(cx, y+side*.040, cz)]
    cs = [.50]*n+[.74+.3*n3((p[0]*9, p[2]*9, sd), 1.) for p in rings[1]]+[.98+.35*n3((p[0]*8, p[2]*8, sd), 1.) for p in rings[2]]+[.86]
    F = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in (0, 1) for i in range(n)]+[(2*n+i, 2*n+(i+1) % n, 3*n) for i in range(n)]
    if side > 0: F = [f[::-1] for f in F]
    with tint(mb, R.choice(('#94784E', '#8A6E48', '#9E8256'))):
        mb.add(vs, F, [uv(PLASTER, tri_wave(p[0]*.7+sd), tri_wave(p[2]*.7)) for p in vs], cs, smooth=False)
    if C.lod == 0:                                                                                    # crepe e paglia impastata nel fango
        for _ in range(3):
            px, pz = cx+R.uniform(-.4, .4)*rx, cz+R.uniform(-.5, .5)*rz; P_ = [Vector((px, y+side*.043, pz))]
            for _ in range(3): px += R.uniform(.02, .06); pz += R.uniform(-.06, .06); P_.append(Vector((max(-.82, min(.82, px)), y+side*.039, pz)))
            cord(mb, P_, .005, '#4E3C28')
        for _ in range(9):
            px, pz, a = cx+R.uniform(-.55, .55)*rx, cz+R.uniform(-.55, .55)*rz, R.uniform(0, 3.14)
            cord(mb, [Vector((px, y+side*.040, pz)), Vector((px+.05*math.cos(a), y+side*.042, pz+.05*math.sin(a)))], .004, R.choice(MU_STRAW))


def marsh_mod_wattlewall(R):
    """Parete a graticcio: vimini su paletti, fango caduto a chiazze, cornice di travi coi cavicchi (tav. 5)."""
    mb = MB()
    for x in (-.90, .90): mu_square_post(mb, R, x, 0, -.25, 2.22, .13, .15)
    stakes = [-.83+1.66*i/8 for i in range(9)]
    for x in stakes[1:-1]:
        with tint(mb, MU_DARK): log(mb, R, (x, 0, .12), (x+R.uniform(-.02, .02), 0, 2.03), .024, .020, wob=.08, ends=(0, 0))
    mu_weave(mb, R, -.85, .85, stakes, .22, 1.95, .058, .024, .036)
    for side, cx, cz, rx, rz in ((-1, .48, 1.62, .30, .27), (-1, .66, 1.02, .20, .30), (-1, .40, .46, .32, .20), (-1, -.55, .46, .27, .22), (-1, -.74, 1.45, .10, .22),
                                 (1, -.42, 1.50, .34, .30), (1, .10, .55, .40, .26), (1, .62, 1.30, .18, .30)):
        mu_daub(mb, R, cx, cz, rx*1.15, rz*1.12, side*.040, side)
    mu_board(mb, R, (0, 0, .12), (1.78, .17, .14), '#66563F', bev=.022)
    mu_board(mb, R, (0, 0, 2.06), (2.0, .17, .13), '#7D6A4E', bev=.022)
    for x, h in ((-.52, .13), (.45, .17)):
        with tint(mb, MU_PALE): log(mb, R, (x, 0, 2.11), (x+.01, 0, 2.12+h), .030, .026, wob=.08, ends=(0, 1))
    for x in (-.90, .90):
        with tint(mb, MU_PALE): log(mb, R, (x, -.06, 2.06), (x, -.125, 2.06), .026, .022, wob=.05, seg=1, ends=(0, 1))
    for x, z, s in ((-.88, 2.20, .085), (-.55, 2.13, .08), (-.2, 2.13, .06), (.55, 2.13, .085), (.90, 2.23, .06), (-.89, .34, .08), (.6, .2, .07), (-.3, .2, .06)):
        mu_moss(mb, R, (x, -.07, z), s, .45, .08)
    mu_foot(mb, R, -.95, .95, .12, 6)
    return mb, [((-.97, -.10, -.2), (.97, .10, 2.2))]


def marsh_mod_reedfence(R):
    """Paravento di canne secche stretto da tre corsi di legature tra due pali (tav. 5)."""
    mb = MB()
    for x in (-.91, .91):
        mu_post(mb, R, x, 0, -.4, 2.0, .085)
        for z in (.45, 1.02, 1.55): mu_lash(mb, x, 0, z, .092, 3)
    st = (.037, .074, .15)[C.lod]; rr = (.017, .030, .062)[C.lod]
    for layer, y in enumerate((-.022, .022)):
        x = -.815+layer*st*.5
        while x < .818:
            h = R.uniform(1.62, 1.90)+.09*n3((x*2.3, layer, 0), 1.); a = (x+R.uniform(-.008, .008), y+R.uniform(-.008, .008), R.uniform(.0, .07))
            with tint(mb, R.choice(MU_STRAW)):
                log(mb, R, a, (x+R.uniform(-.018, .018), y+R.uniform(-.012, .012), h), rr*R.uniform(.9, 1.2), rr*.62, wob=.05, seg=2, ends=(0, 1))
            x += st
    for z in (.30, .86, 1.43):
        for sg in (-1, 1):
            limb(mb, R, [(x, sg*.050+R.uniform(-.006, .006), z+R.uniform(-.014, .014)) for x in (-.86, -.43, 0, .43, .86)], lambda t: .018*L3(1, 1.2, 1.6), '#8A7044', 5, .3, .08, .2, z, tip=False)
        if C.lod == 0:
            for k in range(10):
                x = -.76+k*.17
                cord(mb, [Vector((x-.025, -.062, z-.035)), Vector((x, -.074, z)), Vector((x+.025, -.062, z+.035))], .010)
    mu_foot(mb, R, -.9, .9, .08, 6, .7)
    return mb, [((-1.0, -.09, -.2), (1.0, .09, 1.85))]


def marsh_mod_wovenfence(R):
    """Recinto basso di vimini intrecciati, coi paletti che spuntano e i due pali legati (tav. 5)."""
    mb = MB(); stakes = [-.91, -.46, 0, .46, .91]
    for x, h in ((-.91, 1.42), (.91, 1.50)):
        mu_post(mb, R, x, 0, -.4, h, .075); mu_lash(mb, x, 0, h-.22, .080, 4)
    for x, h in zip(stakes[1:-1], (1.30, 1.34, 1.33)):
        mu_post(mb, R, x, 0, -.3, h+R.uniform(-.03, .03), .040, MU_WOOD[1], .012)
    mu_weave(mb, R, -.95, .95, stakes, .13, 1.10, .056, .024, .052, rag=.14)
    for k, (z0, z1) in enumerate(((.92, 1.20), (1.16, .98))):                                         # vimini sciolti in cima
        limb(mb, R, [(-.93, -.05, z0), (-.46, .06, (z0*3+z1)/4+.03), (0, -.06, (z0+z1)/2), (.46, .06, (z0+z1*3)/4+.04), (.93, -.05, z1)], lambda t: .018*L3(1, 1.3, 2), MU_WITHY[k*2], 5, .17, .1, .3, k, tip=False)
    for x in (-.46, .46):
        if C.lod < 2: ring_cord(mb, x, 0, 1.12, .052, .014)
    mu_foot(mb, R, -.9, .9, .10, 6, .8)
    return mb, [((-1.0, -.10, -.2), (1.0, .10, 1.2))]


def marsh_mod_peatwall(R):
    """Argine di zolle di torba a corsi sfalsati, col tetto di muschio ed erba (tav. 5)."""
    mb = MB()
    courses = ((.25, .96, (.64, .70, .66)), (.48, .86, (.36, .66, .62, .36)), (.71, .77, (.70, .60, .70)), (.93, .66, (.50, .74, .76)))
    for k, (top, depth, ws) in enumerate(courses):
        x = -1.0
        for i, w in enumerate(ws):
            x1 = 1.0 if i == len(ws)-1 else x+w+R.uniform(-.04, .04)
            end = .03 if k > 1 and (i == 0 or i == len(ws)-1) else 0.                                  # i corsi alti rientrano appena alle testate
            a, b = x+(end if i == 0 else 0), x1-(end if i == len(ws)-1 else 0)
            for sg in (-1, 1):
                d = depth/2+R.uniform(-.015, .02); zt = top+R.uniform(-.012, .012); col = R.choice(MU_PEAT)
                worn(mb, R, ((a+b)/2, sg*d/2, zt), (b-a-.008, d, .235), R.uniform(-1.2, 1.2), (R.uniform(-1.2, 1.2), R.uniform(-1.2, 1.2)), rough=.028, col=col, bev=.045)
                if C.lod == 0:
                    for _ in range(3):                                                                # fibre e radichette che escono dal taglio
                        u, v = R.uniform(a+.05, b-.12), zt-R.uniform(.05, .19); fy = sg*(d+.004)
                        cord(mb, [Vector((u, fy, v)), Vector((u+R.uniform(.03, .09), fy+sg*.008, v+R.uniform(-.02, .02)))], .006, R.choice(('#6E5538', '#7C6442', '#5A432C')))
                if k < 3 and R.random() < .6:
                    mu_moss(mb, R, (R.uniform(a+.08, b-.08), sg*(d-.015), zt), R.uniform(.05, .09), .4, .09)
            x = x1
    for _ in range(L3(36, 18, 8)):
        mu_moss(mb, R, (R.uniform(-.88, .88), R.uniform(-.25, .25), .935), R.uniform(.11, .165), .35, .07)
    for i in range(L3(14, 8, 4)):                                                                     # il muschio cola oltre il ciglio
        mu_moss(mb, R, (-.86+i*(1.72/(L3(14, 8, 4)-1))+R.uniform(-.04, .04), R.choice((-1, -1, 1))*.325, .925), R.uniform(.07, .12), .4, .14)
    mu_tufts(mb, R, -.90, .90, -.28, .28, .95, 24, .2)
    mu_foot(mb, R, -.95, .95, .49, 5, .7)
    return mb, [((-1.0, -.47, -.2), (1.0, .47, .48)), ((-1.0, -.37, .48), (1.0, .37, .94))]


def marsh_mod_stonebase(R):
    """Basamento 2 x 2 m di pietrame muschiato, riempito di terra, col cordolo di travi sui lati di dietro (tav. 5)."""
    mb = MB()
    with tint(mb, '#3E3830'): plank(mb, R, (0, 0, .18), (1.76, 1.76, .60), tilt3(0, 0, 0))
    for side in range(4):                                                                             # quattro facce a girandola: ogni corso copre uno spigolo
        with put(mb, 0, 0, 0, side*90):
            for z0, z1 in ((-.10, .17), (.17, .36), (.36, .53)):
                x = -.99
                while x < .84:
                    w = min(R.uniform(.22, .44), .85-x)
                    if .85-x-w < .16: w = .85-x
                    with tint(mb, R.choice(MU_STONE)): stone(mb, R, x, z0+R.uniform(-.012, .012), w, z1-z0+R.uniform(-.008, .012), .11, -.885)
                    x += w
            for _ in range(L3(9, 5, 2)):
                mu_moss(mb, R, (R.uniform(-.92, .86), -.965, R.choice((.53, .52, .36, .17))), R.uniform(.05, .11), .45, .10)
    e = .93
    def top(u, v):
        x, y = -e+2*e*u, -e+2*e*v
        return Vector((x, y, .50+.030*n3((x*2.6, y*2.6, 3), 1.)))
    with tint(mb, '#8A6E4C'):
        sheet(mb, top, L3(16, 9, 4), L3(16, 9, 4), PLASTER, lambda u, v: .80+.30*n3((u*7, v*7, 1), 1.), lambda u, v: (tri_wave(u*2), tri_wave(v*2)))
    for _ in range(L3(60, 28, 12)):
        x, y = R.uniform(-.8, .8), R.uniform(-.8, .8); mu_moss(mb, R, (x, y, top((x+e)/(2*e), (y+e)/(2*e)).z-.004), R.uniform(.09, .165), .22, .01)
    for i in range(6):                                                                                # ciglio davanti: sassi piatti nel muschio
        worn(mb, R, (-.83+i*.31+R.uniform(-.02, .02), -.87+R.uniform(-.02, .02), .555), (.29, .22, .11), R.uniform(-6, 6), col=R.choice(MU_STONE))
        mu_moss(mb, R, (-.83+i*.31+R.uniform(-.1, .1), -.90, .55), R.uniform(.06, .10), .45, .10)
    mu_board(mb, R, (0, .90, .585), (2.0, .17, .13), '#6F5D45', bev=.022)
    for x in (-.915, .915): mu_board(mb, R, (x, -.05, .575), (.155, 1.73, .12), '#7D6A4E', long=1, bev=.022)
    for x, y in ((-.9, .9), (.9, .9), (.2, .9), (-.91, -.1)): mu_moss(mb, R, (x, y, .645), R.uniform(.06, .10), .35, .05)
    mu_tufts(mb, R, -.78, .78, -.78, .78, .51, 18, .14)
    mu_foot(mb, R, -.95, .95, 1.02, 5, .7)
    return mb, [((-1.0, -.99, -.2), (1.0, .99, .53))]


def marsh_mod_ropedeck(R):
    """Modulo di pontile: assi di traverso su travi, quattro pali nell'acqua e corde con la pancia sui fianchi (tav. 5)."""
    mb = MB(); zt = .42
    n = 9; x = -1.0; W = [R.uniform(.85, 1.15) for _ in range(n)]; k = 2.0/sum(W)
    for i, w in enumerate(q*k for q in W):
        e = R.uniform(-.035, .035); c = R.choice(MU_WOOD+('#8E8062',))
        mu_board(mb, R, (x+w/2, e, zt-.037+R.uniform(-.008, .006)), (w-.018, 1.50+R.uniform(-.05, .06), .07), c, long=1, rz=R.uniform(-.008, .008), bev=.014)
        if C.lod == 0:
            for y in (-.55, .55):
                with tint(mb, '#3A332C'): log(mb, R, (x+w/2+R.uniform(-.03, .03), y, zt-.02), (x+w/2, y, zt+.004), .014, .012, wob=.02, seg=1, ends=(0, 1))
        if R.random() < .55: mu_moss(mb, R, (x+w*.5, R.choice((-1, 1))*R.uniform(.35, .68), zt-.01), R.uniform(.05, .10), .2, .01)
        x += w
    for y in (-.62, .62):
        mu_board(mb, R, (0, y, zt-.145), (2.0, .12, .15), MU_DARK, bev=.018)
    for x in (-.80, .80):
        mu_board(mb, R, (x, 0, zt-.27), (.11, 1.44, .10), MU_DARK, long=1)
    for y in (-.76, .76):
        for x in (-.89, .89):
            mu_post(mb, R, x, y, -.75, 1.38, .078)
            mu_lash(mb, x, y, 1.23, .083, 4); mu_lash(mb, x, y, zt-.13, .085, 3)
            tufts(mb, R, [(x-.12, y*1.12), (x+.10, y*1.06)], 1.1)
        cord(mb, sag((-.89, y*1.10, 1.24), (.89, y*1.10, 1.24), .24), .030)
    for _ in range(L3(10, 5, 0)):
        mu_moss(mb, R, (R.uniform(-.95, .95), R.choice((-1, 1))*.73, zt-.03), R.uniform(.05, .09), .4, .10)
    reeds(mb, R, [(-1.05, -.55), (1.08, .62), (-.55, .95)], .7)
    return mb, [((-1.0, -.76, zt-.22), (1.0, .76, zt)), ((-.97, -.84, zt), (.97, -.70, 1.3)), ((-.97, .70, zt), (.97, .84, 1.3))]


def marsh_lookout(R):
    """La vedetta della torbiera: la torre di marsh_watchtower, diritta come nella tavola."""
    return marsh_watchtower(R, LEAN=0.)


DET_MURI = {f.__name__: f for f in (marsh_mod_frame, marsh_mod_plankwall, marsh_mod_wattlewall, marsh_mod_reedfence, marsh_mod_wovenfence,
                                    marsh_mod_peatwall, marsh_mod_stonebase, marsh_mod_ropedeck)}
DET_MURI['marsh_lookout'] = marsh_lookout
