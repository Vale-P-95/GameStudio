# ---------- Stillmere, piccoli luoghi della palude (veduta, torbiera, campanile, mappa arricchita, tavola 03):
# isolotto votivo, appostamento di canne, cava di torba, ponticello rotto, essiccatoio, barca capovolta in secca.
# Quota 0 = suolo o pelo dell'acqua, fronte verso -Y.
_ST_PEAT = ('#4A3526', '#3E2C20', '#57402C', '#46311F')
_ST_PLANK = ('#7E6A54', '#8A6A46', '#6E5338', '#96764F', '#74604A')


def _st_mud(mb, R, rx, ry, h, col, x=0., y=0., foot=-1.6, wob=.10, dome=.25):
    """Montagnola di fango col piede sott'acqua e il bordo irregolare; tetto quasi piano a quota h."""
    n = L3(44, 26, 14); sd = R.uniform(0, 9)
    def f(u, v):
        a = 6.2832*u; q, z = ((1.45, foot), (1.22, -.35), (1.06, .02), (.94, h*.62), (.72, h*.96), (.36, h+dome*.12), (.0, h+dome*.16))[min(6, round(v*6))]
        j = 1+wob*2.2*n3((math.cos(a)*1.6+sd, math.sin(a)*1.6, 0), 1.)
        return Vector((x+rx*q*j*math.cos(a), y+ry*q*j*math.sin(a), z))
    with tint(mb, col): sheet(mb, f, n, 6, PLASTER, lambda u, v: (.42, .50, .60, .92, 1.02, 1.05, 1.05)[min(6, round(v*6))], lambda u, v: (tri_wave(u*7), tri_wave(v*3)))


def _st_water(mb, x0, x1, y0, y1, z, col='#2E3432'):
    """Specchio scuro e fermo in fondo a una trincea."""
    with tint(mb, col): quad(mb, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], PLASTER, .8)


def _st_pole(mb, R, x, y, z0, z1, r=.07, col='#6E6250', lean=.05):
    an_log(mb, R, (x+R.uniform(-lean, lean), y+R.uniform(-lean, lean), z0), (x, y, z1), r, r*.8, col, wob=.18, seg=4)


def _st_back(mb, R, L, h):
    """Secondo strato di canne sul retro di una stuoia: da fuori non si vede il fondo piatto."""
    with put(mb, L, .045, 0, 180): an_reedwall(mb, R, L, .05, h, step=.072, rails=(.35, .8), ragged=.12, back=False)


def marsh_votive_islet(R):
    """Isolotto votivo: zolla retta da pali e fascine, edicola con la candela, lanterna sul palo storto e approdo di tre assi."""
    mb = MB(); H = .62
    _st_mud(mb, R, 2.75, 2.35, H, '#64583A')
    _st_mud(mb, R, 2.50, 2.12, H+.05, '#66743C', foot=.1, wob=.16, dome=.4)
    for i in range(19):                                                                    # palizzata bassa che tiene la terra
        a = 6.2832*i/19+R.uniform(-.06, .06)
        if abs(a-4.712) < .34: continue
        x, y = 2.92*math.cos(a), 2.50*math.sin(a); _st_pole(mb, R, x, y, -1.7, R.uniform(.38, .78), R.uniform(.055, .085))
        if i % 3 == 0: moss(mb, R, (x*.99, y*.99, .42), R.uniform(.07, .12), None, .35, .10, .5)
    for z in (.16, .34):                                                                   # vimini intrecciati fra i pali
        pts = [Vector(((2.92+.07*(-1)**k)*math.cos(a), (2.50+.07*(-1)**k)*math.sin(a), z+.03*math.sin(k*1.7))) for k, a in enumerate(4.712+.40+(6.2832-.80)*j/L3(40, 22, 12) for j in range(L3(41, 23, 13)))]
        for d in (0., .06): cord(mb, [p+Vector((0, 0, d)) for p in pts], .035, '#6F5B3C')
    with put(mb, -.25, .50, H+.10, -6): a, _ = marsh_shrine_aedicule(R)
    merge(mb, a, -.25, .50, H+.06, -6)
    for i, (x, y) in enumerate(((.05, -.62), (.12, -1.10), (.02, -1.58))): worn(mb, R, (x, y, H+.05-.02*i), (R.uniform(.62, .78), .40, .14), R.uniform(-9, 9), col=R.choice(GNEISS))
    for i in range(3): an_board(mb, R, (.05+(i-1)*.36, -2.75, .40+R.uniform(-.012, .012)), (.33, 2.0, .06), R.choice(_ST_PLANK), rz=R.uniform(-.03, .03), long=1)
    for x in (-.52, .62):
        for y in (-3.55, -2.35): _st_pole(mb, R, x, y, -1.8, .36 if y > -3 else R.uniform(.9, 1.15), .075)
        an_log(mb, R, (-.62, -3.50 if x < 0 else -2.40, .32), (.72, -3.50 if x < 0 else -2.40, .32), .055, col=AN_DARK, seg=3)
    an_ring(mb, (.62, -3.55, .78), (0, 0, 1), .10, .022); an_ring(mb, (.62, -3.55, .72), (0, 0, 1), .10, .022)
    limb(mb, R, [(1.62, -.55, .1), (1.66, -.58, 1.0), (1.52, -.62, 1.9), (1.22, -.72, 2.42), (.88, -.80, 2.46)], lambda t: lerp(.085, .035, t), '#6A5A44', 9, .16, .16, 1.0, 3)
    cord(mb, [Vector((.90, -.80, 2.44)), Vector((.90, -.80, 2.16))], .012); lantern(mb, R, .90, -.80, 1.90)
    for k, c in enumerate(('#B4553C', '#D8C48E', '#6E8E98', '#B4553C')):                    # nastri di chi e' tornato
        with tint(mb, c): mk_drape(mb, R, [(1.60-.05*k, -.60, 1.72-.13*k), (1.68-.05*k, -.70, 1.52-.13*k), (1.64, -.72, 1.26-.12*k)], .05, c)
    for x, y in ((-1.2, -.55), (.95, .25), (-1.05, 1.25), (1.3, 1.05)): an_pebble(mb, R, x, y, H+.02, .30, .26, .13, R.choice(AN_STONE))
    ring_reeds(mb, R, 2.85, 2.45, 22, 1.25, 0, .5); an_cattails(mb, R, [(-2.6, .9), (2.4, 1.6), (-1.4, 2.3), (-2.7, -.9)], 1.7)
    tufts(mb, R, [(-1.9, .2), (1.9, .6), (.6, 1.8), (-1.5, -1.3), (1.5, -1.4), (-.6, 1.9)], .8)
    an_pads(mb, R, [(2.1+R.uniform(-.5, .9), -2.5+R.uniform(-.8, .5)) for _ in range(9)]+[(-2.4+R.uniform(-.7, .5), -2.3+R.uniform(-.6, .5)) for _ in range(6)], 2)
    return mb, [((-2.3, -1.9, -1.), (2.3, 1.9, H+.04)), ((-.60, -3.75, .1), (.70, -1.7, .43)), ((-1.0, .05, H), (.55, 1.05, 2.4))]


def marsh_reed_hide(R):
    """Appostamento del cacciatore: paravento curvo di canne con la feritoia, tettuccio, sedile di tronco, anatre di legno e pertica."""
    mb = MB(); boxes = []; r = 2.0; A0, A1, K = 205., -25., 7
    P = [Vector((r*math.cos(math.radians(lerp(A0, A1, i/K))), .75+r*.80*math.sin(math.radians(lerp(A0, A1, i/K))), 0)) for i in range(K+1)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = b-a; L = d.length; rz = math.degrees(math.atan2(d.y, d.x)); slot = i in (2, 3, 4); h = 1.62+.10*math.sin(i*2.1)
        with put(mb, a.x, a.y, 0, rz):
            if slot: an_reedwall(mb, R, L, .02, .92, rails=(.2, .85), ragged=.04); an_reedwall(mb, R, L, 1.22, h-1.10, rails=(.25, .8), ragged=.10)
            else: an_reedwall(mb, R, L, .02, h, rails=(.16, .55, .90), ragged=.13, step=.058)
            with put(mb, L, .045, 0, 180):                                                          # faccia verso il lago: secondo strato, senza fondo piatto
                if slot: an_reedwall(mb, R, L, .02, .92, step=.066, rails=(.5,), ragged=.06, back=False); an_reedwall(mb, R, L, 1.22, h-1.10, step=.066, rails=(.5,), ragged=.12, back=False)
                else: an_reedwall(mb, R, L, .02, h, step=.066, rails=(.35, .8), ragged=.15, back=False)
        boxes.append(an_obox((a.x+b.x)/2, (a.y+b.y)/2, -.3, 1.6, L+.05, .16, rz))
    for i, p in enumerate(P):
        hh = 1.98+.12*math.sin(i*1.9); _st_pole(mb, R, p.x, p.y, -.5, hh, .055, '#7A5E3C')
        for z in (.35, .98, 1.60): wrap(mb, p.x, p.y, z, .064, 3)
    # tettuccio di canne: gronda dietro bassa, davanti alta su due forcelle
    for x in (-1.15, 1.15):
        _st_pole(mb, R, x, -.10, -.5, 2.16, .06, '#7A5E3C'); an_log(mb, R, (x, -.10, 2.0), (x+.12, -.12, 2.28), .035, .02, '#7A5E3C', seg=1); boxes.append(((x-.08, -.18, -.3), (x+.08, -.02, 2.1)))
        an_log(mb, R, (x, -.28, 2.20), (x*.92, 2.42, 1.92), .045, col='#7A5E3C', seg=4)
    for y, z in ((-.10, 2.17), (1.1, 2.06), (2.25, 1.95)): an_log(mb, R, (-1.55, y, z), (1.55, y, z), .042, col='#7A5E3C', seg=4)
    f = lambda u, v: Vector((lerp(-1.6, 1.6, u), lerp(-.42, 2.62, v), lerp(2.27, 1.96, v)+.10*math.sin(math.pi*v)+.03*math.sin(u*13+v*5)))
    with tint(mb, '#B09A5C', False): roof_face(mb, R, f, 'thatch', curved=2, T=.13)
    for x in (-1.0, 0., 1.0): an_log(mb, R, (x, -.46, 2.44), (x+.05, 2.60, 2.13), .026, col='#6E5538', seg=4)
    # sedile, sacca, ceste, richiami
    an_log(mb, R, (-.75, .95, .24), (.80, 1.00, .24), .21, .19, '#7A6446', wob=.12, seg=4); boxes.append(((-.8, .74, -.2), (.84, 1.2, .44)))
    for x, y, z in ((-1.15, .55, .0), (-1.30, .18, .0), (1.25, .48, .0)):                       # anatre di legno
        with put(mb, x, y, z+.10, R.uniform(0, 360)):
            with tint(mb, R.choice(('#7A5A38', '#5F6A4C', '#8A7A58'))): boulder(mb, R, (0, 0, -.02), (.34, .18, .17), .05)
            an_log(mb, R, (.10, 0, .08), (.15, 0, .24), .032, .028, '#4E5A44', seg=1)
            with tint(mb, '#4E5A44'): boulder(mb, R, (.17, 0, .20), (.11, .08, .09), .04)
            an_log(mb, R, (.20, 0, .245), (.29, 0, .235), .018, .010, '#C08A3C', seg=1)
    basket_at(mb, R, 1.32, 1.05, .9); an_hank(mb, R, -.55, 1.98, 1.55, .17, 3)
    an_log(mb, R, (1.62, -.35, -.1), (1.95, .95, 2.75), .028, .020, '#8A744A', seg=6)              # pertica
    for x, y, h, l, az in ((-1.95, -.35, .95, .08, 3.5), (-2.25, .15, .82, .10, 3.0), (2.25, .35, .9, .08, .2)): an_sheaf(mb, R, x, y, h, .16, l, az)
    _ = [mound(mb, R, x, y, rx, ry, h, c) for x, y, rx, ry, h, c in ((0, .6, 1.8, 1.4, .035, '#5C4A30'), (.3, -.7, 1.3, .8, .03, '#53432C'))]
    an_litter(mb, R, 0, .3, 1.9, 1.2, 150)
    reeds(mb, R, [(1.18*p.x+R.uniform(-.2, .2), .75+1.22*(p.y-.75)+R.uniform(-.1, .3)) for p in P for _ in (0, 1)], 1.5); an_cattails(mb, R, [(-2.5, 1.3), (2.5, 1.5), (.4, 2.85), (-1.3, 2.7)], 1.75)
    tufts(mb, R, [(-2.2, -.7), (2.1, -.5), (.9, 2.9)], .8)
    return mb, boxes


def marsh_peat_cut(R):
    """Cava di torba: due trincee allungate con l'acqua nera, sponde a gradino, mattoni ad asciugare in fila, tavola di passaggio, vanga e slitta."""
    mb = MB(); boxes = []; X = 3.6; peat = lambda: R.choice(_ST_PEAT)
    for cy, L0, L1 in ((-1.25, -X, X*.86), (1.45, -X*.8, X)):
        _st_water(mb, L0, L1, cy-.62, cy+.62, .075); boxes.append(((L0-.3, cy+.55, -.3), (L1+.3, cy+1.0, .38))); boxes.append(((L0-.3, cy-1.0, -.3), (L1+.3, cy-.55, .34)))
        for sg in (-1, 1):
            for row, (off, h, d) in enumerate(((.70, .20, .34), (.98, .40, .36))):
                x = L0-.15
                while x < L1+.15:
                    w = R.uniform(.42, .85)*L3(1, 1.5, 2.6); w = min(w, L1+.2-x)
                    if w < .12: break
                    worn(mb, R, (x+w/2, cy+sg*(off+R.uniform(-.03, .03)), h+R.uniform(-.03, .03)-(.10 if sg < 0 and row else 0)), (w+.02, d, h+.45), R.uniform(-3, 3), rough=.05, col=peat()); x += w
        for x in (L0-.12, L1+.12): worn(mb, R, (x, cy, .30), (.42, 1.9, .7), R.uniform(-4, 4), rough=.06, col=peat())
        for _i in range(L3(20, 11, 5)):                                                         # zolla d'erba sul ciglio, tagliata dalla vanga
            x = R.uniform(L0, L1); sg = R.choice((-1, 1)); moss(mb, R, (x, cy+sg*R.uniform(.98, 1.18), .36), R.uniform(.13, .26), R.choice(('#6F7A3E', '#7E8446', '#5F6E38')), .30, .16)
        tufts_at(mb, R, L0, L1, cy+1.02, cy+1.25, .36, 9); tufts_at(mb, R, L0, L1, cy-1.25, cy-1.02, .26, 9)
    for i in range(L3(13, 13, 7)):                                                               # mattoni ad asciugare, a coppie appoggiate, fra le due trincee
        x = -2.9+i*.46*L3(1, 1, 2); y = .12+R.uniform(-.05, .05)
        for sg in (-1, 1): worn(mb, R, (x+sg*.085, y, .46+.17), (.13, .36, .30), R.uniform(-8, 8), (0, sg*17), col=peat())
    for k in range(L3(14, 9, 4)): worn(mb, R, (-3.0+(k % 5)*.33, 2.95+(k//5)*.04, .14+(k//5)*.155), (.30, .36, .15), R.uniform(-6, 6), col=peat())
    an_board(mb, R, (1.15, -1.25, .47), (.30, 2.35, .06), '#8A7454', rz=.10, long=1); boxes.append(((.95, -2.35, .30), (1.40, -.10, .50)))
    an_board(mb, R, (-1.55, 1.45, .47), (.32, 2.4, .06), '#7E6A54', rz=-.07, long=1); boxes.append(((-1.75, .30, .30), (-1.35, 2.6, .50)))
    an_log(mb, R, (2.55, -.10, .36), (2.72, .10, 1.42), .030, col='#8A6A46', seg=3); an_board(mb, R, (2.53, -.13, .40), (.17, .035, .34), '#5B5E66', rx=-.18, rz=.6); an_log(mb, R, (2.62, .12, 1.42), (2.83, .08, 1.44), .024, col='#6E5338', seg=1)
    with put(mb, 3.25, 3.05, 0, 24):                                                                # slitta da torba, carica
        for y in (-.34, .34): limb(mb, R, [(-.85, y, .09), (.6, y, .09), (.92, y, .16), (1.05, y, .34)], lambda t: lerp(.065, .045, t), '#6E5538', 7, .12, .08, .3, 2)
        for x in (-.6, -.1, .4): an_board(mb, R, (x, 0, .19), (.36, .86, .05), R.choice(_ST_PLANK))
        for k in range(8): worn(mb, R, (-.58+(k % 4)*.33, -.18+.36*((k//4) % 2), .29+R.uniform(-.01, .02)), (.30, .34, .15), R.uniform(-7, 7), col=peat())
        cord(mb, [Vector((1.05, -.34, .32)), Vector((1.45, -.1, .10)), Vector((1.6, .2, .03)), Vector((1.05, .34, .32))], .022)
    boxes.append(an_obox(3.25, 3.05, -.2, .42, 1.8, .9, 24))
    for x, y in ((-X-.35, -2.2), (X+.05, .25), (-X*.8-.45, 2.6)):                                    # paline di confine col segno
        _st_pole(mb, R, x, y, -.4, 1.05, .045); an_ring(mb, (x, y, .86), (0, 0, 1), .055, .02, '#B4553C')
    ring_reeds(mb, R, 3.9, 2.6, 12, .8, 0, .2); an_litter(mb, R, 0, .1, 3.2, .4, 50)
    tufts(mb, R, [(-3.9, .1), (3.9, -1.9), (-2.2, 3.4), (1.6, 2.9), (-1.0, -2.6), (2.6, -2.7)], .9)
    return mb, boxes


def marsh_broken_bridge(R):
    """Ponticello di assi lungo X, 9 m, sfondato in mezzo: due monconi su pali, assi cadute nell'acqua, corda di avviso e ninfee."""
    mb = MB(); boxes = []; F = .62
    for sg, x_in in ((-1, -1.35), (1, 1.05)):
        a, b = 4.55*sg, x_in; n = round(abs(a-b)/.31)
        drop = lambda x: -.30*max(0., 1-abs(x-x_in)/1.1)**1.5                                         # il capo rotto si piega
        for i in range(n):
            x = a+(b-a)*(i+.5)/n
            if i == n-3 and sg < 0: continue
            an_board(mb, R, (x, R.uniform(-.05, .05), F-.03+drop(x)+R.uniform(-.012, .012)), (.285, 1.45+R.uniform(-.14, .10), .06), R.choice(_ST_PLANK), rz=R.uniform(-.035, .035)*(3 if i > n-4 else 1), rx=R.uniform(-.02, .02))
        for y in (-.48, .48): an_log(mb, R, (a, y, F-.14), (x_in-.15*sg, y, F-.16+drop(x_in)), .075, .06, AN_DARK, wob=.14, seg=6)
        for x in (a-.25*sg, (a+b)/2, b+.45*sg):
            for y in (-.72, .72):
                h = R.uniform(1.15, 1.55) if y < 0 or x == a-.25*sg else F+.05; _st_pole(mb, R, x, y, -1.9, h, .085); wrap(mb, x, y, F-.14, .095, 3)
                if R.random() < .7: moss(mb, R, (x, y-.05, R.uniform(.1, .5)), R.uniform(.06, .11), None, .3, .12, .5)
            an_log(mb, R, (x, -.88, F-.24), (x, .88, F-.24), .065, col=AN_DARK, seg=3)
        pts = [(a-.25*sg, 1.18), ((a+b)/2, 1.12), (b+.45*sg, 1.08)]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]): cord(mb, [Vector((lerp(x0, x1, t), -.72, lerp(z0, z1, t)-.16*math.sin(math.pi*t))) for t in (j/6 for j in range(7))], .024)
        boxes.append(((min(a, b), -.72, F-.3), (max(a, b), .72, F)))
        for i in range(2): an_board(mb, R, (a+(.35+.30*i)*sg, 0, F-.18*(i+1)-.02), (.34, 1.35, .07), R.choice(_ST_PLANK), ry=.35*sg)
        boxes.append(((min(a, a+.9*sg), -.68, 0) if sg > 0 else (a-.9, -.68, 0), (max(a, a+.9*sg), .68, F), *((F, .10) if sg > 0 else (.10, F)), 'x'))
    for x, y, z, L, rx, ry, rz in ((-.62, .25, .16, 1.7, .10, .42, .55), (.12, -.42, .02, 1.5, -.05, -.16, -.75), (.42, .55, .06, 1.35, .04, -.30, .2), (-.35, -1.15, .015, 1.3, 0, .02, 1.2), (.95, 1.25, .015, 1.2, .02, 0, -.4)):
        an_board(mb, R, (x, y, z), (L, .25, .05), R.choice(('#5F5644', '#6E6250', '#54503E')), rz=rz, rx=rx, ry=ry)
    _st_pole(mb, R, .05, .30, -1.8, .52, .08); an_log(mb, R, (-.9, .75, -.35), (.55, .95, .42), .075, .06, '#54503E', seg=4)
    cord(mb, [Vector((lerp(-.90, 1.50, t), -.72, 1.08-.30*math.sin(math.pi*t))) for t in (j/10 for j in range(11))], .020)
    for t in (.25, .5, .75):                                                                        # stracci rossi: di qui non si passa
        x = lerp(-.90, 1.50, t); z = 1.08-.30*math.sin(math.pi*t); mk_drape(mb, R, [(x, -.72, z+.01), (x+.02, -.74, z-.14), (x-.01, -.75, z-.27)], .09, '#A84A34')
    for cx, cy, k in ((-.2, 1.9, 11), (.9, -1.8, 9), (-2.6, -1.7, 8), (2.9, 1.6, 9)): an_pads(mb, R, [(cx+R.gauss(0, .45), cy+R.gauss(0, .35)) for _ in range(k)], 2)
    an_cattails(mb, R, [(-4.2, 1.2), (4.3, -1.2), (-3.4, -1.3), (3.5, 1.3)], 1.5); reeds(mb, R, [(-4.7, 1.0), (-4.5, -1.2), (4.7, 1.1), (4.4, -1.4), (-1.9, 1.3), (2.0, -1.3)], 1.2)
    return mb, boxes


def marsh_drying_shed(R):
    """Essiccatoio aperto: tetto di canne su otto pali, tre file di pesce, braciere basso, panca di pulitura, sale e ceste."""
    mb = MB(); boxes = []; XS, YS, E = (-2.7, -.9, .9, 2.7), (-1.45, 1.45), 2.35
    for x in XS:
        for y in YS:
            an_log(mb, R, (x+R.uniform(-.05, .05), y, -.6), (x, y, E), .105, .085, R.choice(('#6E5A42', '#7A6446')), wob=.16, seg=5); wrap(mb, x, y, E-.14, .105, 4); boxes.append(((x-.12, y-.12, -.3), (x+.12, y+.12, E)))
            with tint(mb, R.choice(GNEISS)): boulder(mb, R, (x, y, -.12), (.42, .40, .26), .12)
        an_log(mb, R, (x, -1.72, E+.05), (x, 1.72, E+.05), .085, col='#5F4C38', seg=4); an_log(mb, R, (x, 0, E+.05), (x, 0, 3.72), .065, col='#5F4C38', seg=2)
    for y in YS:
        an_log(mb, R, (-3.05, y, E-.06), (3.05, y, E-.06), .085, col='#6A543C', seg=7)
        for x, sg in ((-2.7, 1), (2.7, -1)): an_log(mb, R, (x, y, 1.62), (x+sg*.72, y, E-.08), .050, col='#5F4C38', seg=2)
    thatch_gable(mb, R, -3.35, 3.35, 2.02, 2.20, 3.80, sag=.12)
    for k, (y, z) in enumerate(((-.72, 2.02), (0., 2.14), (.72, 2.02))):                               # pertiche col pesce
        an_log(mb, R, (-2.95, y, z), (2.95, y, z), .034, col='#8A744A', seg=6)
        for x0, x1 in ((-2.5, -1.05), (-.75, .75), (1.05, 2.5)):
            if (k, x0) in ((1, -.75), (2, 1.05)): continue
            fishes(mb, R, (x0, y, z), (x1, y, z), 6, .40)
    for x in XS[::3]:
        for y in (-.72, 0., .72): cord(mb, [Vector((x, y, E+.04)), Vector((x, y, 2.04))], .018)
    with put(mb, 0, 1.52, 0): an_reedwall(mb, R, 2.65, .05, 1.55, step=.062, rails=(.14, .52, .9), ragged=.10); _st_back(mb, R, 2.65, 1.55)   # paravento verso il lago
    with put(mb, -2.65, 1.52, 0): an_reedwall(mb, R, 1.7, .05, 1.30, step=.062, rails=(.14, .52, .9), ragged=.14); _st_back(mb, R, 1.7, 1.30)
    boxes.append(((-2.65, 1.45, -.2), (2.7, 1.62, 1.5)))
    an_stonepile(mb, R, .52, .06, 11, .27)                                                         # braciere: brace coperta, fumo lento
    with tint(mb, '#2E2622'): lathe(mb, [(.46, .02, .6), (.30, .10, .8), (.004, .13, .9)], PLASTER, n=L3(14, 9, 6))
    for i in range(5): a = i*1.3; an_log(mb, R, (.36*math.cos(a), .36*math.sin(a), .08), (.06*math.cos(a), .06*math.sin(a), .20), .045, col='#3E3028', seg=1)
    with tint(mb, '#F0943E'): lathe(mb, [(.17, .125, .9), (.10, .165, 1.2), (.004, .175, 1.3)], LITC, n=L3(9, 7, 5))
    boxes.append(((-.6, -.6, -.2), (.6, .6, .35)))
    with put(mb, 1.95, .55, 0, 90):                                                                  # panca di pulitura
        for x in (-.60, .60):
            for y in (-.20, .20): an_log(mb, R, (x*1.06, y*1.2, -.05), (x, y, .74), .042, col=AN_DARK, seg=1)
        for y in (-.17, .06, .28): an_board(mb, R, (0, y-.05, .77), (1.55, .22, .055), R.choice(_ST_PLANK))
        mk_fish(mb, R, -.35, -.05, .82, .40, 12); mk_fish(mb, R, -.02, .02, .82, .36, -8); an_board(mb, R, (.42, -.08, .805), (.30, .07, .012), '#8E969C', rz=.4)
    boxes.append(((1.65, -.25, -.2), (2.3, 1.35, .80)))
    basket_at(mb, R, -2.05, .75, 1.15); basket_at(mb, R, -1.55, 1.05, .85); boxes.append(((-2.45, .35, -.2), (-1.2, 1.35, .55)))
    with put(mb, 2.35, -.95, 0): barrel(mb, R, .27, .66)
    boxes.append(((2.05, -1.25, -.2), (2.65, -.65, .66)))
    an_hank(mb, R, -.9, -1.58, 1.75, .19, 4); trap(mb, R, 3.25, -.35, .0, .32, .60, 0, 20); trap(mb, R, 3.35, .45, .28, .30, .58, 84, 60)
    for x, y, rx, ry, h, c in ((0, -.2, 2.7, 1.5, .03, '#5C4A30'), (.6, -1.9, 1.6, .7, .035, '#53432C')): mound(mb, R, x, y, rx, ry, h, c)
    an_litter(mb, R, 0, -.4, 2.6, 1.3, 120); tufts(mb, R, [(-3.2, -1.6), (3.2, 1.7), (-3.1, 1.7), (-1.2, 2.0), (1.6, 2.1), (3.4, -1.5)], .9); reeds(mb, R, [(-3.4, 1.2), (-2.2, 2.1), (.2, 2.1), (2.6, 2.1)], 1.2)
    return mb, boxes


def marsh_upturned_boat(R):
    """Barca di canne e assi tirata in secca e capovolta su due cavalletti bassi, con il pentolo della pece, la stoppa e i rulli."""
    mb = MB(); boxes = []
    with put(mb, 0, 0, .98, 0, 172): merge(mb, _st_hull(R), 0, 0, 0)
    for x in (-1.15, 1.20):
        an_log(mb, R, (x, -.82, .56), (x, .82, .56), .075, col='#6E5538', seg=4)
        for y in (-.62, .62):
            for d in (-.24, .24): an_log(mb, R, (x+d, y*1.18, -.08), (x-d*.25, y, .62), .050, col='#7A6446', seg=2)
            wrap(mb, x, y, .50, .085, 3)
    boxes.append(((-2.2, -.75, -.2), (2.2, .75, 1.35)))
    for x, y, a in ((-3.05, -.25, .15), (-3.55, .05, -.10), (2.85, .35, .3)): an_log(mb, R, (x-.75*math.sin(a), y-.75*math.cos(a), .10), (x+.75*math.sin(a), y+.75*math.cos(a), .10), .105, .095, '#7A6446', wob=.10, seg=3)
    with put(mb, .25, -1.65, 0):                                                                     # pentolo della pece sul fuoco spento
        an_stonepile(mb, R, .34, .05, 9, .20)
        with tint(mb, '#3A3532'): lathe(mb, [(.004, .14, .5), (.20, .16, .7), (.27, .30, .9), (.24, .44, 1.), (.27, .47, 1.1), (.23, .46, .7), (.004, .40, .4)], CLEAN, n=L3(16, 10, 7))
        an_log(mb, R, (.05, .02, .38), (.30, -.14, .98), .020, col='#8A6A46', seg=1)
    boxes.append(((-.15, -2.05, -.2), (.65, -1.25, .48)))
    an_hank(mb, R, 1.20, -.80, .54, .16, 3)
    with put(mb, -1.25, -1.45, 0, 20): an_crate(mb, R, 0, 0, 0, .62, .42, .30); an_board(mb, R, (.05, .02, .35), (.34, .08, .05), '#8A6A46', rz=.5)
    boxes.append(an_obox(-1.25, -1.45, -.2, .34, .66, .46, 20))
    oar(mb, R, (1.9, -1.05, .05), (-.55, -1.02, .06))
    an_litter(mb, R, 0, -1.0, 2.1, .7, 70); mound(mb, R, .1, -.9, 2.0, 1.1, .03, '#5C4A30')
    tufts(mb, R, [(-2.3, .9), (2.2, 1.0), (.4, 1.15), (-2.6, -1.2), (2.5, -1.0)], .8)
    return mb, boxes


def _st_hull(R):
    m = MB(); boat_hull(m, R, 2.2, .72, '#7A6248', rise=(.22, .46), sheer=.40, strakes=8); return m


def marsh_reed_stooks(R):
    """Mannello di canne tagliate: cinque covoni in piedi appoggiati a un cavalletto, due fasci coricati e la falce."""
    mb = MB()
    for sg in (-1, 1): an_log(mb, R, (sg*.62, -.30, -.1), (sg*.58, .10, 1.12), .035, col='#7A6446', seg=2); an_log(mb, R, (sg*.62, .42, -.1), (sg*.58, .02, 1.12), .035, col='#7A6446', seg=2); wrap(mb, sg*.58, .06, 1.02, .05, 3)
    an_log(mb, R, (-.85, .06, 1.06), (.85, .06, 1.06), .036, col='#7A6446', seg=3)
    for x, y, h, l, az in ((-.45, -.34, 1.22, .20, 1.45), (.05, -.40, 1.30, .22, 1.6), (.52, -.32, 1.18, .18, 1.75), (-.22, .48, 1.25, .20, -1.5), (.34, .50, 1.20, .20, -1.65)): an_sheaf(mb, R, x, y, h, .185, l, az)
    an_bundle(mb, R, (-1.35, -.95, .15), (-.35, -1.10, .15), .15, 40); an_bundle(mb, R, (.75, -1.02, .14), (1.62, -.70, .14), .14, 36)
    an_log(mb, R, (.10, -.98, .05), (.42, -1.18, .05), .020, col=AN_DARK, seg=1)
    limb(mb, R, [(.10, -.98, .05), (-.02, -.88, .06), (.02, -.74, .06), (.16, -.68, .05)], lambda t: lerp(.020, .006, t), '#8E969C', 7, .04, .03, .2, 1)
    an_litter(mb, R, 0, -.3, 1.6, 1.1, 90); tufts(mb, R, [(-1.5, .5), (1.4, .7)], .7)
    return mb, [((-.75, -.55, -.2), (.80, .70, 1.05))]


LATE.update({f.__name__: f for f in (marsh_votive_islet, marsh_reed_hide, marsh_peat_cut, marsh_broken_bridge, marsh_drying_shed, marsh_upturned_boat, marsh_reed_stooks)})
