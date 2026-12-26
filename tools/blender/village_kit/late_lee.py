# ---------- Narrows, il quartiere sul pendio a est del porto (tavole narrows-estensione-2 e -6, narrows-dettagli-3): case rosa su podio di pietra,
# strade a gradoni sostenute da muri, scale di pietra. Fronte verso -Y (a valle). Quota 0 = lastricato della strada; dietro la casa il pendio risale
# di circa 0,4 m al metro, quindi il retro del podio e' interrato e il piano rosa esce appena sopra il prato.
_LEE_PINK, _LEE_PINK2, _LEE_PINK3 = '#F0A29C', '#E38F88', '#F2B09C'
_LEE_TEAL, _LEE_TEAL2 = '#3F9C96', '#35847F'
_LEE_ST, _LEE_ST2, _LEE_PALE = '#B4A79C', '#A3968E', '#CDBFAC'
_LEE_WOOD, _LEE_DARK = '#8B6A4C', '#6E5240'
_LEE_SLATE, _LEE_COPPO = '#5E6C86', '#BD603F'
_LEE_COLS = (_LEE_ST, _LEE_ST2, _LEE_PALE, '#AB9A8C')


def _lee_tri(mb, half, zt, col):
    """Timpano d'intonaco, con la stessa tinta satura dei muri."""
    o = getattr(mb, 't', None); mb.t = hx(col, sat=.95); n = L3(8, 4, 2)
    for i in range(n):
        for sg in (-1, 1):
            a, b = i/n, (i+1)/n; za, zb = zt*(1-a), zt*(1-b); P_ = [(sg*half*a, 0, 0), (sg*half*b, 0, 0), (sg*half*b, 0, zb), (sg*half*a, 0, za)]
            q = P_ if sg > 0 else P_[::-1]; mb.add(q, [(0, 1, 2, 3)], [uv(PLASTER, tri_wave(p[0]/3+.4), tri_wave(p[2]/2+.2)) for p in q], [1.]*4, smooth=False)
    mb.t = o


def _lee_roof(mb, R, x0, x1, yh, zE, zR, cover='slate', sag=.34, lift=.22):
    """Tetto a due falde concave col colmo insellato e le punte rialzate, d'ardesia blu o di coppi; colmo lungo X."""
    zE += lift; zR += lift; col = _LEE_SLATE if cover == 'slate' else _LEE_COPPO
    for sg in (-1, 1):
        f = gable_f(x0, x1, sg*yh, zE, zR, sag, .24); roof_face(mb, R, f, cover, col, su=.38 if cover == 'slate' else .30, sv=.34 if cover == 'slate' else .46, T=.13, curved=2)
        with tint(mb, _LEE_WOOD):
            for u in (0, 1):
                n = L3(5, 3, 2); d = Vector((-.05 if u == 0 else .05, 0, -.03)); P_ = [f(u, k/n)+d for k in range(n+1)]
                for q, (a, b) in enumerate(zip(P_, P_[1:])): log(mb, R, a, b, .085, wob=.04, seg=1, ends=(q == 0, 0), flat=.7)
            m = L3(max(5, round((x1-x0)/.75)), 4, 0)                                              # puntoni in vista sotto la gronda
            for x in range(m): u = (x+.5)/m; a, b = f(u, .02), f(u, .24); log(mb, R, a+Vector((0, 0, -.17)), b+Vector((0, 0, -.19)), .05, wob=.05, seg=1)
    n = L3(8, 5, 3); z = lambda u: zR+sag*(2*u-1)**2
    if cover == 'slate':
        with tint(mb, _LEE_DARK):
            for i in range(n): a, b = i/n, (i+1)/n; log(mb, R, (lerp(x0-.1, x1+.1, a), 0, z(a)+.07), (lerp(x0-.1, x1+.1, b), 0, z(b)+.07), .10, .10, wob=.08, seg=1, ends=(i == 0, i == n-1))
    else:                                                                                         # colmo di coppi rovesciati, a mezzi tubi sovrapposti
        k = max(4, round((x1-x0)/L3(.42, .7, 1.6)))
        for i in range(k):
            a, b = i/k, min(1., (i+1.12)/k); p, q = Vector((lerp(x0-.06, x1+.06, a), 0, z(a)+.03)), Vector((lerp(x0-.06, x1+.06, b), 0, z(b)+.055))
            with tint(mb, R.choice(('#C8613C', '#B9553A', '#D27A4E'))): log(mb, R, p, q, .135, .12, wob=.05, seg=1, ends=(1, 1), flat=.8)
    with tint(mb, _LEE_WOOD):                                                                     # corni alle due punte
        for sg, x in ((-1, x0), (1, x1)): log(mb, R, (x, 0, zR+sag+.06), (x+sg*.34, 0, zR+sag+.24), .09, .045, wob=.08, seg=2)


def _lee_net(mb, R, x0, x1, y, z, drop, seed=0.):
    """Rete appesa a pieghe, a maglie larghe (poche facce)."""
    web(mb, R, lambda u, v: Vector((lerp(x0, x1, u)+.05*math.sin(v*4+seed), y-.09-.07*math.sin(u*11+seed)*v, z-v*drop*(.72+.28*math.sin(u*4.2+seed)))), max(5, round((x1-x0)*6)), max(4, round(drop*5)), r=.011, floats=2)


def _lee_wall(mb, R, w, z0, z1, col, patches=2):
    dw_plaster(mb, R, 0, w, z0, z1, 0, -1, col, patches)


def _lee_quoins(mb, R, w, z0, z1, ends=(1, 1)):
    """Cantonali di pietra: conci alterni agli spigoli, qualcuno coperto dall'intonaco."""
    for side in (0, 1):
        if not ends[side]: continue
        z, k = z0, R.randrange(2)
        while z < z1-.16:
            h = R.uniform(.24, .34); q = (.46, .28)[k % 2]*R.uniform(.9, 1.1); k += 1
            if R.random() < .80:
                with tint(mb, R.choice(_LEE_COLS)): stone(mb, R, -.04 if side == 0 else w+.04-q, z, q, min(h, z1-z), .06)
            z += h


def _lee_sides(x0, x1, y0, y1): return list(enumerate(face_sides(x0, x1, y0, y1)))


def _lee_storey(mb, R, x0, x1, y0, y1, z0, z1, col, wins=(), doors=(), sides=(0, 1, 2, 3), box=(), band=True):
    """Un volume d'intonaco: muri, cantonali, fascia di legno al solaio, finestre (lato, x, quota, largh, alt, imposte) e porte (lato, x, quota)."""
    for q, (x, y, rz, w) in _lee_sides(x0, x1, y0, y1):
        if q not in sides: continue
        with put(mb, x, y, 0, rz):
            _lee_wall(mb, R, w, z0, z1, col, 3 if q in (0, 1, 3) else 1); _lee_quoins(mb, R, w, z0, z1)
            with tint(mb, _LEE_WOOD):
                if band: beam(mb, R, (-.10, z0+.02), (w+.10, z0+.02), .15, .24)
                beam(mb, R, (-.08, z1-.06), (w+.08, z1-.06), .15, .20)
            for i, v in enumerate(wins):
                if v[0] == q:
                    with put(mb, v[1], -.045, v[2]): win(mb, R, v[3], v[4], frame=_LEE_TEAL2, lit=True, shutters=_LEE_TEAL if v[5] else None, box=(i in box))
                    with tint(mb, _LEE_WOOD): beam(mb, R, (v[1]-v[3]/2-.18, v[2]+v[4]+.13), (v[1]+v[3]/2+.18, v[2]+v[4]+.13), .12, .16)
            for d in doors:
                if d[0] == q:
                    with put(mb, d[1], -.045, d[2]): door(mb, R, 1.0, 2.05, arch=False, col=_LEE_TEAL, stones=False, step=False)
                    with tint(mb, _LEE_WOOD): beam(mb, R, (d[1]-.74, d[2]+2.24), (d[1]+.74, d[2]+2.24), .16, .24)


def _lee_podium(mb, R, x0, x1, y0, y1, z, zb=-1.0, arch=None, open_=False, sides=(0, 1, 3)):
    """Podio di pietra a vista: fronte con l'arco della cantina (porta) o del deposito delle reti (aperto), cornice in cima."""
    for q, (x, y, rz, w) in _lee_sides(x0, x1, y0, y1):
        with put(mb, x, y, 0, rz):
            if q not in sides:                                                                    # il retro sta nel pendio: basta un corso in cima
                if q == 2:
                    with tint(mb, _LEE_ST): stone_wall(mb, R, w, z-.10, z0=z-.65, d=.10, row=(.26, .32), wd=(.6, 1.1)); quad(mb, [(0, .02, zb), (w, .02, zb), (w, .02, z-.5), (0, .02, z-.5)], PLASTER, .5)
                    k = max(2, round(w/1.2))
                    with tint(mb, _LEE_PALE): [stone(mb, R, -.08+(w+.16)*i/k, z-.12, (w+.16)/k, .14, .20) for i in range(k)]
                continue
            if q == 0 and arch:
                cx, r, zs = arch; gap = arch_gap(-.05, w+.05, cx, r+.03, zs)
                quads = [(-.3, z-.10)]
                with tint(mb, _LEE_ST): rows_wall(mb, R, gap, -.3, z-.10, .12, row=(.27, .42), wd=(.42, .90), back_=(.46, .40, .34)); stone_field(mb, R, -.05, w+.05, zb, -.3, .12, row=(.34, .4), wd=(.6, 1.2))
                arch_plate(mb, 0, w, z-.02, cx, r+.02, zs, .02, _LEE_ST2, k=.5); arch_soffit(mb, cx, r, zs, -.05, 1.5 if open_ else .30, col='#A89A8C')
                with put(mb, cx, 0, 0), tint(mb, _LEE_PALE): voussoirs_front(mb, R, r, zs, -.03, L3(11, 9, 6), .26)
                with tint(mb, _LEE_PALE):
                    for sg in (-1, 1):
                        zz = 0.
                        while zz < zs-.05: hh = min(R.uniform(.24, .36), zs-zz); hh = zs-zz if zs-zz-hh < .12 else hh; stone(mb, R, cx+sg*(r+.14)-.15, zz, .30, hh, .17); zz += hh
                if open_:                                                                         # fondo buio del deposito, con botti, reti e remi
                    quad(mb, [(cx-r, 1.5, -.05), (cx+r, 1.5, -.05), (cx+r, 1.5, zs+r), (cx-r, 1.5, zs+r)], PLASTER, (.20, .15, .12)); quad(mb, [(cx-r, -.05, .01), (cx+r, -.05, .01), (cx+r, 1.5, .01), (cx-r, 1.5, .01)], PLASTER, (.42, .34, .27))
                    with put(mb, cx, .75, 0): goods(mb, R, .02, (('barrel', -r*.6, .25), ('barrel', -r*.1, .4), ('crate', r*.55, .3), ('rope', r*.45, -.35)))
                    _lee_net(mb, R, cx-r*.75, cx+r*.35, .35, zs+r*.5, 1.0, 1.)
                    with tint(mb, '#A97A4E'): log(mb, R, (cx+r*.8, .5, 0), (cx+r*.62, 1.2, zs+r*.4), .035, wob=.04); log(mb, R, (cx+r*.66, .4, 0), (cx+r*.5, 1.2, zs+r*.5), .035, wob=.04)
                else:
                    with put(mb, cx, .16, 0), tint(mb, _LEE_TEAL2):
                        k = L3(5, 4, 3)
                        for i in range(k):
                            xx = -r+(i+.5)*2*r/k; hh = zs+math.sqrt(max(0, r*r-(abs(xx)+r/k*.6)**2)); plank(mb, R, (xx, 0, hh/2), (2*r/k-.012, .07, hh), long=2)
                    with put(mb, cx, .10, 0), tint(mb, '#4A4038'):
                        for zz in (.40, zs*.95): plank(mb, R, (0, 0, zz), (2*r*.94, .03, .08))
                    with put(mb, cx+r*.55, .08, 1.0, 0, 90): lathe(mb, [(.045, 0, .8), (.062, .012, 1.2), (.045, .024, .8)], IRON, n=8)
            elif q in (1, 3):                                                                     # fianchi: la meta' verso monte e' nel pendio, pietre solo dove si vedono
                a, b = (0, w*.5) if q == 1 else (w*.5, w); f = z*.42
                with tint(mb, _LEE_ST):
                    quad(mb, [(0, 0, zb), (w, 0, zb), (w, 0, z-.05), (0, 0, z-.05)], PLASTER, (.36, .29, .24)); stone_field(mb, R, a-.05*(q == 1), b+.05*(q == 3), zb, f, .12, row=(.32, .46), wd=(.5, 1.0)); stone_field(mb, R, -.05, w+.05, f, z-.10, .12, row=(.30, .44), wd=(.5, 1.0))
            else:
                with tint(mb, _LEE_ST): stone_wall(mb, R, w, z-.10, z0=zb, d=.12, row=(.27, .42), wd=(.42, .90))
            with tint(mb, _LEE_PALE):                                                             # cornice
                k = max(2, round(w/L3(.8, 1.1, 2.6))); [stone(mb, R, -.08+(w+.16)*i/k, z-.12, (w+.16)/k, .14, .20) for i in range(k)]
    with tint(mb, _LEE_ST): quad(mb, [(x0-.1, y0-.1, z), (x1+.1, y0-.1, z), (x1+.1, y1+.1, z), (x0-.1, y1+.1, z)], S_PAINT[2], .7)


def _lee_steps(mb, R, xa, xb, y0, y1, H, land, zb=-.5, rail_=True):
    """Scala esterna di pietra lungo la facciata: sale da xa a xb fino a H, poi pianerottolo lungo `land`. Restituisce le collisioni."""
    sg = 1 if xb > xa else -1; L = abs(xb-xa); n = max(3, round(H/.20)); xe = xb+sg*land; X = lambda i: xa+sg*L*i/n
    with tint(mb, _LEE_ST):                                                                       # fianco verso la strada: corsi che seguono i gradini
        def spans(za, zz):
            i = min(n, math.ceil((zz-.10)*n/H)); a = X(max(0, i-1)) if zz > .22 else xa; return [(min(a, xe), max(a, xe))]
        with put(mb, 0, y0, 0): rows_wall(mb, R, spans, zb, H-.08, .10, row=(.19, .21), wd=(.34, .66), back_=(.44, .38, .32))
        with put(mb, xe, y0 if sg > 0 else y1, 0, 90 if sg > 0 else -90): stone_wall(mb, R, y1-y0, H-.08, z0=zb, d=.10, row=(.22, .32), wd=(.3, .6))
    for i in range(n):
        za, zz = H*i/n, H*(i+1)/n; a, b = sorted((X(i)-sg*.03, X(i+1)+sg*.04)); m = L3(2, 1, 1)
        for q in range(m): dw_block(mb, R, ((a+b)/2, lerp(y0-.05, y1, (q+.5)/m), zz-.075), (b-a-.008, (y1-y0+.05)/m-.008, .15), (_LEE_PALE, '#C6B49E', '#BDB0A0'))
        x = X(i)+sg*.01; p = [(x, y0, za-.1), (x, y1, za-.1), (x, y1, zz-.1), (x, y0, zz-.1)]; quad(mb, p[::-1] if sg > 0 else p, PLASTER, (.42, .36, .30))
    a, b = sorted((xb, xe)); m = max(1, round((b-a)/.62))
    for i in range(m):
        for q in range(2): dw_block(mb, R, (lerp(a, b, (i+.5)/m), lerp(y0-.05, y1, (q+.5)/2), H-.07), ((b-a)/m-.01, (y1-y0+.05)/2-.01, .14), (_LEE_PALE, '#C6B49E', '#BDB0A0'))
    if rail_:
        with tint(mb, _LEE_WOOD): rail(mb, R, (xa+sg*.25, y0+.07, .22), (xb, y0+.07, H), .88, 3); rail(mb, R, (xb, y0+.07, H), (xe-sg*.08, y0+.07, H), .88, max(1, round(land/1.1)))
    lo = min(xa, xb), max(xa, xb); out = [((lo[0], y0-.05, zb), (lo[1], y1, H), *((0., H) if sg > 0 else (H, 0.)), 'x'), ((min(xb, xe), y0-.05, zb), (max(xb, xe), y1, H))]
    return out


def _lee_creeper(mb, R, x0, x1, z1, y=0., bloom='#C64F86', k=1., wall=None):
    """Bouganvillea che sale dal vaso: tralci, foglie e brattee. wall = estremi della parete: oltre lo spigolo i tralci ripiegano, non crescono nel vuoto."""
    with put(mb, 0, y, 0): vines(mb, R, [R.uniform(x0, x1) for _ in range(2)], z1, .16, .34, 1.8*k, fold=wall and (wall[0]+.05, wall[1]-.05))
    if bloom:
        for _ in range(L3(int(46*k), int(20*k), 6)):
            z = R.uniform(z1*.45, z1*1.02); p = Vector((lerp(x0-.3, x1+.3, R.random()), y-R.uniform(.12, .28), z)); ivy_leaf(mb, R, p, (R.gauss(0, .4), -1, .3), R.uniform(.09, .15), bloom, back=False)


def _lee_chimney(mb, R, x, y, z0, z1, r=.24): brick_stack(mb, R, x, y, z0, z1, r)


def _lee_tall(cover, col, sg):
    """Casa alta e stretta: cantina ad arco, due piani rosa, balconcino sotto il timpano, scala di pietra lungo la facciata. sg = verso della scala."""
    def go(R):
        mb = MB(); X, Y, P, H1, H2 = 2.2, 2.2, 2.25, 2.45, 2.25; F2 = P+H1; top = F2+H2; rise = 1.55
        _lee_podium(mb, R, -X-.12, X+.12, -Y-.10, Y+.10, P, arch=(X+.12+sg*1.25, .56, 1.12))
        _lee_storey(mb, R, -X, X, -Y, Y, P, F2, col, wins=((0, X-sg*1.05, P+.85, .74, .95, True), (1, 2.7, P+.85, .75, .9, True), (3, 1.7, P+.85, .75, .9, True)), doors=((0, X+sg*1.15, P),), box=(0,))
        _lee_storey(mb, R, -X, X, -Y, Y, F2, top, col, wins=((0, X-1.35, F2+.72, .62, .88, True), (0, X+1.35, F2+.72, .62, .88, True), (1, 2.2, F2+.75, .8, .85, True), (3, 2.2, F2+.75, .8, .85, True), (2, 2.2, F2+.7, .7, .8, False)), doors=((0, X, F2),))
        with put(mb, 0, 0, 0, 90): _lee_roof(mb, R, -Y-.80, Y+.45, X+.62, top-.38, top+rise+.12, cover)
        for y, rz in ((-Y, 0), (Y, 180)):
            with put(mb, 0, y, top-.02, rz):
                _lee_tri(mb, X, rise+.02, col)
                with put(mb, 0, -.02, .52): round_win(mb, R, .24)
        slab(mb, R, -1.95, 1.95, -Y-.95, -Y, F2, .2)                                              # balconcino su mensole
        with tint(mb, _LEE_WOOD):
            for x in (-1.7, -.0, 1.7): log(mb, R, (x, -Y, F2-.95), (x, -Y-.80, F2-.26), .075, wob=.1, seg=2)
        rail(mb, R, (-1.88, -Y-.88, F2), (1.88, -Y-.88, F2), .92, 4); [rail(mb, R, (s_*1.88, -Y-.88, F2), (s_*1.88, -Y-.05, F2), .92, 1) for s_ in (-1, 1)]
        draped(mb, R, -sg*.95, -Y-.88, F2+.95, .75, .72, '#E9DDC2', '#3F9C96'); draped(mb, R, sg*1.2, -Y-.88, F2+.95, .5, .55, '#C8553E', '#E8C978')
        bx = _lee_steps(mb, R, -sg*(X+.35), sg*.35, -Y-1.18, -Y-.10, P, X-.23)
        dc_pot(mb, R, sg*(X-.10), -Y-.45, P, .17, plant='#5C8A3A', bloom='#C64F86'); dc_pot(mb, R, -sg*1.5, -Y-.60, F2, .15, bloom='#E8D9E0')
        dc_pot(mb, R, sg*(X-.12), -Y-1.45, 0, .2, bloom='#D8603C'); lantern(mb, R, sg*.42, -Y-.30, P+1.95); lantern(mb, R, sg*2.05, -Y-.45, 1.75)
        with put(mb, sg*X, 0, 0, 90*sg): _lee_creeper(mb, R, -1.6, -.7, 5.2, 0, '#C64F86' if sg > 0 else None, wall=(-Y, Y))
        _lee_chimney(mb, R, -sg*1.1, .9, top+.35, top+rise+1.0); tufts_at(mb, R, -X, X, Y+.15, Y+.4, 0, L3(6, 3, 1))
        return mb, [((-X-.15, -Y-.12, -1.), (X+.15, Y+.15, top+1.0)), ((-1.95, -Y-.95, F2-.3), (1.95, -Y, F2+.9)), *bx]
    return go


def _lee_long(cover, col, sg):
    """Casa lunga col ballatoio: due archi nel podio (deposito delle reti aperto e cantina), un piano rosa, ballatoio coperto dalla gronda, scala in testa."""
    def go(R):
        mb = MB(); X, Y, P, H = 4.1, 2.1, 2.2, 2.65; top = P+H; rise = 1.6; G = 1.15
        for x0, x1, a, o, sd in ((-X-.12, 0, (X/2+.06, .98, .95), sg > 0, (0, 3)), (0, X+.12, (X/2+.06, .98, .95), sg < 0, (0, 1))): _lee_podium(mb, R, x0, x1, -Y-.10, Y+.10, P, arch=a, open_=o, sides=sd)
        dx = X-sg*2.6
        _lee_storey(mb, R, -X, X, -Y, Y, P, top, col, wins=((0, X-sg*.9, P+.85, .8, .95, True), (0, X+sg*.85, P+.85, .8, .95, True), (0, X+sg*2.75, P+.85, .8, .95, True), (1, 2.1, P+.85, .8, .95, True), (3, 2.1, P+.85, .8, .95, True), (2, 2.2, P+.85, .7, .8, False), (2, 5.8, P+.85, .7, .8, False)), doors=((0, dx, P),), box=(1, 2))
        _lee_roof(mb, R, -X-.55, X+.55, Y+.95, top-.62, top+rise+.05, cover, sag=.42)
        for x, rz in ((-X, -90), (X, 90)):
            with put(mb, x, 0, top-.02, rz):
                _lee_tri(mb, Y, rise-.12, col)
                with put(mb, 0, -.03, .42): win(mb, R, .5, .55, frame=_LEE_TEAL2, lit=True)
        a, b = -X, X; slab(mb, R, a, b, -Y-G, -Y, P, .2)                                           # ballatoio su mensole e pilastri
        with tint(mb, _LEE_WOOD):
            for i in range(5):
                x = lerp(a+.15, b-.15, i/4); log(mb, R, (x, -Y-.05, P-1.0), (x, -Y-G+.18, P-.25), .08, wob=.1, seg=2)
                log(mb, R, (x, -Y-G+.10, P-.1), (x, -Y-G+.10, top-.30), .075, wob=.09, seg=3)
            log(mb, R, (a-.2, -Y-G+.10, top-.32), (b+.2, -Y-G+.10, top-.30), .085, wob=.07, seg=5)
        xe = -sg*(X-.05); ra, rb = sorted((-sg*(X-1.25), sg*(X-.12))); rail(mb, R, (ra, -Y-G+.10, P), (rb, -Y-G+.10, P), .9, 6); rail(mb, R, (sg*(X-.10), -Y-G+.10, P), (sg*(X-.10), -Y-.05, P), .9, 1)
        # scala in testa: corre lungo il ballatoio e arriva al suo capo
        bx = _lee_steps(mb, R, -sg*(X+3.05), -sg*(X-.0), -Y-1.20, -Y-.10, P, .0001+.10)
        _lee_net(mb, R, sg*.6-.7, sg*.6+.7, -Y-G+.06, P+.86, 1.3, 2.); draped(mb, R, sg*2.1, -Y-G+.10, P+.92, .8, .75, '#4E9C94', '#EADFC4'); draped(mb, R, sg*3.1, -Y-G+.10, P+.92, .5, .6, '#EADFC4', '#C8553E')
        for i in range(3): dc_pot(mb, R, sg*(-.9+1.7*i), -Y-.32, P, .16, bloom=('#C64F86', '#E8D9E0', '#D8603C')[i])
        for s_ in (-1, 1): lantern(mb, R, s_*2.05, -Y-G+.10, top-.75)
        goods(mb, R, 0, (('barrel', sg*.15, -Y-.55), ('crate', -sg*.35, -Y-.60), ('trap', sg*3.7, -Y-.6))); lantern(mb, R, 0, -Y-.42, 1.55)
        with put(mb, sg*X, 0, 0, 90*sg): _lee_creeper(mb, R, -.4, .5, 4.4, 0, '#C64F86', wall=(-Y, Y))
        _lee_chimney(mb, R, -sg*1.9, .6, top+.7, top+rise+.95, .26); _lee_chimney(mb, R, sg*2.4, .5, top+.7, top+rise+.7, .2)
        return mb, [((-X-.15, -Y-.12, -1.), (X+.15, Y+.15, top+1.0)), ((-X, -Y-G, P-.28), (X, -Y, P)), ((ra, -Y-G+.02, P), (rb, -Y-G+.16, P+.95)), *bx]
    return go


def _lee_corner(R):
    """Casa doppia ad angolo: corpo alto col timpano (ardesia) e ala bassa arretrata (coppi); la scala sale nell'angolo fino al pianerottolo comune."""
    mb = MB(); P = 2.2; c1, c2 = _LEE_PINK2, _LEE_PINK3; xa0, xa1, ya0, ya1 = -3.9, .1, -2.3, 2.2; xb0, xb1, yb0, yb1 = .1, 3.9, -.55, 2.2; H1, H2 = 2.5, 1.95; F2 = P+H1; ta = F2+H2; tb = P+2.55; cx = (xa0+xa1)/2; hw = (xa1-xa0)/2
    _lee_podium(mb, R, xa0-.12, xa1+.12, ya0-.10, ya1+.10, P, arch=(hw+.12, .85, .95), open_=True); _lee_podium(mb, R, xb0, xb1+.12, yb0-.10, yb1+.10, P, sides=(0, 1))
    _lee_storey(mb, R, xa0, xa1, ya0, ya1, P, F2, c1, wins=((0, 1.05, P+.85, .75, .95, True), (0, 2.95, P+.85, .75, .95, True), (3, 2.2, P+.85, .8, .95, True), (2, 2.0, P+.9, .7, .8, False)), doors=((1, 1.02, P),), box=(0, 1))
    _lee_storey(mb, R, xa0, xa1, ya0, ya1, F2, ta, c1, wins=((0, 1.05, F2+.6, .65, .85, True), (0, 2.95, F2+.6, .65, .85, True), (3, 2.2, F2+.6, .75, .85, True), (1, .85, F2+.6, .55, .8, False)))
    with put(mb, cx, 0, 0, 90): _lee_roof(mb, R, ya0-.75, ya1+.42, hw+.60, ta-.38, ta+1.55, 'slate')
    for y, rz in ((ya0, 0), (ya1, 180)):
        with put(mb, cx, y, ta-.02, rz):
            _lee_tri(mb, hw, 1.44, c1)
            with put(mb, 0, -.03, .38): win(mb, R, .5, .58, frame=_LEE_TEAL2, lit=True)
    w = xb1-xb0
    _lee_storey(mb, R, xb0, xb1, yb0, yb1, P, tb, c2, wins=((0, 2.95, P+.85, .75, .95, True), (1, 1.6, P+.85, .8, .95, True), (2, 1.8, P+.9, .7, .8, False)), doors=((0, 1.45, P),), sides=(0, 1, 2), box=(0,))
    with put(mb, 0, (yb0+yb1)/2, 0): _lee_roof(mb, R, xb0+.05, xb1+.55, (yb1-yb0)/2+.55, tb-.40, tb+1.30, 'coppo', sag=.22)
    with put(mb, xb1, (yb0+yb1)/2, tb-.02, 90): _lee_tri(mb, (yb1-yb0)/2, 1.12, c2)
    bx = _lee_steps(mb, R, xb1+.1, xa1+1.25, ya0+.10, yb0-.10, P, 1.12)                             # pianerottolo nell'angolo, davanti alle due porte
    dc_pot(mb, R, xa1+.35, yb0-.30, P, .16, bloom='#E8D9E0'); dc_pot(mb, R, xa0+.15, ya0-.35, 0, .21, bloom='#C64F86'); dc_pot(mb, R, xa1-.10, ya0-.35, 0, .17, bloom='#D8603C')
    lantern(mb, R, xa1+.32, ya0+.95, P+2.0); lantern(mb, R, cx, ya0-.42, 2.05); lantern(mb, R, xb0+2.15, yb0-.35, P+1.95)
    with put(mb, xb1, 0, 0, 90): _lee_creeper(mb, R, .9, 1.8, 4.5, 0, '#C64F86', wall=(yb0, yb1))
    cord(mb, sag(Vector((xa1+.05, ya0+.35, F2+.35)), Vector((xb1+.25, ya0+.45, tb+.05)), .16), .014)
    with tint(mb, _LEE_WOOD): log(mb, R, (xb1+.25, ya0+.45, -.4), (xb1+.27, ya0+.45, tb+.15), .07, wob=.1)
    for x, c, ww in ((.95, '#EADFC4', .62), (1.7, '#4E9C94', .5), (2.35, '#EADFC4', .55), (3.05, '#C8553E', .5)):
        with put(mb, x, ya0+.40, F2+.10-.22*math.sin((x-.1)/3.9*math.pi)-(x-.1)/3.9*(F2+.35-tb-.05)+.20): cloth(mb, R, ww, .78, c, .05)
    _lee_chimney(mb, R, cx+.9, .7, ta+.4, ta+2.35); _lee_chimney(mb, R, xb1-.8, .9, tb+.7, tb+1.95, .2)
    return mb, [((xa0-.15, ya0-.12, -1.), (xa1+.15, ya1+.15, ta+.9)), ((xb0, yb0-.12, -1.), (xb1+.15, yb1+.15, tb+.7)), *bx, ((xb1+.15, ya0+.35, -.3), (xb1+.38, ya0+.55, 2.6))]


def _lee_shop(R):
    """Bottega bassa: vetrina col banco sotto la tenda, porta al piano della strada, soppalco sotto un tetto di coppi molto scosceso."""
    mb = MB(); X, Y, z, H = 2.7, 2.0, .20, 2.75; top = z+H; rise = 1.95; col = _LEE_PINK
    _lee_podium(mb, R, -X-.12, X+.12, -Y-.10, Y+.10, z, zb=-1.0)
    _lee_storey(mb, R, -X, X, -Y, Y, z, top, col, wins=((0, 1.75, z+.95, 1.9, 1.05, False), (1, 1.4, z+.95, .7, .85, True), (3, 2.6, z+.95, .7, .85, True), (2, 2.7, z+1.7, .7, .6, False)), doors=((0, 4.35, z),))
    for sg in (-1, 1): pass
    with put(mb, -X+1.75, -Y-.30, z+.80), tint(mb, _LEE_WOOD):                                       # banco di vendita su mensole
        plank(mb, R, (0, 0, 0), (2.25, .62, .07)); [log(mb, R, (x, .26, -.42), (x, -.18, -.06), .045, wob=.05) for x in (-.9, 0, .9)]
    with put(mb, -X+1.75, -Y-.34, z+.85):
        for i, x in enumerate((-.75, -.15, .5)): merge(mb, basket(R, .22, .12), x, 0, 0)
        heap(mb, R, -.75, 0, .10, .22, .2, '#D8603C', 8, .07); heap(mb, R, -.15, 0, .10, .22, .2, '#D9B24A', 8, .07); fish_heap(mb, R, .5, 0, .08, .13, 5); jar(mb, R, .92, .05, 0, .10)
    with put(mb, -X+1.75, -Y-.02, z+2.42): awning(mb, R, 2.5, 1.15, .52, '#EADFC4', '#3F9C96', L3(8, 8, 4))
    with tint(mb, _LEE_WOOD):
        for sg in (-1, 1): log(mb, R, (-X+1.75+sg*1.2, -Y-.03, z+1.55), (-X+1.75+sg*1.2, -Y-1.08, z+1.92), .035, wob=.05)
    _lee_roof(mb, R, -X-.50, X+.50, Y+.62, top-.40, top+rise+.10, 'coppo', sag=.30)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, top-.02, rz):
            _lee_tri(mb, Y, rise-.02, col)
            with put(mb, 0, -.03, .45): win(mb, R, .62, .70, frame=_LEE_TEAL2, lit=True, shutters=_LEE_TEAL)
    with put(mb, X+.02, -Y+.35, z+2.35, 90): sign(mb, R, 'brocca', .8)
    with put(mb, 4.35-X, 0, 0): steps_stone(mb, R, -Y-.12, 1.3, 1, .10, .34)
    dc_pot(mb, R, 1.0, -Y-.40, 0, .2, bloom='#C64F86'); dc_pot(mb, R, X-.05, -Y-.42, 0, .17, bloom='#E8D9E0'); goods(mb, R, 0, (('barrel', -X+.15, -Y-.50), ('crate', -X+.85, -Y-.52), ('basket', -X+1.6, -Y-.55)))
    lantern(mb, R, 2.4, -Y-.36, 2.15); lantern(mb, R, .85, -Y-.36, 2.15); _lee_chimney(mb, R, -1.5, .7, top+.9, top+rise+.85, .24)
    with put(mb, X, 0, 0, 90): _lee_creeper(mb, R, .8, 1.6, 3.3, 0, None, wall=(-Y, Y))
    return mb, [((-X-.15, -Y-.12, -1.), (X+.15, Y+.15, top+1.1)), ((-X+.62, -Y-.62, 0), (-X+2.88, -Y-.1, z+.86))]


def _lee_altana(R):
    """Casa con l'altana: podio con la cantina, un piano rosa, terrazza sul tetto coperta da una tettoia d'ardesia dove si stendono panni e reti."""
    mb = MB(); X, Y, P, H = 2.6, 2.2, 2.2, 2.6; top = P+H; col = _LEE_PINK3; T = top+.12
    _lee_podium(mb, R, -X-.12, X+.12, -Y-.10, Y+.10, P, arch=(X+.12-1.35, .62, 1.10))
    _lee_storey(mb, R, -X, X, -Y, Y, P, top+.75, col, wins=((0, 3.55, P+.85, .85, 1.0, True), (1, 2.6, P+.85, .8, .95, True), (3, 1.8, P+.85, .8, .95, True), (2, 2.6, P+.9, .8, .8, False)), doors=((0, 1.45, P),), box=(0,))
    with tint(mb, _LEE_WOOD):
        for q, (x, y, rz, w) in _lee_sides(-X, X, -Y, Y):
            with put(mb, x, y, 0, rz): beam(mb, R, (-.08, top), (w+.08, top), .16, .22)
    planks_y(mb, R, -X+.12, X-.12, -Y+.12, Y-.12, T)                                               # la terrazza, col parapetto d'intonaco e la copertina di coppi
    for q, (x, y, rz, w) in _lee_sides(-X, X, -Y, Y):
        with put(mb, x, y, 0, rz):
            with put(mb, w, .20, 0, 180): _lee_wall(mb, R, w, T, top+.75, col, 0)
            k = max(3, round(w/L3(.40, .7, 1.8)))
            for i in range(k):
                with tint(mb, R.choice(('#C8613C', '#B9553A', '#D27A4E'))): log(mb, R, (w*i/k-.03, .10, top+.80), (w*(i+1.08)/k, .10, top+.82), .15, .135, wob=.05, seg=1, flat=.55)
    zt = T+2.35
    with tint(mb, _LEE_WOOD):
        for x in (-X+.45, X-.45):
            for y in (-Y+.45, Y-.45): log(mb, R, (x, y, T-.05), (x+R.uniform(-.04, .04), y, zt), .085, .075, wob=.12, seg=4)
        for y in (-Y+.45, Y-.45): log(mb, R, (-X+.1, y, zt), (X-.1, y, zt+.03), .085, wob=.08, seg=4)
        for x in (-X+.45, X-.45): log(mb, R, (x, -Y+.1, zt+.10), (x, Y-.1, zt+.10), .07, wob=.08, seg=3)
    _lee_roof(mb, R, -X-.10, X+.10, Y+.15, zt-.02, zt+1.15, 'slate', sag=.36, lift=.12)
    cord(mb, sag(Vector((-X+.45, -Y+.42, zt-.25)), Vector((X-.45, -Y+.42, zt-.25)), .12), .014)
    for x, c, ww in ((-1.35, '#EADFC4', .7), (-.5, '#C8553E', .55), (.25, '#EADFC4', .6), (1.15, '#4E9C94', .75)):
        with put(mb, x, -Y+.40, zt-.30-.10*math.cos(x)): cloth(mb, R, ww, .95, c, .06)
    _lee_net(mb, R, X-1.6, X-.5, Y-.5, zt-.2, 1.4, 1.); goods(mb, R, T+.02, (('barrel', -X+.75, .6), ('crate', X-.8, .4), ('basket', X-.8, -.4)))
    for s_ in (-1, 1): dc_pot(mb, R, s_*(X-.35), -Y+.10, top+.88, .15, bloom='#C64F86')
    bx = _lee_steps(mb, R, X+.45, -.35, -Y-1.18, -Y-.10, P, 1.75)
    dc_pot(mb, R, -X+.75, -Y-.36, P, .16, bloom='#D8603C'); lantern(mb, R, -.45, -Y-.32, P+1.95); lantern(mb, R, -X+.25, -Y-.42, 1.75); dc_pot(mb, R, -X-.05, -Y-1.4, 0, .2, bloom='#E8D9E0')
    with put(mb, -X, 0, 0, -90): _lee_creeper(mb, R, -.6, .3, 5.0, 0, '#C64F86', wall=(-Y, Y))
    _lee_chimney(mb, R, X-.55, 1.3, top+.5, zt+.65)
    return mb, [((-X-.15, -Y-.12, -1.), (X+.15, Y+.15, top+.9)), ((-X, -Y, zt), (X, Y, zt+.9)), *bx]


_LEE_W, _LEE_D = 4.5, 3.5                                                  # modulo di strada: lungo la curva di livello, dal ciglio al pendio


def _lee_flags(mb, R, x0, x1, y0, y1, z=0.):
    """Lastricato a pezzi irregolari su corsi sfalsati, con erba nelle fughe."""
    y = y0; r_ = 0; pts = []
    while y < y1-.05:
        d = min(R.uniform(.52, .80)*L3(1, 1.2, 2.2), y1-y); d = y1-y if y1-y-d < .25 else d; x = x0-(.35 if r_ % 2 else 0)*0; r_ += 1; first = True
        while x < x1-.05:
            w = R.uniform(.5, 1.1)*L3(1, 1.25, 2.4)*(.6 if first and r_ % 2 else 1); w = x1-x if x1-x-w < .28 else w; first = False
            with tint(mb, R.choice(('#C9B79C', '#BBA68C', '#D3C4AA', '#AE9C88', '#C2A98C'))): worn_slab(mb, R, x+.012, x+w-.012, y+.012, y+d-.012, z-R.uniform(0, .02), .14, .012)
            pts.append((x, y+R.uniform(0, d))); x += w
        y += d
    with tint(mb, '#8C7C62'): quad(mb, [(x0, y0, z-.045), (x1, y0, z-.045), (x1, y1, z-.045), (x0, y1, z-.045)], PLASTER, .6)
    for px, py in pts:
        for _ in range(L3(5, 2, 0)): blade(mb, R, (px+R.gauss(0, .02), py+R.gauss(0, .12), z-.03), R.uniform(.05, .16), L3(.02, .04, .1), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 3)), .75)


def _lee_street(kind):
    """Tratto di strada a mezza costa: lastricato in piano, muro di sostegno a valle col doccione che scarica l'acqua, parapetto (o varco per la scala)."""
    def go(R):
        mb = MB(); W, D = _LEE_W/2, _LEE_D/2; deep = -2.9
        _lee_flags(mb, R, -W, W, -D+.10, D)
        with put(mb, -W, -D, 0), tint(mb, _LEE_ST): stone_wall(mb, R, 2*W, -.10, z0=deep, d=.14, row=(.28, .46), wd=(.42, .95))
        for sg in (-1, 1):
            with put(mb, sg*W, -D if sg > 0 else D, 0, 90*sg), tint(mb, _LEE_ST): stone_wall(mb, R, 2*D, -.12, z0=deep*.7, d=.08, row=(.3, .46), wd=(.45, .95))
        n = L3(6, 4, 2)
        for i in range(n):                                                                        # copertina del ciglio
            dw_block(mb, R, (lerp(-W, W, (i+.5)/n), -D+.06, -.05), (2*W/n-.012, .50, .16), (_LEE_PALE, '#C2B39E', '#B8AA9A'))
        # doccione: l'acqua della cunetta esce dal muro
        dw_block(mb, R, (.9, -D-.30, -.55), (.26, .55, .14), (_LEE_PALE,)); dw_moss(mb, R, (.9, -D-.20, -.47), .10, .18, .04)
        with tint(mb, '#6F7F4E'): quad(mb, [(.80, -D-.165, -1.9), (1.02, -D-.165, -1.9), (1.0, -D-.165, -.62), (.82, -D-.165, -.62)], PLASTER, .8)
        boxes = [((-W, -D-.12, deep), (W, D, 0))]
        if kind != 'gate':
            k = L3(8, 5, 3); h = .52
            for r_ in range(2):
                for i in range(k): dw_block(mb, R, (lerp(-W, W, (i+.5)/k)+(.06 if r_ else 0), -D+.05, .03+h/2*(r_+.5)), (2*W/k-.012, .34, h/2-.008), _LEE_COLS)
            for i in range(L3(6, 4, 2)): m = L3(6, 4, 2); dw_block(mb, R, (lerp(-W, W, (i+.5)/m), -D+.05, h+.08), (2*W/m-.01, .44, .12), (_LEE_PALE, '#C2B39E'))
            if kind == 'rope':
                with tint(mb, _LEE_WOOD): [log(mb, R, (x, -D+.05, .4), (x+R.uniform(-.05, .05), -D+.03, 1.25), .075, .06, wob=.14) for x in (-W+.3, 0, W-.3)]
                for a, b in ((-W+.3, 0), (0, W-.3)): cord(mb, sag(Vector((a, -D+.04, 1.12)), Vector((b, -D+.04, 1.12)), .14), .028)
            else:
                dc_pot(mb, R, -1.3, -D+.05, h+.13, .16, bloom='#C64F86'); dc_pot(mb, R, 1.55, -D+.05, h+.13, .14, bloom='#E8D9E0')
            boxes.append(((-W, -D-.12, 0), (W, -D+.27, .95)))
            for x in (R.uniform(-1.8, -.8), R.uniform(1.3, 1.9)): dw_moss(mb, R, (x, -D+.02, h+.14), .2, .14, .05, tuft=6)
        # verde che ricade dal muro
        for _ in range(3 if kind != 'gate' else 1):
            x = R.uniform(-W+.3, W-.3); m = L3(26, 12, 4); l = R.uniform(.7, 1.6)
            for i in range(m): t = R.random(); ivy_leaf(mb, R, (x+R.gauss(0, .10+.12*t), -D-.20, .05-l*t), (R.gauss(0, .3), -1, .2), R.uniform(.10, .18), R.choice(IVY), back=False)
        for x in (-1.7, .2, 1.5): dw_tufts(mb, R, x+R.uniform(-.3, .3), D-.08, .0, 9, .26, .12)
        return mb, boxes
    return go


def _lee_climb(flights, W=2.0, band=2.0, arch=None, slope_rail=True):
    """Scala di pietra dritta a rampe: flights = [(y0, z0, y1, z1), ...] continue, i tratti piani sono pianerottoli. Sale verso +Y; band = quanto i fianchi scendono sotto i gradini."""
    ya, yb = flights[0][0], flights[-1][2]
    def S(y):
        for y0, z0, y1, z1 in flights:
            if y <= y1+1e-6: return lerp(z0, z1, min(1, max(0, (y-y0)/(y1-y0))))
        return flights[-1][3]
    def go(R):
        mb = MB(); w = W/2; t = .32
        for y0, z0, y1, z1 in flights:
            if z1-z0 < .05:
                m = max(1, round((y1-y0)/.6))
                for i in range(m):
                    for q in range(3): dw_block(mb, R, (lerp(-w, w, (q+.5)/3), lerp(y0, y1, (i+.5)/m), z0-.08), (W/3-.01, (y1-y0)/m-.01, .16), (_LEE_PALE, '#C6B49E', '#BDB0A0'))
                continue
            n = round((z1-z0)/.185)
            for i in range(n):
                a, b, z = lerp(y0, y1, i/n), lerp(y0, y1, (i+1)/n), lerp(z0, z1, (i+1)/n); m = R.choice((2, 3)) if C.lod < 2 else 1; cut = [-w]+sorted(lerp(-w, w, (q+1)/m)+R.uniform(-.14, .14) for q in range(m-1))+[w]
                with tint(mb, R.choice(('#CDBFAC', '#C2B09A', '#D3C4AA', '#B8AA9A'))):
                    for p, q in zip(cut, cut[1:]): worn_slab(mb, R, p+.008, q-.008, a-.04, b+.05, z, .24, .018)
                if C.lod < 2 and i % 3 == 0: [blade(mb, R, (R.choice((-1, 1))*R.uniform(w*.6, w), b-.02, z-.02), R.uniform(.08, .22), L3(.022, .045, .1), .6, R.uniform(0, 6.28), 1, .75) for _ in range(5)]
        for sg in (-1, 1):                                                                        # fianchi e parapetti: corsi orizzontali tagliati a gradoni
            x = sg*(w+t); up = .42
            def spans(p, q):                                                                      # dove il corso (p, q) sta fra i gradini meno `band` e il parapetto
                N = 160; ok = [S(lerp(ya, yb, i/N))+up >= q-.06 and S(lerp(ya, yb, i/N))-band <= q for i in range(N+1)]; out, s = [], None
                for i, o in enumerate(ok+[False]):
                    if o and s is None: s = i
                    if not o and s is not None: out.append((lerp(ya, yb, s/N), lerp(ya, yb, min(N, i)/N))); s = None
                if arch:
                    c, r, zs = arch; e = []
                    for a, b in out:
                        h_ = r if q < zs else math.sqrt(max(0, r*r-(p-zs)**2)) if p < zs+r else 0
                        e += [(a, b)] if h_ == 0 or b < c-h_ or a > c+h_ else [(u, v) for u, v in ((a, c-h_), (c+h_, b)) if v-u > .1]
                    out = e
                return [s_ if sg > 0 else (-s_[1], -s_[0]) for s_ in out]
            z0 = flights[0][1]-band if not arch else flights[0][1]-1.0
            with put(mb, x, 0, 0, 90*sg), tint(mb, _LEE_ST): rows_wall(mb, R, spans, z0, flights[-1][3]+up, .10, row=(.30, .42), wd=(.5, 1.05), back_=(.44, .38, .32))
            for y0, z0_, y1, z1 in flights:                                                       # copertina a conci inclinati e faccia interna
                k = max(1, round((y1-y0)/L3(.62, .8, 1.5))); v = Vector((0, y1-y0, z1-z0_)); xi = sg*w; xo = sg*(w+t+.02)
                for i in range(k): p = Vector((x-sg*t/2, y0, z0_+up)).lerp(Vector((x-sg*t/2, y1, z1+up)), (i+.5)/k); dw_block(mb, R, p, (t+.16, v.length/k-.008, .17), (_LEE_PALE, '#C2B39E', '#B8AA9A'), rx=math.degrees(math.atan2(v.z, v.y)))
                with tint(mb, _LEE_ST2):
                    q_ = [(xi, y0, z0_-.35), (xi, y1, z1-.35), (xi, y1, z1+up), (xi, y0, z0_+up)]; quad(mb, q_[::-1] if sg > 0 else q_, S_PAINT[1], .8, [(0, 0), (1, 0), (1, 1), (0, 1)])
                    if y0 == ya: q_ = [(xi, ya, z0_-.4), (xo, ya, z0_-.4), (xo, ya, z0_+up), (xi, ya, z0_+up)]; quad(mb, q_ if sg > 0 else q_[::-1], S_PAINT[2], .8, [(0, 0), (.4, 0), (.4, 1), (0, 1)])
            if slope_rail:
                k = max(3, round((yb-ya)/2.2)); P_ = []
                with tint(mb, _LEE_WOOD):
                    for i in range(k+1): y = lerp(ya+.2, yb-.2, i/k); log(mb, R, (sg*(w+t*.5), y, S(y)+.25), (sg*(w+t*.5)+R.uniform(-.04, .04), y, S(y)+1.10), .07, .055, wob=.14); P_.append(Vector((sg*(w+t*.5), y, S(y)+.98)))
                for a, b in zip(P_, P_[1:]): cord(mb, sag(a, b, .13), .026)
            if arch:
                c, r, zs = arch
                with put(mb, x, 0, 0, 90*sg), put(mb, sg*c, 0, 0), tint(mb, _LEE_PALE): voussoirs_front(mb, R, r, zs, -.03, L3(11, 9, 6), .28)
        if arch: c, r, zs = arch; [None for _ in (0,)]; mb_ = mb; \
            put_ = put(mb, -w-t, c, 0, 90); put_.__enter__(); arch_soffit(mb, 0, r, zs, -(W+2*t), 0, '#A89A8C', .7, .55); put_.__exit__(None, None, None)
        for y in (ya+.1, lerp(ya, yb, .4), lerp(ya, yb, .75)):
            for sg in (-1, 1): dw_moss(mb, R, (sg*(w+t*.5), y, S(y)+up-.02), .13, .22, .05, tuft=6)
        with tint(mb, _LEE_ST), put(mb, w+t, yb, 0, 180): stone_wall(mb, R, W+2*t, flights[-1][3]-.12, z0=flights[-1][3]-band, d=.06)
        boxes = []
        for y0, z0, y1, z1 in flights:
            boxes.append(((-w, y0, z0-(.9 if arch else band)), (w, y1, z1), z0, z1) if z1-z0 > .05 else ((-w, y0, z0-(.9 if arch else band)), (w, y1, z1)))
            boxes += [((sg*(w+t/2)-t/2, y0, z0-.5), (sg*(w+t/2)+t/2, y1, z1+1.0), z0+1.0, z1+1.0) for sg in (-1, 1)]
        if arch: c, r, zs = arch; boxes += [((-w-t, c+r, flights[0][1]-1.), (w+t, yb, flights[0][3]-.9)), ((-w-t, ya+1.4, flights[0][1]-1.), (w+t, c-r, flights[0][1]+.4))]
        return mb, boxes
    return go


LATE['coast_lee_tall'] = weathered(_lee_tall('slate', _LEE_PINK, 1), 1., 1.)
LATE['coast_lee_tall_b'] = weathered(_lee_tall('coppo', _LEE_PINK2, -1), 1., 1.)
LATE['coast_lee_long'] = weathered(_lee_long('coppo', _LEE_PINK, 1), 1., 1.)
LATE['coast_lee_long_b'] = weathered(_lee_long('slate', _LEE_PINK3, -1), 1., 1.)
LATE['coast_lee_corner'] = weathered(_lee_corner, 1., 1.)
LATE['coast_lee_shop'] = weathered(_lee_shop, 1., 1.)
LATE['coast_lee_altana'] = weathered(_lee_altana, 1., 1.)
LATE['coast_lee_street'] = weathered(_lee_street('pots'), .4, 1.)
LATE['coast_lee_street_rope'] = weathered(_lee_street('rope'), .4, 1.)
LATE['coast_lee_street_gate'] = weathered(_lee_street('gate'), .4, 1.)
# scala fra due strade: 4,4 m di salita su 7,5 (origine al piede); scala grande dal porto alla prima strada, su un arco
LATE['coast_lee_steps'] = weathered(_lee_climb([(0, 0, 3.4, 2.0), (3.4, 2.0, 4.1, 2.0), (4.1, 2.0, 7.5, 4.4)], 2.0, 1.9), .5, 1.)
LATE['coast_lee_climb'] = weathered(_lee_climb([(0, 0, 5.2, 4.0), (5.2, 4.0, 6.4, 4.0), (6.4, 4.0, 12.4, 8.6)], 2.1, 4.9, arch=(5.0, .9, 1.35)), .5, 1.)
BARE.update(('coast_lee_street', 'coast_lee_street_rope', 'coast_lee_street_gate', 'coast_lee_steps', 'coast_lee_climb'))
