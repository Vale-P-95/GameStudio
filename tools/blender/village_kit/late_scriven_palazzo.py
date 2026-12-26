# ---------- Scrivenhold, tavola 07: palazzo della Cancelleria in fondo al viale. Corpo centrale con portico e timpano, ali con mansarda e abbaini,
# padiglioni d'angolo sporgenti, torre dell'orologio a gradoni con lanterna e guglia. Misure vere (scala 1), fronte verso -Y; il quadrante e' hold_chancellery_clock.
_PZ_N = [0]
_PZ_F1, _PZ_F2, _PZ_TOP = 6.2, 11.6, 16.2                                    # piano nobile, secondo piano, sotto il cornicione
_pz_src = open(f"{HERE}/archive.py").read()
_pz_src = _pz_src[_pz_src.index("        lopening(mb, R, 0, 1.55, -.3, 3.3, True, 1.25"):_pz_src.index("        for i, (r, d, k) in enumerate(((1.82, .26, 1.10)")]
exec(compile("def _pz_portal(mb, R):\n    if True:\n" + _pz_src, "_pz_portal", "exec"), globals())   # androne acceso, ante di quercia e lunetta della tavola 205


def _pz_lit(share):
    """Vero se la prossima finestra e' accesa: conta le finestre invece di usare R, cosi' ogni modello ha accese le stesse e da vicino nessuna cambia."""
    _PZ_N[0] += 1; return random.Random(4071+_PZ_N[0]*37).random() < share


def _pz_glass(mb, f0):
    """lopening posa il vetro girato verso l'interno: qui si volta verso chi guarda."""
    for i in range(f0, len(mb.f)):
        if mb.m[i] != LIME and len(mb.f[i]) > 5: mb.f[i], mb.uv[i] = mb.f[i][::-1], mb.uv[i][::-1]


def _pz_arch(mb, R, cx, hw, sill, zs, depth, ring):
    """Finestrone ad arco acceso, con gli stessi listelli a ogni distanza."""
    f0 = len(mb.f); lopening(mb, R, cx, hw, sill, zs, True, depth, ring, False); _pz_glass(mb, f0); y = depth-.07; b = .045+.02*hw
    with tint(mb, '#4A3528'):
        for x0, x1, z0, z1 in [(cx-b/2, cx+b/2, sill, zs+hw), (cx-hw, cx+hw, zs-b, zs+b)]+[(cx-hw, cx+hw, lerp(sill, zs, q)-b/2, lerp(sill, zs, q)+b/2) for q in (.33, .66)]+[(cx+s_*hw*.5-b/2, cx+s_*hw*.5+b/2, sill, zs+hw*.86) for s_ in (-1, 1)]:
            quad(mb, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], PLASTER, 1.)


def _pz_banner(mb, R, x, y, z, s_):
    """Stendardo dell'Archivio; da lontano lo stesso drappo in poche facce."""
    if C.lod < 2: merge(mb, archive_banner(R)[0], x, y, z, 0, s_); return
    with put(mb, x, y-.34*s_, z, s=s_):
        w, h = 1.25, 4.2
        for q in (1, -1):
            with tint(mb, AWAX): p = [(-w/2, .01*-q, -h), (0, .01*-q, -h+.34), (w/2, .01*-q, -h), (w/2, .01*-q, 0), (-w/2, .01*-q, 0)]; mb.add(p, [(4, 0, 1), (4, 1, 3), (3, 1, 2)] if q > 0 else [(1, 0, 4), (3, 1, 4), (2, 1, 3)], [uv(PLASTER, .5, .5)]*5, [.85, .9, .95, 1., 1.], smooth=False)
        with tint(mb, KIRON): rod(mb, R, (-w/2-.22, 0, .04), (w/2+.22, 0, .04), .032); [rod(mb, R, (q*(w/2+.10), .34, .04), (q*(w/2+.10), 0, .04), .026) for q in (-1, 1)]
        with tint(mb, KGOLD):
            for x0, x1, z0, z1 in ((-w/2+.05, -w/2+.10, -h+.1, -.05), (w/2-.10, w/2-.05, -h+.1, -.05)): quad(mb, [(x0, -.03, z0), (x1, -.03, z0), (x1, -.03, z1), (x0, -.03, z1)], PLASTER, 1.)
        with put(mb, 0, -.03, -h*.36, 0, 90), tint(mb, '#C98A60'): lathe(mb, [(w*.34, 0, 1.), (0, .02, 1.1)], PLASTER, n=8)


def _pz_chimney(mb, x, y, z0, z1):
    """Camino di calcare con zoccolo, cappello e tre comignoli."""
    _pz_box(mb, x-.75, x+.75, y-.42, y+.42, z0, z1, .96, "fblr"); _pz_box(mb, x-.92, x+.92, y-.59, y+.59, z1, z1+.22, 1.08, "fblrtu"); _pz_box(mb, x-.84, x+.84, y-.51, y+.51, z1-.75, z1-.6, 1.04, "fblrtu")
    for q in (-.48, 0, .48):
        with put(mb, x+q, y, z1+.2), tint(mb, '#C9744E'): lathe(mb, [(.16, 0, .8), (.13, .45, 1), (.18, .52, 1.1), (0, .52, .3)], PLASTER, n=L3(9, 7, 5))


def _pz_box(mb, x0, x1, y0, y1, z0, z1, k=1., f="flrtu"):
    """Scatola di calcare con le sole facce in vista: f fronte, b retro, l, r fianchi, t sopra, u sotto."""
    if "f" in f: lface(mb, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], k)
    if "b" in f: lface(mb, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], k*.9)
    if "l" in f: lface(mb, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], k*.92, 'yz')
    if "r" in f: lface(mb, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], k*.92, 'yz')
    if "t" in f: lface(mb, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], k*1.06, 'xy')
    if "u" in f: lface(mb, [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], k*.58, 'xy')


def _pz_ring(mb, plan, z, steps, sides="fblr", k=1.05):
    """Cornice attorno a una pianta: lastre intere sovrapposte (altezza, sporgenza), cosi' gli angoli girano senza giunte."""
    x0, x1, y0, y1 = plan
    for i, (h, d) in enumerate(steps):
        l, r = (d if "l" in sides else 0), (d if "r" in sides else 0)
        _pz_box(mb, x0-l, x1+r, y0-d, y1+d, z, z+h, k+.03*(i % 2), sides+"tu"); z += h


def _pz_wall(mb, x0, x1, z0, z1, cols, k=1.):
    """Muro sul piano y = 0 con vani rettangolari: cols = [(centro, mezza luce, [(davanzale, architrave), ...])]."""
    q = lambda a, b, c, d: lface(mb, [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], k) if b-a > .001 and d-c > .001 else None
    at = x0
    for cx, hw, ops in sorted(cols):
        q(at, cx-hw, z0, z1); at = cx+hw; low = z0
        for sill, top in sorted(ops): q(cx-hw, cx+hw, low, sill); low = top
        q(cx-hw, cx+hw, low, z1)
    q(at, x1, z0, z1)


def _pz_win(mb, R, cx, hw, sill, top, lit, crown=""):
    """Finestra incassata di 42 cm: spallette in ombra, vetri, croce di legno, stipiti, davanzale e cappello che fa ombra."""
    d = .42; h = top-sill
    for (xa, za), (xb, zb), ax in (((cx-hw, sill), (cx-hw, top), 'yz'), ((cx-hw, top), (cx+hw, top), 'xy'), ((cx+hw, top), (cx+hw, sill), 'yz'), ((cx+hw, sill), (cx-hw, sill), 'xy')):
        lface(mb, [(xa, d, za), (xb, d, zb), (xb, 0, zb), (xa, 0, za)], .58 if za+zb > 2*sill+.1 else .9, ax)
    with tint(mb, '#FFC45C' if lit else '#27304E'):
        mb.add([(cx-hw, d, sill), (cx+hw, d, sill), (cx+hw, d, top), (cx-hw, d, top)], [(0, 1, 2, 3)], [uv(LITC if lit else PLASTER, *q) for q in ((.3, .3), (.7, .3), (.6, .6), (.4, .6))], [.86, .92, 1.1, 1.05], smooth=False)
    with tint(mb, '#4A3A34'):
        for x0, x1, z0, z1 in ((cx-.05, cx+.05, sill, top), (cx-hw, cx+hw, sill+h*.66, sill+h*.66+.10)):
            quad(mb, [(x0, d-.05, z0), (x1, d-.05, z0), (x1, d-.05, z1), (x0, d-.05, z1)], PLASTER, 1.)
        if C.lod < 2:
            for x0, x1, z0, z1 in [(cx-hw, cx-hw+.09, sill, top), (cx+hw-.09, cx+hw, sill, top), (cx-hw, cx+hw, sill, sill+.12), (cx-hw, cx+hw, top-.09, top)]+[(cx-hw, cx+hw, sill+h*q, sill+h*q+.045) for q in (.24, .45)]+[(cx+s_*hw*.5-.022, cx+s_*hw*.5+.022, sill, top) for s_ in (-1, 1)]:
                quad(mb, [(x0, d-.04, z0), (x1, d-.04, z0), (x1, d-.04, z1), (x0, d-.04, z1)], PLASTER, .95)
    for sg in (-1, 1): _pz_box(mb, *sorted((cx+sg*hw, cx+sg*(hw+.20))), -.12, 0, sill, top, 1.06, "flr")
    _pz_box(mb, cx-hw-.20, cx+hw+.20, -.14, 0, top, top+.24, 1.10, "flru")
    _pz_box(mb, cx-hw-.32, cx+hw+.32, -.26, 0, sill-.18, sill, 1.10)
    if crown:
        _pz_box(mb, cx-hw-.36, cx+hw+.36, -.40, 0, top+.24, top+.42, 1.12)
        if C.lod < 2:
            for sg in (-1, 1): _pz_box(mb, cx+sg*(hw+.18)-.09, cx+sg*(hw+.18)+.09, -.26, 0, top-.18, top+.24, 1.0, "flru")
    if crown == "tri":
        w, a, b = hw+.36, top+.42, top+.95
        lface(mb, [(cx-w+.1, -.16, a), (cx+w-.1, -.16, a), (cx, -.16, b-.05)], .9)
        for sg in (-1, 1):
            p = [(cx+sg*w, -.40, a), (cx, -.40, b), (cx, 0, b), (cx+sg*w, 0, a)]; lface(mb, p if sg < 0 else p[::-1], 1.14, 'xy')
            p = [(cx+sg*w, -.40, a), (cx, -.40, b-.16), (cx, -.40, b)]; lface(mb, p if sg < 0 else p[::-1], 1.10)
            p = [(cx+sg*w, -.16, a), (cx, -.16, b-.16), (cx, -.40, b-.16), (cx+sg*w, -.40, a)]; lface(mb, p if sg < 0 else p[::-1], .6, 'xy')


def _pz_pilaster(mb, x, w, d, z0, z1, k=1.05):
    """Lesena con base e capitello."""
    _pz_box(mb, x-w/2, x+w/2, -d, 0, z0+.35, z1-.5, k, "flr")
    _pz_box(mb, x-w/2-.08, x+w/2+.08, -d-.08, 0, z0, z0+.35, k+.04)
    _pz_box(mb, x-w/2-.05, x+w/2+.05, -d-.05, 0, z1-.62, z1-.5, k+.05); _pz_box(mb, x-w/2-.12, x+w/2+.12, -d-.12, 0, z1-.36, z1, k+.08); _pz_box(mb, x-w/2, x+w/2, -d, 0, z1-.5, z1-.36, k-.1, "flr")


def _pz_front(mb, R, w, bays, rich=True, skip=(), upper=True, lights=.8):
    """Un tratto di facciata sul piano y = 0, da x 0 a w: bugnato al piano terra e tre ordini di finestre. skip = tratto lasciato libero al portone."""
    hw = (.66, .72, .62); ops = ((1.9, 4.7), (7.3, 10.3), (12.6, 14.8))
    tr = [(0, w)] if not skip else [(0, skip[0]), (skip[1], w)]
    for a, b in tr:
        cols = [c for c in bays if a < c < b]
        for i, (z0, z1) in enumerate(((-.3, _PZ_F1), (_PZ_F1, _PZ_F2), (_PZ_F2, _PZ_TOP))): _pz_wall(mb, a, b, z0, z1, [(c, hw[i], [ops[i]]) for c in cols] if i < 2 or upper else [], 1. if rich else .9)
        if rich:                                                              # bugnato: corsi staccati da una fuga, interrotti dalle finestre
            n = L3(9, 9, 1)
            for j in range(n):
                z0, z1 = lerp(.95, _PZ_F1-.05, j/n), lerp(.95, _PZ_F1-.05, (j+1)/n)-(.07 if n > 1 else 0); at = a
                blocked = [c for c in cols if z1 > ops[0][0]-.25 and z0 < ops[0][1]+.3]
                for c in blocked+[None]:
                    e = b if c is None else c-hw[0]-.22
                    if e-at > .05: _pz_box(mb, at, e, -.09, 0, z0, z1, .97+.05*(j % 2), "flrt" + ("u" if n > 1 else ""))
                    at = 0 if c is None else c+hw[0]+.22
    for n, c in enumerate(bays):
        for i in range(3 if upper else 2): _pz_win(mb, R, c, hw[i], *ops[i], _pz_lit(lights if i < 2 else lights*.8), ("", "tri" if n % 2 else "flat", "")[i] if rich else "")


def _pz_body(mb, plan, sides="fblr", dent="f"):
    """Zoccolo, marcapiani e cornicione con dentelli di un corpo del palazzo."""
    x0, x1, y0, y1 = plan
    _pz_ring(mb, plan, -.3, ((1.1, .16), (.12, .22)), sides); _pz_ring(mb, plan, _PZ_F1-.02, ((.16, .16), (.20, .30)), sides); _pz_ring(mb, plan, _PZ_F2, ((.22, .18),), sides)
    _pz_ring(mb, plan, _PZ_TOP, ((.30, .16), (.22, .34), (.16, .62), (.16, .74)), sides)
    if C.lod < 2:
        n = round((x1-x0)/.62)
        for i in range(n): x = lerp(x0-.2, x1+.2, (i+.5)/n); _pz_box(mb, x-.13, x+.13, y0-.52, y0-.30, _PZ_TOP+.30, _PZ_TOP+.52, 1.0, "flr")


def _pz_roof(mb, R, x, y, a, b, h, inset, top, ends=True):
    """Mansarda d'ardesia: falda ripida e concava, cordolo di piombo e cappello basso. ends = falesata anche sui fianchi."""
    z = _PZ_TOP+.62; ta = a-inset if ends else a; s_ = dict(sides=(0, 1, 2, 3) if ends else (0, 2))
    with put(mb, x, y, 0):
        swept_hip(mb, R, a, b, .55, z, h, ta, b-inset, AROOF, .10 if ends else 0, su=.72, sv=.58, **s_)
        with tint(mb, '#7C8794'):
            for x0, x1, y0, y1 in ((-ta-.05, ta+.05, -b+inset-.12, -b+inset+.12), (-ta-.05, ta+.05, b-inset-.12, b-inset+.12))+(((-ta-.12, -ta+.12, -b+inset, b-inset), (ta-.12, ta+.12, -b+inset, b-inset)) if ends else ()): cut_box(mb, x0, x1, y0, y1, z+h+.32, .24, 1., .03)
        tb = b-inset; along = not ends or ta > tb; L = (ta-tb*.8 if ends else ta) if along else tb-ta*.8                                # il colmo corre lungo il lato maggiore: mezza lunghezza L
        swept_hip(mb, R, ta, tb, .06, z+h+.02, top, L if along else .06, .06 if along else L, AROOF, 0, su=.80, sv=.70, **s_)
        with tint(mb, '#7C8794'): e = L+(.12 if ends else 0); cut_box(mb, *((-e, e, -.15, .15) if along else (-.15, .15, -e, e)), z+h+top+.32, .22, 1., .03)   # colmo di piombo: chiude la fessura fra le due falde e regge pinnacoli e aste


def _pz_dormer(mb, R, x, y, lit):
    """Abbaino sulla falda ripida: davanzale sopra la gronda, finestra intera in vista."""
    with put(mb, x, y, _PZ_TOP+1.55, s=1.42): hold_dormer(mb, R, 0, 0, 0, 0, 1.12, 1.35, lit)


def _pz_column(mb, x, y, z0, z1, r=.52):
    """Colonna gigante di calcare: plinto, toro, fusto rastremato, collarino e capitello."""
    n = L3(18, 12, 8); H = z1-z0; m = n+1
    _pz_box(mb, x-r-.16, x+r+.16, y-r-.16, y+r+.16, z0, z0+.30, 1.08, "fblrt")
    fat = lambda h: r*(1-.03*h/(H*.45)) if h < H*.45 else r*lerp(.97, .84, (h-H*.45)/(H*.55-.95)); a, b = .70, H-.95
    parts = [[(r+.13, .30, .8), (r+.13, .48, 1.05), (r+.02, .58, .8), (r, .70, 1.)]]+[[(fat(lerp(a, b, k/5)), lerp(a, b, k/5), .93), (fat(lerp(a, b, (k+.12)/5)), lerp(a, b, (k+.12)/5), 1.03), (fat(lerp(a, b, (k+1)/5)), lerp(a, b, (k+1)/5), 1.)] for k in range(5)]+[[(r*.84+.07, H-.95, 1.1), (r*.84+.07, H-.83, .9), (r*.84, H-.80, .85), (r*.86, H-.55, 1.), (r+.10, H-.30, 1.1)]]
    for k, prof in enumerate(parts):                                          # ogni rocchio prende un solo concio della superficie, ingrandito: niente fughe sul fusto
        if C.lod == 2: prof = [prof[0], prof[-1]] if k < 6 else [prof[0], prof[3], prof[4]]
        h0, h1 = prof[0][1], prof[-1][1]; u0, v0 = ((.168, .512), (.366, .388), (.168, .388))[k % 3]
        mb.add([(x+q*math.cos(2*math.pi*i/n-math.pi/2), y+q*math.sin(2*math.pi*i/n-math.pi/2), z0+h) for q, h, _ in prof for i in range(m)], [(e*m+i, e*m+i+1, (e+1)*m+i+1, (e+1)*m+i) for e in range(len(prof)-1) for i in range(n)],
               [(u0+.08*(1-abs(2*i/n-1)), v0+.038*(h-h0)/(2. if k in (0, 6) else h1-h0)) for _, h, _ in prof for i in range(m)], [c for *_, c in prof for _ in range(m)], LIME, smooth=True)
    _pz_box(mb, x-r-.18, x+r+.18, y-r-.18, y+r+.18, z1-.30, z1, 1.1, "fblru")


def _pz_urn(mb, x, y, z, s=1.):
    """Pilastrino con palla, sui cantoni."""
    with put(mb, x, y, z, s=s):
        _pz_box(mb, -.34, .34, -.34, .34, 0, .9, 1.04, "fblr"); _pz_box(mb, -.44, .44, -.44, .44, .9, 1.06, 1.12, "fblrtu")
        n = L3(10, 8, 6); prof = [(.16, 1.06), (.12, 1.2), (.36, 1.5), (.30, 1.82), (.05, 2.05), (0, 2.35)]
        vs = [(q*math.cos(2*math.pi*i/n), q*math.sin(2*math.pi*i/n), h) for q, h in prof for i in range(n+1)]; m = n+1
        mb.add(vs, [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(len(prof)-1) for i in range(n)], [(v[0]/TILE+v[1]/TILE, v[2]/TILE) for v in vs], [1.08]*len(vs), LIME, smooth=True)


def pz_palace(R):
    """Palazzo della Cancelleria, 46 m di fronte e 17 m alla gronda; la guglia sta a 52 m."""
    _PZ_N[0] = 0; mb = MB(); cy, cb = -5.0, 4.0; wy = 3.5; px0, px1, py0, py1 = 16.0, 22.95, -5.6, 4.2; cx = 7.2
    # corpo centrale: portone al piano terra, finestrone ad arco al piano nobile, finestre fra le colonne
    first = len(mb.f)
    with put(mb, -cx, cy, 0):
        _pz_front(mb, R, 2*cx, (cx-3.7, cx+3.7), True, (cx-1.9, cx+1.9), False, 1.)
        for x in (.45, cx-5.4, cx-1.95, cx+1.95, cx+5.4, 2*cx-.45): _pz_pilaster(mb, x, .8 if x not in (cx-5.4, cx+5.4) else .5, .24, _PZ_F1+.34, _PZ_TOP)
    with put(mb, 0, cy, 0):
        lwall(mb, -1.9, 1.9, .45, _PZ_F1, [(0, 1.55, [(.45, 4.05)])]); lwall(mb, -1.9, 1.9, _PZ_F1, _PZ_TOP, [(0, 1.05, [(6.95, 9.4)])])
        _pz_arch(mb, R, 0, 1.05, 6.95, 9.4, .5, .26)
        with put(mb, 0, 0, .75): f0 = len(mb.f); _pz_portal(mb, R); _pz_glass(mb, f0)
    seen = {i for f, m in zip(mb.f[first:], mb.m[first:]) if m == LIME for i in f}   # sotto il portico la pietra sta in ombra: le colonne si staccano dal muro
    for i in seen:
        z = mb.v[i].z
        if z < 11.3: mb.c[i] = tuple(q*lerp(.74, .50, max(0, min(1, z/10.9))) for q in mb.c[i])
    body = (-cx, cx, cy, cb)
    _pz_ring(mb, body, _PZ_F1-.02, ((.16, .16), (.20, .30)), "fblr"); _pz_ring(mb, body, _PZ_F2, ((.22, .18),), "fblr")
    for a, b in ((-cx, -1.9), (1.9, cx)): _pz_box(mb, a-(.16 if a < 0 else 0), b+(.16 if b > 2 else 0), cy-.16, cb, -.3, .92, 1.04, "flrt")
    _pz_ring(mb, body, _PZ_TOP, ((.30, .16), (.22, .34), (.16, .62), (.16, .74)))
    for sg in (-1, 1):                                                        # risvolti del corpo centrale e dei padiglioni
        with put(mb, sg*cx, cy if sg > 0 else -wy, 0, 90*sg): _pz_wall(mb, 0, -cy-wy, -.3, _PZ_TOP, [], .95)
        with put(mb, sg*cx, wy if sg > 0 else cb, 0, 90*sg): _pz_wall(mb, 0, cb-wy, -.3, _PZ_TOP, [], .9)
        # ala: tre campate
        a, b = (cx, px0) if sg > 0 else (-px0, -cx); w = b-a; bays = [w*(i+.5)/3 for i in range(3)]
        with put(mb, a, -wy, 0):
            _pz_front(mb, R, w, bays)
            for x in (w/3, 2*w/3): _pz_pilaster(mb, x, .55, .16, _PZ_F1+.34, _PZ_TOP)
        with put(mb, b, wy, 0, 180): _pz_front(mb, R, w, bays, False, (), True, .45)
        _pz_body(mb, (a, b, -wy, wy), "fb"); _pz_roof(mb, R, (a+b)/2, 0, w/2+1.7, wy, 3.3, 1.35, 1.2, False)
        for x in bays: _pz_dormer(mb, R, a+x, -wy-.12, _pz_lit(.7))
        _pz_chimney(mb, sg*13.1, 1.5, _PZ_TOP+3.4, _PZ_TOP+7.0)
        # padiglione d'angolo, sporge di due metri
        a, b = (px0, px1) if sg > 0 else (-px1, -px0); w = b-a
        for x, y, rz, wl, bays, rich in ((a, py0, 0, w, (w*.27, w*.73), True), (b, py0, 90, py1-py0, (2.4, 4.9, 7.4), sg > 0), (b, py1, 180, w, (w*.27, w*.73), False), (a, py1, -90, py1-py0, (2.4, 4.9, 7.4), sg < 0)):
            inner = (rz == 90) != (sg > 0) and rz in (90, -90)
            with put(mb, x, y, 0, rz):
                if inner: _pz_wall(mb, 0, wl, -.3, _PZ_TOP, [], .95)
                else: _pz_front(mb, R, wl, bays, rz == 0, (), True, .85 if rz == 0 else .5)
                if rz == 0: [_pz_pilaster(mb, q, .9, .24, _PZ_F1+.34, _PZ_TOP) for q in (.5, w-.5)]; _pz_pilaster(mb, w/2, .7, .22, _PZ_F1+.34, _PZ_TOP)
        _pz_body(mb, (a, b, py0, py1)); yc = (py0+py1)/2
        _pz_roof(mb, R, (a+b)/2, yc, w/2, (py1-py0)/2, 5.0, 1.55, 1.7)
        for x in (a+w*.27, a+w*.73): _pz_dormer(mb, R, x, py0-.12, True)
        for y in (yc-1.6, yc+1.6):
            with put(mb, (a+b)/2, y, _PZ_TOP+7.45), tint(mb, KGOLD): lathe(mb, [(.10, -.3, .8), (.07, .3, 1), (.20, .55, 1.15), (.06, .8, 1), (0, 1.5, 1.1)], PLASTER, n=L3(10, 7, 5))
    with put(mb, cx, cb, 0, 180): _pz_front(mb, R, 2*cx, (2.2, 5.6, 8.8, 12.2), False, (), True, .4)
    # stendardi rossi sulle lesene delle ali, come ai piedi del palazzo nella tavola
    for x in (-13.07, -10.13, 10.13, 13.07): _pz_banner(mb, R, x, -wy-.18, 11.15, .8)
    # portico: tre gradini, sei colonne a coppie, trabeazione e timpano
    yf, hx = -9.75, 7.4; n = 3
    _pz_box(mb, -hx, hx, yf, cy, -.3, .45, 1.02, "flrt")
    for i in range(n-1): _pz_box(mb, -hx, hx, yf-.45*(n-1-i), yf-.45*(n-2-i), -.3, .15*(i+1), 1.04+.03*i, "ft")
    for sg in (-1, 1): _pz_box(mb, *sorted((sg*hx, sg*(hx+.62))), yf-1.0, cy, -.3, .85, 1.04, "flrt"); _pz_urn(mb, sg*(hx+.31), yf-.62, .85, .8)
    for sg in (-1, 1):
        for x in (2.5, 4.9, 6.4): _pz_column(mb, sg*x, -8.95, .45, 10.9)
    _pz_ring(mb, (-7.0, 7.0, -9.45, cy-.1), 10.9, ((.42, 0), (.34, .07), (.62, 0), (.16, .22), (.18, .48)), "flr", 1.03)
    if C.lod < 2: [_pz_box(mb, lerp(-7.1, 7.1, (i+.5)/22)-.14, lerp(-7.1, 7.1, (i+.5)/22)+.14, -9.72, -9.45, 12.06, 12.28, 1., "flr") for i in range(22)]
    z0, hp, hw = 12.62, 2.9, 7.48
    lface(mb, [(-hw+.3, -9.42, z0), (hw-.3, -9.42, z0), (0, -9.42, z0+hp-.1)], .92); an = math.degrees(math.atan2(hp, hw)); L = math.hypot(hp, hw)
    for sg in (-1, 1):
        with put(mb, sg*hw, 0, z0, 0, 0, an if sg > 0 else -an):
            _pz_box(mb, *((-L, 0) if sg > 0 else (0, L)), -9.93, -9.35, 0, .20, 1.08, "flru"); _pz_box(mb, *((-L-.05, .12) if sg > 0 else (-.12, L+.05)), -10.08, -9.35, .20, .40, 1.14, "flrtu")
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, -9.38, cy+.4, hw, z0+.10, z0+hp+.12, HROOF, board=(0, 0))
    merge(mb, archive_medallion(R)[0], 0, -9.44, z0+1.12, 0, .82)
    for x in (-3.7, 3.7, 0): cord(mb, [Vector((x, -7.3, 10.9)), Vector((x, -7.3, 5.6))], .025, '#3A3A40'); lantern(mb, R, x, -7.3, 5.6)
    # torre: tre ordini che si restringono, poggiata sui muri del corpo centrale
    _pz_roof(mb, R, 0, (cy+cb)/2, cx, (cb-cy)/2, 3.3, 1.5, .9)
    ty = -.5
    def stage(h):
        for x, y, rz, wl in face_sides(-h, h, ty-h, ty+h):
            with put(mb, x, y, 0, rz): yield wl
    h = 4.2; plan = (-h, h, ty-h, ty+h)                                       # primo ordine: dado con occhi di bue
    for wl in stage(h):
        _pz_wall(mb, 0, wl, _PZ_TOP+.4, 22.7, []); [_pz_pilaster(mb, q, .9, .18, 18.6, 22.7) for q in (.5, wl-.5)]
        with put(mb, wl/2, -.02, 21.15, 0, 90):
            with tint(mb, '#FFC45C'): lathe(mb, [(.62, .02, 1.), (0, .03, 1.1)], LITC, n=L3(18, 12, 8))
            with tint(mb, '#D8D0C2'): lathe(mb, [(.90, 0, .8), (.88, .16, 1.1), (.66, .16, 1.1), (.60, .02, .6)], PLASTER, n=L3(18, 12, 8))
    _pz_ring(mb, plan, 22.7, ((.22, .14), (.20, .34), (.20, .60)))
    for sx in (-1, 1): [_pz_urn(mb, sx*(h-.12), ty+sy*(h-.12), 23.3, .95) for sy in (-1, 1)]
    h = 3.45; plan = (-h, h, ty-h, ty+h)                                      # secondo ordine: arco acceso sotto, quadrante sopra
    _pz_ring(mb, plan, 23.3, ((.55, .16),))
    for wl in stage(h):
        c = wl/2; lwall(mb, 0, wl, 23.3, 33.0, [(c, .85, [(24.5, 26.3)])]); _pz_arch(mb, R, c, .85, 24.5, 26.3, .5, .24)
        for x in (.45, wl-.45): _pz_pilaster(mb, x, .8, .20, 23.85, 33.0)
    _pz_ring(mb, plan, 27.55, ((.16, .10), (.16, .24))); _pz_ring(mb, plan, 33.0, ((.24, .16), (.20, .36), (.22, .66)))
    with put(mb, 0, ty, 0):
        swept_hip(mb, R, h, h, .55, 33.45, 3.2, 2.0, 2.0, AROOF, .22, su=.52, sv=.44)
        [_pz_urn(mb, sx*(h+.12), sy*(h+.12), 33.66, .95) for sx in (-1, 1) for sy in (-1, 1)]
    h = 1.95; plan = (-h, h, ty-h, ty+h)                                      # lanterna accesa e guglia
    _pz_ring(mb, plan, 36.55, ((.42, .22),))
    for wl in stage(h):
        lwall(mb, 0, wl, 36.9, 41.2, [(wl/2, .72, [(37.7, 39.6)])]); _pz_arch(mb, R, wl/2, .72, 37.7, 39.6, .35, .18)
        for x in (.28, wl-.28): _pz_pilaster(mb, x, .46, .12, 36.97, 41.2)
    _pz_ring(mb, plan, 41.2, ((.18, .14), (.18, .38)))
    with put(mb, 0, ty, 0):
        swept_hip(mb, R, h, h, .42, 41.35, 8.2, .06, .06, AROOF, .22, su=.48, sv=.44)
        with tint(mb, KGOLD): lathe(mb, [(.16, 49.3, .8), (.10, 49.7, 1), (.30, 50.0, 1.15), (.10, 50.3, 1), (.04, 50.4, .9), (.03, 52.4, 1), (0, 52.5, 1)], PLASTER, n=L3(12, 8, 6))
        with tint(mb, KGOLD):
            for s_ in (1, -1): p = [(.04, .01*s_, 51.3), (1.05, .01*s_, 51.62), (.80, .01*s_, 51.85), (1.05, .01*s_, 52.08), (.04, .01*s_, 52.2)]; mb.add(p, [(0, 1, 2, 3, 4) if s_ < 0 else (4, 3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*5, [1.]*5, smooth=False)
    for sg in (-1, 1):                                                        # aste con banderuola sui colmi delle ali
        with put(mb, sg*11.6, 0, 20.9):
            with tint(mb, KIRON): rod(mb, R, (0, 0, 0), (0, 0, 5.6), .05)
            with tint(mb, KGOLD): lathe(mb, [(0, 5.5, .9), (.13, 5.65, 1.1), (0, 5.82, 1)], PLASTER, n=6)
            with tint(mb, AWAX):
                for q in (1, -1): f = [(.05, .01*-q, 4.1), (1.0, .10+.01*-q, 4.15), (1.9, -.05+.01*-q, 4.62), (1.0, .10+.01*-q, 5.2), (.05, .01*-q, 5.4)]; mb.add(f, [(0, 1, 3), (0, 3, 4), (1, 2, 3)] if q > 0 else [(3, 1, 0), (4, 3, 0), (3, 2, 1)], [uv(PLASTER, .5, .5)]*5, [.9, 1.05, .95, 1.05, .9], smooth=False)
    hidden_tuft(mb, R, 0, 1.0)
    box = [((-cx, cy+1.25, -.3), (cx, cb, _PZ_TOP+.7)), ((-cx, cy, -.3), (-1.55, cy+1.25, _PZ_TOP+.7)), ((1.55, cy, -.3), (cx, cy+1.25, _PZ_TOP+.7)), ((-1.55, cy, 5.6), (1.55, cy+1.25, _PZ_TOP+.7)), ((-1.55, cy, -.3), (1.55, cy+1.25, .45)),
           ((-hx, yf, -.3), (hx, cy, .45)), ((-hx, yf-1.35, -.3), (hx, yf, 0), 0., .45), ((-7.0, -9.45, 10.9), (7.0, cy, 13.4)), ((-4.2, ty-4.2, 16.5), (4.2, ty+4.2, 23.3)), ((-3.45, ty-3.45, 23.2), (3.45, ty+3.45, 33.6)), ((-1.95, ty-1.95, 33.5), (1.95, ty+1.95, 41.6))]
    for sg in (-1, 1):
        span = lambda a, b: tuple(sorted((sg*a, sg*b)))
        for (a, b), y0, y1, z1 in ((span(cx, px0), -wy, wy, _PZ_TOP+.7), (span(px0, px1), py0, py1, _PZ_TOP+.7), (span(hx, hx+.62), yf-1.0, cy, .85)): box.append(((a, y0, -.3), (b, y1, z1)))
        for x in (2.5, 4.9, 6.4): box.append(((sg*x-.5, -9.45, .3), (sg*x+.5, -8.45, 10.9)))
    return mb, box


LATE["hold_chancellery"] = pz_palace
