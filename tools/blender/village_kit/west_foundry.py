# ---------- Scrivenhold ovest, la fonderia di cere e sigilli (tavola 6): officina aperta con forno e camino, calderoni di cera,
# rastrelliera di candele e bastoni di ceralacca, banco dei sigilli con le matrici, torchio, canale di colata. Calcare chiaro,
# ardesia blu, quercia, rame e ferro. Il bagliore e' solo la cella accesa dell'atlante (nessuna luce aggiunta).
WF_RED, WF_AMBER, WF_CREAM = '#A02E2C', '#E0A23C', '#EAD9A8'
WF_COPPER, WF_BRASS, WF_BRICK, WF_SOOT = '#B06A3C', '#C9A050', '#A9553A', '#3A302C'

def wf_glow(mb, pts, col='#FFC45C', us=.6, k=1.):
    """Faccia accesa: us = posizione lungo la cella (0 brace, 1 fiamma), numero o lista per vertice."""
    U = us if isinstance(us, (list, tuple)) else [us]*len(pts); K = k if isinstance(k, (list, tuple)) else [k]*len(pts)
    with tint(mb, col), fired(True): mb.add(pts, [tuple(range(len(pts)))], [uv(LITC, u, .3+.4*(i % 2)) for i, u in enumerate(U)], list(K), smooth=False)

def wf_molten(mb, R, cx, cy, z, r, col=WF_RED, hot=.35, ry=None):
    """Pelo di cera fusa: disco a spire, piu' chiaro e caldo al centro, con bolle."""
    n = L3(20, 12, 8); ry = r if ry is None else ry; sd = R.uniform(0, 9); rings = L3((0, .35, .7, 1.), (0, .55, 1.), (0, 1.))
    P_ = [(cx+math.cos(6.2832*i/n)*r*q, cy+math.sin(6.2832*i/n)*ry*q, z+.012*n3((i*.9, q*4, sd), 1.)*(q < 1)) for q in rings for i in range(n)]
    U = [min(1, max(0, hot*(1.5-q)+.22*n3((i*.7+sd, q*5, 0), 1.))) for q in rings for i in range(n)]
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)[::-1] for j in range(len(rings)-1) for i in range(n)]
    F = [f[1:] if (min(f) < n) else f for f in F]
    with tint(mb, col), fired(True): mb.add(P_, F, [uv(LITC, u, .5) for u in U], [1.05+.2*n3((i % n, i//n*2, sd), 1.) for i in range(len(P_))], smooth=False)
    if C.lod == 0:
        for _ in range(5):
            a, q, s = R.uniform(0, 6.3), R.uniform(.1, .7), R.uniform(.02, .045)
            with tint(mb, col), fired(True): lathe(mb, [(s, 0, 1.1), (s*.7, s*.6, 1.25), (0, s*.8, 1.3)], FIRE, c=(cx+math.cos(a)*r*q, cy+math.sin(a)*ry*q, z), n=6)

def wf_drips(mb, R, cx, cy, z, r, col, k=9):
    """Colature di cera sull'orlo di un recipiente tondo."""
    for i in range(L3(k, k//2, 0)):
        a = 6.2832*(i+R.uniform(-.3, .3))/k; L = R.uniform(.06, .28); w = R.uniform(.022, .045)
        with put(mb, cx+math.cos(a)*r, cy+math.sin(a)*r, z, math.degrees(a)+90), tint(mb, col):
            sheet(mb, lambda u, v: Vector((w*(u-.5)*(.45+.55*v+.5*(v < .2)), -.012-.022*math.sin(math.pi*u), -L*(1-v))), 3, 3, PLASTER, lambda u, v: .9+.25*math.sin(math.pi*u))

def wf_ash(mb, R, spans, z0, z1, row=.36, wd=(.55, 1.0), d=.07, k=1.):
    """Conci di calcare sporgenti dal piano y = 0 verso -Y, giunti di un dito; spans(a, b) = tratti pieni del corso."""
    n = max(1, round((z1-z0)/(row*L3(1, 1.2, 2.2))))
    for r_ in range(n):
        a, b = lerp(z0, z1, r_/n), lerp(z0, z1, (r_+1)/n)
        for s0, s1 in spans(a, b):
            if s1-s0 < .04: continue
            X_ = [s0]; x = s0+R.uniform(*wd)*(1 if r_ % 2 else .55)
            while x < s1-.25: X_.append(x); x += R.uniform(*wd)*L3(1, 1.1, 2)
            X_.append(s1)
            for p, q in zip(X_, X_[1:]): lbox(mb, p+.007, q-.007, -d+R.uniform(-.014, .012), .015, a+.007, b-.007, k*R.uniform(.88, 1.10))

def wf_block(mb, R, x0, x1, y0, y1, z0, z1, row=.36, wd=(.45, .85), d=.06, k=1., faces=(0, 1, 2, 3)):
    """Pilastro di conci: nucleo scuro e quattro facce."""
    lbox(mb, x0, x1, y0, y1, z0, z1-.004, .52)
    for q, (x, y, rz, w) in enumerate(face_sides(x0, x1, y0, y1)):
        if q not in faces: continue
        with put(mb, x, y, 0, rz): wf_ash(mb, R, lambda a, b, w=w, q=q: [(-d, w+d)] if q % 2 == 0 else [(0, w)], z0, z1, row, wd, d, k*(1. if q == 0 else .93))

def wf_band(mb, R, x0, x1, y0, y1, z, h=.10, col=KIRON):
    """Cerchiatura di ferro con borchie attorno a un corpo quadro."""
    for x, y, rz, w in face_sides(x0, x1, y0, y1):
        with put(mb, x, y, 0, rz), tint(mb, col):
            cut_box(mb, -.04, w+.04, -.045, .005, z+h, h, 1.)
            if C.lod < 2:
                m = max(2, round(w/.38))
                for i in range(m): cut_box(mb, w*(i+.5)/m-.028, w*(i+.5)/m+.028, -.070, -.03, z+h/2+.028, .056, 1.5, .012)

def wf_candle(mb, x, y, z, h, r, col, n=None):
    """Candela a immersione appesa: grossa in basso, affinata verso lo stoppino. z = punta in alto."""
    with tint(mb, col): lathe(mb, [(0, -h, .8), (r*.85, -h+r*.4, .95), (r, -h*.72, 1.05), (r*.72, -h*.35, 1.1), (r*.34, -.015, 1.05), (0, 0, .9)], PLASTER, c=(x, y, z), n=n or L3(6, 5, 3))

def wf_cake(mb, R, x, y, z, r, h, col, stamp=False):
    """Pane di cera tondo, con il bordo morbido; stamp = sigillo impresso in cima."""
    with tint(mb, col): lathe(mb, [(r*.92, 0, .75), (r, h*.3, .95), (r*.97, h*.85, 1.1), (r*.80, h, 1.2), (0, h*.93, 1.05)], PLASTER, c=(x, y, z), n=L3(12, 8, 5))
    if stamp and C.lod == 0:
        with tint(mb, col): lathe(mb, [(r*.48, 0, .7), (r*.42, .014, 1.25), (r*.28, .006, .8), (0, .010, 1.1)], PLASTER, c=(x, y, z+h*.93), n=10)

def wf_flame(mb, x, y, z, h=.09):
    for rz in (0, 90):
        with put(mb, x, y, z, rz):
            p = [(0, 0, 0), (h*.24, 0, h*.3), (h*.06, 0, h), (-h*.24, 0, h*.34)]
            wf_glow(mb, p, '#FFD27A', [.6, .8, 1., .8]); wf_glow(mb, p[::-1], '#FFD27A', [.8, 1., .8, .6])

def wf_stick_candle(mb, R, x, y, z, h=.22, col=WF_CREAM):
    with tint(mb, col): lathe(mb, [(.038, 0, .8), (.034, h*.85, 1.05), (.042, h, 1.15), (.0, h*.96, .9)], PLASTER, c=(x, y, z), n=L3(10, 7, 4))
    with tint(mb, WF_BRASS): lathe(mb, [(.075, 0, .8), (.085, .018, 1.2), (.045, .026, .8), (0, .028, 1)], PLASTER, c=(x, y, z-.005), n=L3(12, 8, 5))
    wf_flame(mb, x, y, z+h)

def wf_matrix(mb, R, x, y, z, s=1., wood=None):
    """Matrice del sigillo: base d'ottone e impugnatura tornita, in piedi."""
    with tint(mb, WF_BRASS): lathe(mb, [(0, 0, .6), (.046*s, 0, .8), (.05*s, .03*s, 1.25), (.03*s, .04*s, .9), (.016*s, .055*s, .8)], PLASTER, c=(x, y, z), n=L3(8, 6, 4))
    with tint(mb, wood or R.choice(('#7A5236', '#3E2A22', '#A87C46', '#6A2E26'))): lathe(mb, [(.015*s, .05*s, .8), (.022*s, .075*s, 1.), (.015*s, .10*s, .85), (.033*s, .14*s, 1.15), (.026*s, .17*s, 1.1), (0, .18*s, 1.)], PLASTER, c=(x, y, z), n=L3(8, 6, 4))

def wf_letter(mb, R, x, y, z, w=.24, d=.17, rz=0, sealed=True):
    with put(mb, x, y, z, rz):
        with tint(mb, KPAPER): cut_box(mb, -w/2, w/2, -d/2, d/2, .012, .012, 1.0, .003)
        if sealed:
            with tint(mb, WF_RED):
                lathe(mb, [(.038, 0, .8), (.034, .012, 1.2), (.022, .010, .8), (0, .016, 1.15)], PLASTER, c=(.01, .0, .012), n=L3(10, 7, 4))
                if C.lod == 0: cut_box(mb, -.012, .012, -d/2-.01, 0, .016, .006, .9, .001); cut_box(mb, .0, .022, -d/2-.04, -d/2, .006, .01, .9, .001)

def wf_scroll(mb, R, x, y, z, L=.3, rz=0):
    with put(mb, x, y, z+.035, rz):
        log_ = [(0, 0, .7), (.032, .004, 1.05), (.035, L*.5, 1.1), (.032, L-.004, 1.05), (0, L, .7)]
        with put(mb, -L/2, 0, 0, 0, 0, 90):
            with tint(mb, KPAPER): lathe(mb, log_, PLASTER, n=L3(10, 7, 4))
            with tint(mb, WF_RED): lathe(mb, [(.037, L*.44, .9), (.038, L*.56, 1.1)], PLASTER, n=L3(10, 7, 4))

def wf_logs(mb, R, x, y, rows=(4, 3, 2), L=.7, r=.085, rz=0):
    with put(mb, x, y, 0, rz):
        for j, m in enumerate(rows):
            for i in range(m):
                xx = (i-(m-1)/2)*r*2.05
                with tint(mb, R.choice(('#8A6444', '#76543A', '#9A744E'))): log(mb, R, (xx+R.uniform(-.01, .01), -L/2+R.uniform(-.05, .05), r+j*r*1.75), (xx, L/2+R.uniform(-.05, .05), r+j*r*1.75), r*R.uniform(.9, 1.05), wob=.10, seg=1)

def wf_tongs(mb, R, a, b):
    a, b = Vector(a), Vector(b); d = b-a
    with tint(mb, KIRON):
        for s in (-1, 1): rod(mb, R, a+Vector((s*.06, 0, 0)), a+d*.82+Vector((-s*.02, 0, 0)), .016); rod(mb, R, a+d*.82+Vector((-s*.02, 0, 0)), b+Vector((s*.035, 0, 0)), .020)

# ---------- edificio
WF_X, WF_Y, WF_E, WF_ZR = 4.0, 2.6, 3.45, 5.75

def wf_bellows(mb, R):
    """Mantice a soffietto su cavalletto; l'ugello punta verso +X, nel forno."""
    out = lambda s: (.62*s, .30*math.sin(math.pi*min(1, s*.86+.14))**.8*(1-.55*max(0, s-.6)/.4))
    n = L3(10, 7, 5)
    for sg in (-1, 1):
        top = lambda s, sg=sg: sg*(.30*(1-s)+.04)
        for i in range(n):
            a, b = i/n, (i+1)/n; (xa, wa), (xb, wb) = out(a), out(b)
            P_ = [(xa, -wa, top(a)), (xb, -wb, top(b)), (xb, wb, top(b)), (xa, wa, top(a))]
            with tint(mb, '#8A5A36'): quad(mb, P_ if sg > 0 else P_[::-1], WOODS[1], 1.05); quad(mb, [(x, y, z-sg*.045) for x, y, z in P_][::-1 if sg > 0 else 1], WOODS[1], .7)
            for s in (-1, 1):
                q = [(xa, s*wa, top(a)-sg*.045), (xa, s*wa, top(a)), (xb, s*wb, top(b)), (xb, s*wb, top(b)-sg*.045)]
                with tint(mb, '#6A4A2E'): quad(mb, q if s*sg > 0 else q[::-1], PLASTER, 1.)
    for s in (-1, 1):
        for i in range(n):
            a, b = i/n, (i+1)/n; (xa, wa), (xb, wb) = out(a), out(b); za, zb = .30*(1-a)+.04, .30*(1-b)+.04
            for j, (h0, h1, w0, w1) in enumerate(((-1, -.5, .97, .72), (-.5, 0, .72, .97), (0, .5, .97, .72), (.5, 1, .72, .97))):
                q = [(xa, s*wa*w0, za*h0), (xb, s*wb*w0, zb*h0), (xb, s*wb*w1, zb*h1), (xa, s*wa*w1, za*h1)]
                with tint(mb, '#7A4A36'): quad(mb, q if s < 0 else q[::-1], PLASTER, 1.1 if j % 2 else .72)
    with put(mb, .62, 0, 0, 0, 0, 90), tint(mb, WF_COPPER): lathe(mb, [(.085, -.02, .7), (.07, .06, 1.1), (.045, .10, .9), (.035, .48, 1.15), (.05, .50, .8)], PLASTER, n=L3(12, 8, 5))
    with tint(mb, KWOOD2): rod(mb, R, (.05, 0, .34), (-.42, 0, .48), .028); rod(mb, R, (.05, 0, -.34), (-.34, 0, -.44), .028)
    with tint(mb, KWOOD):
        for x in (.05, .52):
            for s in (-1, 1): rod(mb, R, (x, s*.30, -.80), (x, s*.10, -.20 if x < .3 else -.10), .035)
            rod(mb, R, (x, -.22, -.48), (x, .22, -.48), .028)

def wf_furnace(mb, R):
    """Forno fusorio: banco di conci, bocca ad arco accesa con ghiera di mattoni, cappa, camino alto cerchiato di ferro."""
    x0, x1, yf, yb, top = 1.42, 3.92, -2.72, .55, 3.55; cx, hw, sill, zs, D = 2.67, .74, .82, 1.45, 1.05
    # corpo: nucleo dietro la bocca, fronte con l'arco, fianchi e retro
    lbox(mb, x0+.02, x1-.02, yf+D+.02, yb, -.3, top, .5)
    lbox(mb, x0+.02, cx-hw-.01, yf+.02, yf+D+.02, -.3, top, .5); lbox(mb, cx+hw+.01, x1-.02, yf+.02, yf+D+.02, -.3, top, .5)
    lbox(mb, cx-hw-.01, cx+hw+.01, yf+.02, yf+D+.02, -.3, sill-.02, .5); lbox(mb, cx-hw-.01, cx+hw+.01, yf+.02, yf+D+.02, zs+hw+.02, top, .5)
    gap = arch_gap(x0-.06, x1+.06, cx, hw+.01, zs)
    with put(mb, 0, yf, 0):
        wf_ash(mb, R, lambda a, b: [(x0-.06, x1+.06)], -.1, sill, .31, (.45, .8))
        wf_ash(mb, R, gap, sill, top, .34, (.4, .75))
        lst_reveal(mb, cx, hw, sill, zs, .16, ring=.22)
        m = L3(19, 13, 7)
        for i in range(m):                                                                        # seconda ghiera di mattoni a coltello
            a = math.pi*(i+.5)/m; r = hw+.25
            with put(mb, cx-r*math.cos(a), -.075, zs+r*math.sin(a), 0, 0, math.degrees(a)-90), tint(mb, WF_BRICK if i % 2 else '#8E4632'): cut_box(mb, -(r+.2)*math.tan(math.pi/2/m)+.008, (r+.2)*math.tan(math.pi/2/m)-.008, -.075, .03, .20, .20, .95+.2*R.random())
        for sg in (-1, 1):
            z = sill+.02
            while z < zs-.2:
                with tint(mb, R.choice((WF_BRICK, '#8E4632'))): cut_box(mb, cx+sg*(hw+.35)-.10, cx+sg*(hw+.35)+.10, -.15, -.05, z+.105, .10, R.uniform(.95, 1.15))
                z += .115
        # bocca: volta di mattoni arroventati, fondo di fiamma
        n = L3(12, 9, 5); out = [(cx-hw, sill)]+arc(cx, hw, zs, n)+[(cx+hw, sill)]
        for j, (ya, yb_) in enumerate(zip((.16, .46, .76), (.46, .76, D))):
            with tint(mb, ('#8A4A30', '#B85A28', '#E0702A')[j]):
                for i, ((xa, za), (xb, zb)) in enumerate(zip(out, out[1:])):
                    quad(mb, [(xa, ya, za), (xa, yb_, za), (xb, yb_, zb), (xb, ya, zb)], PLASTER, (.55, .8, 1.05)[j]*(.85+.3*((i+j) % 2)))
        for i, ((xa, za), (xb, zb)) in enumerate(zip(out, out[1:]+out[:1])):
            wf_glow(mb, [(cx, D-.01, sill+.25), (xa, D-.01, za), (xb, D-.01, zb)][::1], '#FFB050', [1., .12, .12])
        with tint(mb, WF_SOOT): quad(mb, [(cx-hw, .1, sill+.004), (cx+hw, .1, sill+.004), (cx+hw, D, sill+.004), (cx-hw, D, sill+.004)], PLASTER, .7)
        for i, (fx, h, b) in enumerate(((-.48, .42, .13), (-.22, .70, .17), (.06, .92, .19), (.34, .60, .16), (.52, .36, .11))):   # lingue di fuoco sul fondo
            y = D-.05-.03*(i % 2); p = [(cx+fx-b, y, sill), (cx+fx+b, y, sill), (cx+fx+b*.75, y, sill+h*.38), (cx+fx+b*.15, y, sill+h*.62), (cx+fx+b*.35+.03, y, sill+h), (cx+fx-b*.45, y, sill+h*.55), (cx+fx-b*.95, y, sill+h*.3)]
            wf_glow(mb, p, '#FFE08A', [.55, .55, .75, .9, 1., .9, .75])
        embers(mb, R, cx, .58, sill, 1.25, .62, 34, .42)
        with tint(mb, KIRON):                                                                     # griglia e sbarra di paiolo
            for i in range(9): rod(mb, R, (cx-hw+.1+i*(2*hw-.2)/8, -.06, sill+.11), (cx-hw+.1+i*(2*hw-.2)/8, .5, sill+.11), .014)
            rod(mb, R, (cx-hw+.04, -.02, sill+.11), (cx+hw-.04, -.02, sill+.11), .022)
            rod(mb, R, (cx-hw+.02, .34, sill+1.02), (cx+hw-.02, .34, sill+1.02), .022); cord(mb, [Vector((cx, .34, sill+1.02)), Vector((cx, .34, sill+.56))], .014, KIRON)
        with tint(mb, KIRON): lathe(mb, [(0, 0, .7), (.14, .02, .9), (.21, .14, 1.1), (.20, .27, 1.), (.23, .31, 1.3), (.19, .31, .5)], IRON, c=(cx, .34, sill+.25), n=L3(14, 9, 6))
        wf_molten(mb, R, cx, .34, sill+.54, .19, WF_AMBER, .7)
        # mensola del focolare, emblema di ceralacca, cornice
        for a, b in zip((cx-hw-.34, cx-.36, cx+.40), (cx-.36, cx+.40, cx+hw+.34)): lbox(mb, a+.006, b-.006, -.42, .02, sill-.15, sill+.01, 1.14)
        for q in (-.82, .82): [lbox(mb, cx+q-.10, cx+q+.10, -d_, .02, z_, z_+.16, 1.0) for d_, z_ in ((.34, sill-.31), (.22, sill-.47), (.12, sill-.63))]
        seal(mb, cx, 2.90, -.09, .34)
        with tint(mb, WF_BRASS):
            cord(mb, [Vector((cx+.40*math.cos(a), -.11, 2.90+.40*math.sin(a))) for a in (6.2832*i/18 for i in range(19))], .028, WF_BRASS)
        fl = [(0, .22), (.065, .10), (.095, .16), (.15, .02), (.14, -.10), (.06, -.17), (-.06, -.17), (-.14, -.09), (-.13, .05), (-.06, .0), (-.055, .11)]
        with tint(mb, '#E8C878'): mb.add([(cx+x_, -.235, 2.89+z_) for x_, z_ in fl], [tuple(range(len(fl)))[::-1]], [uv(PLASTER, .5+x_, .5+z_) for x_, z_ in fl], [1.15]*len(fl), smooth=False)
        lcourse(mb, x0-.08, x1+.08, top-.04, ((.12, .14), (.14, .26)))
    for x, y, rz, w in face_sides(x0, x1, yf, yb)[1:]:
        with put(mb, x, y, 0, rz): wf_ash(mb, R, lambda a, b, w=w: [(0, w)], -.1, top, .34, (.45, .85), .07, .92); lcourse(mb, -.04, w+.04, top-.04, ((.12, .14), (.14, .26)))
    for sx in (x0-.03, x1+.03):                                                                   # catene di ferro sugli spigoli
        for z in (1.0, 2.2, 3.15):
            with tint(mb, KIRON): cut_box(mb, sx-.09, sx+.09, yf-.11, yf+.20, z+.11, .11, 1.)
    # cappa: tre filari rastremati
    cy = -1.30; a0, b0 = (x1-x0)/2+.05, (yb-yf)/2+.05; mx, my = (x0+x1)/2, (yf+yb)/2; a1, b1 = .66, .60
    rows = L3(5, 4, 2)
    for i in range(rows):
        t0, t1 = i/rows, (i+1)/rows; z0_, z1_ = top+.22+1.35*t0, top+.22+1.35*t1
        ring = lambda t, z, e=0: [(lerp(mx, cx, t)+sx*(lerp(a0, a1, t)+e), lerp(my, cy, t)+sy*(lerp(b0, b1, t)+e), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        A, B = ring(t0, z0_, .05), ring(t1, z1_-.015, -.01)
        for q in range(4):
            m = L3(3, 3, 1)
            for j in range(m):
                u0, u1 = max(0, (j-.5*(i % 2))/m), min(1, (j+1-.5*(i % 2))/m); u1 = 1 if j == m-1 else u1
                pt = lambda P, u: tuple(lerp(P[q][k], P[(q+1) % 4][k], u) for k in range(3))
                lface(mb, [pt(A, u0), pt(A, u1), pt(B, u1), pt(B, u0)], (1.0 if q == 0 else .88)*R.uniform(.92, 1.08), 'xz' if q % 2 == 0 else 'yz')
            lface(mb, [ring(t1, z1_-.015, -.01)[q], ring(t1, z1_-.015, -.01)[(q+1) % 4], ring(t1, z1_, .05)[(q+1) % 4], ring(t1, z1_, .05)[q]], .7, 'xz' if q % 2 == 0 else 'yz')
    # camino
    zc = top+1.57
    wf_block(mb, R, cx-.62, cx+.62, cy-.56, cy+.56, zc, zc+1.5, .30, (.4, .7))
    wf_band(mb, R, cx-.68, cx+.68, cy-.62, cy+.62, zc+.06)
    with put(mb, 0, cy-.62, 0): lcourse(mb, cx-.74, cx+.74, zc+1.5, ((.10, .06), (.12, .14)))
    lbox(mb, cx-.74, cx+.74, cy-.65, cy+.70, zc+1.5, zc+1.72, 1.08)
    wf_block(mb, R, cx-.50, cx+.50, cy-.44, cy+.44, zc+1.72, zc+3.55, .28, (.35, .6))
    wf_band(mb, R, cx-.56, cx+.56, cy-.50, cy+.50, zc+2.45); wf_band(mb, R, cx-.56, cx+.56, cy-.50, cy+.50, zc+3.22)
    lbox(mb, cx-.62, cx+.62, cy-.56, cy+.56, zc+3.55, zc+3.70, 1.06); lbox(mb, cx-.70, cx+.70, cy-.64, cy+.64, zc+3.70, zc+3.88, 1.16)
    for px, h in ((-.27, .75), (.29, .50)):
        with put(mb, cx+px, cy, zc+3.88), tint(mb, '#C9744E'):
            lathe(mb, [(.22, 0, .8), (.19, h*.2, 1), (.17, h*.85, 1.05), (.23, h*.9, 1.15), (.23, h, 1.1), (.15, h, .4), (.13, h-.15, .2)], PLASTER, n=L3(14, 9, 6))
        wf_molten(mb, R, cx+px, cy, zc+3.88+h-.12, .14, '#FF7A30', .25)
    with tint(mb, KIRON):                                                                          # cappello di ferro sul comignolo alto
        for a in (0, 1, 2, 3): rod(mb, R, (cx-.27+.16*math.cos(a*1.571), cy+.16*math.sin(a*1.571), zc+4.6), (cx-.27+.16*math.cos(a*1.571), cy+.16*math.sin(a*1.571), zc+4.92), .016)
        lathe(mb, [(.34, 0, .8), (.30, .06, 1), (.05, .26, 1.1), (0, .34, .9)], IRON, c=(cx-.27, cy, zc+4.90), n=L3(12, 8, 5))
    # canna di rame lungo il fianco del camino
    px, py = x1-.22, -.35
    with tint(mb, WF_COPPER):
        lathe(mb, [(.17, top, .8), (.17, 7.1, 1.05), (.13, 7.2, .9)], PLASTER, c=(px, py, 0), n=L3(14, 9, 6))
        for z in (top+.3, 5.0, 5.9, 6.8): lathe(mb, [(.175, z, .7), (.215, z+.05, 1.35), (.175, z+.10, .7)], PLASTER, c=(px, py, 0), n=L3(14, 9, 6))
        lathe(mb, [(.13, 7.2, .7), (.30, 7.32, 1.2), (.04, 7.55, 1.), (0, 7.62, 1)], PLASTER, c=(px, py, 0), n=L3(14, 9, 6))

def wf_shed(mb, R):
    """Officina aperta sul davanti: pedana di lastre, muro di fondo e di testa, pilastri e travi, scaffali, tetto d'ardesia."""
    X, Y, E, ZR = WF_X, WF_Y, WF_E, WF_ZR; xl, xr = -X, 1.30; W = xr-xl; mid = (xl+xr)/2
    # pedana di lastre e gradino
    ny = L3(6, 5, 3)
    for j in range(ny):
        a, b = lerp(-Y-.15, Y, j/ny), lerp(-Y-.15, Y, (j+1)/ny); x = xl-.1
        while x < xr+.1:
            w = R.uniform(.55, 1.05)*L3(1, 1.2, 1.8); w = xr+.1-x if xr+.1-x-w < .35 else w
            lbox(mb, x+.008, x+w-.008, a+.008, b-.008, -.3, .12+R.uniform(-.008, .006), R.uniform(.80, 1.0)); x += w
    lbox(mb, xl-.1, xr+.1, -Y-.15, Y, -.32, .08, .5)
    for i in range(5): lbox(mb, lerp(xl+.2, xr-.3, i/5)+.008, lerp(xl+.2, xr-.3, (i+1)/5)-.008, -Y-.50, -Y-.15, -.3, .045, R.uniform(.95, 1.1))
    # muro di fondo: zoccolo di calcare e graticcio, dentro e fuori
    lbox(mb, xl, xr, Y-.24, Y-.02, -.1, E, .5)
    with put(mb, xl, Y-.24, 0):
        wf_ash(mb, R, lambda a, b: [(0, W)], .12, 1.25, .36, (.5, .95), .06, .9); lcourse(mb, 0, W, 1.25, ((.12, .12),))
        timber_wall(mb, R, W, E-1.37, 1.37, '#D2BC94', 4, (0, -3), wood=LST_WOOD)
    with put(mb, xr, Y, 0, 180):
        wf_ash(mb, R, lambda a, b: [(0, W)], -.3, 1.25, .36, (.5, .95), .06, .9); lcourse(mb, 0, W, 1.25, ((.12, .12),))
        timber_wall(mb, R, W, E-1.37, 1.37, LST_PL, 4, (1, -3), wood=LST_WOOD)
        for x in (1.35, 3.95):
            with put(mb, x, -.04, 1.90): win(mb, R, .72, .95, frame=HWD, lit=True)
    # muro di testa a sinistra, con finestra
    lbox(mb, xl+.02, xl+.24, -Y+.2, Y-.2, -.1, E, .5)
    for x, y, rz, w, inner in ((xl, Y, -90, 2*Y, False), (xl+.24, -Y+.12, 90, 2*Y-.36, True)):
        with put(mb, x, y, 0, rz):
            wf_ash(mb, R, lambda a, b, w=w: [(0, w)], .12 if inner else -.3, 1.25, .36, (.5, .95), .06, .92); lcourse(mb, 0, w, 1.25, ((.12, .10),))
            timber_wall(mb, R, w, E-1.37, 1.37, '#D2BC94' if inner else LST_PL, 3, (0, -2), wood=LST_WOOD)
            with put(mb, w/2+(-.0 if inner else 0), -.04, 1.90): win(mb, R, .80, .95, frame=HWD, lit=True)
    # pilastri, travi e saette del fronte
    for x in (xl+.20, -1.55, 1.18):
        wf_block(mb, R, x-.24, x+.24, -Y-.08, -Y+.40, -.2, .72, .30, (.3, .5), .05); lbox(mb, x-.30, x+.30, -Y-.14, -Y+.46, .72, .86, 1.14)
        with tint(mb, LST_WOOD): plank(mb, R, (x, -Y+.16, (.86+E)/2), (.24, .24, E-.86), long=2, bev=.04)
        with tint(mb, KIRON):
            for z in (1.0, E-.45): cut_box(mb, x-.14, x+.14, -Y+.02, -Y+.30, z+.09, .09, 1.)
    with tint(mb, LST_WOOD):
        plank(mb, R, (mid, -Y+.16, E+.04), (W+.2, .30, .30), bev=.04); plank(mb, R, (mid, -Y+.16, 2.95), (W, .14, .14))
        for x, sg in ((xl+.20, 1), (-1.55, -1), (-1.55, 1), (1.18, -1)): rod(mb, R, (x+sg*.05, -Y+.16, 2.35), (x+sg*.62, -Y+.16, 2.95), .065)
        for x in [lerp(xl+.55, xr-.35, i/8) for i in range(9)]: rod(mb, R, (x, -Y+.16, 2.95), (x, -Y+.16, E), .035)
        for x in (-2.75, -1.35, .05):                                                               # catene del tetto
            plank(mb, R, (x, 0, E+.02), (.18, 2*Y-.2, .20), long=1)
        for y in (-1.2, 1.0): plank(mb, R, (mid, y, E+.16), (W-.2, .14, .12))
    # tetto e timpani
    for x, rz in ((xl+.02, -90), (xr-.02, 90)):
        with put(mb, x, 0, 0, rz):
            with tint(mb, LST_PL): lst_gable_tri(mb, Y, E, ZR-.1)
            with tint(mb, LST_PL): mb.add([(-Y, .06, E), (Y, .06, E), (0, .06, ZR-.1)], [(2, 1, 0)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, 1)], [.55]*3, smooth=False)
            with tint(mb, LST_WOOD):
                beam(mb, R, (-Y, E+.08), (Y, E+.08), .20, .18); beam(mb, R, (0, E), (0, ZR-.2), .16, .16)
                for sg in (-1, 1): beam(mb, R, (sg*1.35, E+.1), (sg*.08, E+1.25), .13, .12); beam(mb, R, (sg*1.35, E+.1), (sg*1.35, E+1.05), .13, .12)
    with put(mb, mid, 0, 0): slate_gable(mb, R, -W/2-.35, W/2+.10, Y+.45, E-.05, ZR, AROOF, board=(1, 1))
    hold_dormer(mb, R, -1.75, -Y+.30, E+.55, 0, 1.05, 1.6)
    # insegna col sigillo, stendardo, lanterne
    with put(mb, xl+.20, -Y+.04, 2.75):
        with tint(mb, KIRON): rod(mb, R, (0, 0, .24), (0, -.80, .28), .024); rod(mb, R, (0, 0, -.20), (0, -.55, .26), .018)
        for y in (-.36, -.68): cord(mb, [Vector((0, y, .26)), Vector((0, y, .02))], .012, KIRON)
        with put(mb, 0, -.52, -.28, 90, 90):
            with tint(mb, KWOOD): lathe(mb, [(0, -.045, .8), (.33, -.045, .9), (.33, .045, 1.1), (0, .045, 1)], WOODS[1], n=L3(20, 12, 8))
        for s in (-1, 1):
            with put(mb, 0, -.52, -.28, 90*s): seal(mb, 0, 0, -.045, .22)
    with put(mb, -1.55, -Y-.02, 0): lst_banner(mb, R, 0, 3.15, 1.55, .50, -.14)
    for x, d, s in ((-2.8, -Y+.35, 1.1), (-.2, -Y+.35, 1.0)): lst_hung(mb, R, x, d, 2.92, .10, s)
    lst_hung(mb, R, -1.35, .3, E-.06, .55, 1.25)
    # scaffali sul fondo: pani di cera, vasi, matrici
    yw = Y-.24
    for z, x0_, x1_ in ((1.55, -3.65, -1.75), (2.15, -3.65, -1.75), (1.55, -.35, .95), (2.15, -.35, .95)):
        with tint(mb, KWOOD2):
            plank(mb, R, ((x0_+x1_)/2, yw-.24, z), (x1_-x0_, .34, .06))
            for x in (x0_+.12, x1_-.12): rod(mb, R, (x, yw-.05, z-.30), (x, yw-.34, z-.03), .028)
        x = x0_+.18
        while x < x1_-.14:
            k = R.randrange(4)
            if k == 0: [wf_cake(mb, R, x, yw-.24, z+.03+i*.085, .13, .08, R.choice((WF_CREAM, WF_AMBER)), i == 1) for i in range(R.randrange(2, 4))]; x += .32
            elif k == 1:
                with tint(mb, R.choice(('#A96A42', '#4C5A6E', '#8A5A36'))): lathe(mb, [(.07, 0, .7), (.13, .10, 1.), (.11, .24, 1.05), (.05, .29, .9), (.07, .34, 1.1), (0, .34, .6)], PLASTER, c=(x, yw-.23, z+.03), n=L3(10, 7, 4))
                x += .30
            elif k == 2: [wf_matrix(mb, R, x+i*.11, yw-.26, z+.03, 1.25) for i in range(3)]; x += .40
            else: [wf_cake(mb, R, x, yw-.24, z+.03+i*.10, .11, .095, WF_RED) for i in range(2)]; x += .28
    with put(mb, -1.05, yw, 0): lst_banner(mb, R, 0, 3.0, 1.45, .75, -.14)
    # stanghe di candele appese alle catene
    for y in (1.35, 1.75):
        with tint(mb, KWOOD): rod(mb, R, (-2.75, y, 2.92), (.05, y, 2.92), .024); [cord(mb, [Vector((x, y, 2.92)), Vector((x, y, E-.05))], .010, ROPE) for x in (-2.75, -1.35, .05)]
        for i in range(12):
            x = -2.55+i*.21+(.1 if y > 1.5 else 0)
            if abs(x+1.35) < .08: continue
            cord(mb, [Vector((x, y, 2.91)), Vector((x, y, 2.81))], .006, '#E9DDC0'); wf_candle(mb, x, y, 2.81, R.uniform(.26, .38), .032, (WF_CREAM, WF_AMBER, WF_RED)[(i//3) % 3], L3(7, 4, 3))
    # banchetto sotto le finestre, casse e barili
    with tint(mb, KWOOD):
        for x in (-3.55, -3.27): plank(mb, R, (x, .45, .84), (.27, 1.7, .08), long=1)
        for y in (-.3, 1.2):
            for x in (-3.62, -3.18): plank(mb, R, (x, y, .46), (.10, .10, .70), long=2)
        plank(mb, R, (-3.4, .45, .35), (.55, 1.55, .05), long=1)
    for y, col in ((-.15, WF_RED), (.25, WF_AMBER), (.95, WF_CREAM)):
        for i in range(3): wf_cake(mb, R, -3.42+R.uniform(-.05, .05), y, .88+i*.085, .16, .08, col, i == 2)
    wf_stick_candle(mb, R, -3.30, .62, .885)
    for y in (-.05, .5, 1.05): wf_cake(mb, R, -3.40, y, .375, .19, .12, WF_AMBER)
    with put(mb, -3.3, 1.95, .12): barrel(mb, R, .32, .80, WF_AMBER)
    with put(mb, -2.65, 2.0, .12): barrel(mb, R, .27, .66, '#D9C28A')
    with put(mb, .75, 1.85, .12, 12):
        crate(mb, R, .66, .48)
        for i in range(6): wf_cake(mb, R, -.18+.18*(i % 3), -.11+.22*(i//3), .34, .10, .09, WF_RED)
    wf_logs(mb, R, .70, .55, (4, 3, 2), .7, .09, 90)

def arch_foundry(R):
    """Fonderia di cere e sigilli, circa 8,8 x 5,9 m: officina aperta sul davanti, forno ad arco acceso con camino alto, deposito sul retro."""
    mb = MB(); X, Y = WF_X, WF_Y
    wf_shed(mb, R); wf_furnace(mb, R)
    # deposito dietro il forno: calcare, portello e falda d'ardesia
    lbox(mb, 1.34, 3.9, .55, Y-.04, -.3, 2.75, .5)
    for x, y, rz, w, q in ((3.9, .55, 90, Y-.55, 1), (3.9, Y, 180, 2.6, 2)):
        with put(mb, x, y, 0, rz):
            wf_ash(mb, R, lambda a, b, w=w: [(0, w)], -.3, 2.75, .38, (.5, .9), .07, .92); lcourse(mb, 0, w, 2.62, ((.14, .14),))
            with put(mb, w/2, -.11, 0):
                if q == 1: door(mb, R, .95, 2.0, col='#6E4A34', stones=False, step=False)
                else:
                    with put(mb, 0, 0, 1.15): win(mb, R, .65, .80, frame=HWD, lit=True)
    for u0, u1, v0, v1 in ((1.30, 4.18, .50, Y+.35),):
        f = lambda u, v: Vector((lerp(u0, u1, u), lerp(v1, v0, v), lerp(2.75, 3.95, v)))
        roof_face(mb, R, f, 'slate', AROOF, su=.44, sv=.36, T=.10)
    with tint(mb, LST_PL):
        P_ = [(3.9, .55, 2.75), (3.9, Y, 2.75), (3.9, .55, 3.82)]
        mb.add(P_, [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, 0, 1)], [.85]*3, smooth=False)
    with tint(mb, LST_WOOD): rod(mb, R, (3.94, .55, 3.82), (3.94, Y+.1, 2.70), .07); rod(mb, R, (3.94, .60, 2.75), (3.94, Y, 2.75), .06)
    # mantice nel fianco sinistro del forno (dentro l'officina)
    with put(mb, .52, -1.45, .98, 0, 0, 6): wf_bellows(mb, R)
    with put(mb, 1.36, -1.45, .93), tint(mb, KIRON): cut_box(mb, -.02, .06, -.16, .16, .18, .36, 1.)
    # legna, attrezzi, secchi di cera davanti e a destra del forno
    wf_logs(mb, R, 4.27, -1.55, (3, 2, 1), 1.0, .10)
    wf_logs(mb, R, 4.27, -.35, (3, 3, 2), .9, .10)
    wf_tongs(mb, R, (3.70, -2.98, .05), (3.62, -2.80, 1.55)); wf_tongs(mb, R, (3.42, -3.00, .05), (3.52, -2.82, 1.30))
    with tint(mb, KIRON):
        rod(mb, R, (1.62, -3.02, .03), (1.68, -2.80, 1.65), .020); cord(mb, [Vector((1.68+.07*math.cos(a), -2.80, 1.72+.07*math.sin(a))) for a in (6.2832*i/10 for i in range(11))], .014, KIRON)
    for x, y, col in ((1.85, -3.02, WF_RED), (4.20, -2.55, WF_AMBER)):
        with put(mb, x, y, 0):
            barrel(mb, R, .22, .34)
            wf_molten(mb, R, 0, 0, .31, .16, col, .2)
    for i in range(3): wf_cake(mb, R, 3.05+.02*i, -3.08, i*.09, .17, .085, WF_CREAM, i == 2)
    hidden_tuft(mb, R, .8, .6)
    B = [((-X-.1, -Y-.15, -.3), (1.30, Y, .12)), ((-X, Y-.3, .1), (1.30, Y, WF_E)), ((-X, -Y+.2, .1), (-X+.3, Y-.3, WF_E)),
         ((-3.75, -.45, .1), (-3.10, 1.35, .9)), ((-3.65, 1.6, .1), (-2.35, 2.36, .95)), ((.3, .1, .1), (1.25, 2.3, .65)),
         ((1.38, -3.16, -.3), (3.98, .55, 3.7)), ((1.38, .55, -.3), (3.95, Y, 2.9)), ((2.0, -1.9, 3.6), (3.35, -.7, 10.2)),
         ((.1, -1.8, .1), (1.38, -1.1, 1.35)), ((3.98, -2.1, -.3), (4.6, .2, .55)), ((-X-.1, -Y, WF_E), (1.3, Y, WF_ZR))]
    B += [((x-.28, -Y-.12, .1), (x+.28, -Y+.44, WF_E)) for x in (-3.80, -1.55, 1.18)]
    return mb, B

# ---------- arredi
def wf_stone_ring(mb, R, x, y, rx, ry, h=.22, m=14):
    m = L3(m, m*3//4, m//2)
    for i in range(m):
        a = 6.2832*(i+.5)/m; px, py = x+rx*math.cos(a), y+ry*math.sin(a); tx, ty = -rx*math.sin(a), ry*math.cos(a); w = math.hypot(tx, ty)*6.2832/m
        with put(mb, px, py, 0, math.degrees(math.atan2(ty, tx))): lbox(mb, -w/2+.012, w/2-.012, -.10, .10, -.05, h+R.uniform(-.035, .025), R.uniform(.82, 1.05))

def wf_kettle(mb, R, x, y, z, r, h, metal, wax, hot):
    """Calderone panciuto con orlo, due fasce di ribattini, maniglie ad anello e cera fusa."""
    with put(mb, x, y, z):
        with tint(mb, metal):
            lathe(mb, rounded([(0, 0, .55), (r*.55, h*.04, .7), (r*.92, h*.22, .9), (r*1.04, h*.48, 1.1), (r*.95, h*.75, 1.0), (r*.86, h*.90, .85), (r*.98, h*.97, 1.2), (r*1.02, h, 1.3), (r*.90, h*1.01, .8), (r*.84, h*.86, .35)], 2), PLASTER, n=L3(22, 14, 8))
        with tint(mb, KIRON):
            for t, k in ((.33, 1.005), (.78, .955)):
                lathe(mb, [(r*k, h*t-.025, .8), (r*k+.028, h*t, 1.3), (r*k, h*t+.025, .8)], IRON, n=L3(24, 14, 8))
                if C.lod == 0:
                    for i in range(14): a = 6.2832*i/14; lathe(mb, [(.018, 0, .9), (.012, .014, 1.6), (0, .018, 1.5)], IRON, c=((r*k+.028)*math.cos(a), (r*k+.028)*math.sin(a), h*t-.008), n=5)
            for sg in (-1, 1): cord(mb, [Vector((sg*(r*.99+.07*math.sin(a)), .09*math.cos(a), h*.70+.09*math.sin(a)*.3-.09*math.sin(a))) for a in (math.pi*i/8 for i in range(9))], .020, KIRON)
        wf_molten(mb, R, 0, 0, h*.90, r*.87, wax, hot)
        wf_drips(mb, R, 0, 0, h*.99, r*1.02, wax, 11)

def wf_ladle(mb, R, a, b, wax):
    with tint(mb, KWOOD): rod(mb, R, a, b, .024)
    with tint(mb, KIRON): lathe(mb, [(0, -.05, .7), (.075, -.02, 1), (.095, .04, 1.3), (.075, .035, .5), (0, .01, .4)], IRON, c=b, n=L3(12, 8, 5))
    with tint(mb, wax): lathe(mb, [(.074, .03, 1.1), (0, .038, 1.2)], PLASTER, c=b, n=L3(12, 8, 5))

def wax_cauldron(R):
    """Calderone grande di rame sul focolare di pietra: braci, cera rossa, mestolo, ciocchi e pani di cera."""
    mb = MB()
    wf_stone_ring(mb, R, 0, 0, .66, .66, .24, 14)
    with tint(mb, WF_SOOT): lathe(mb, [(.66, .02, .6), (0, .05, .8)], PLASTER, n=L3(16, 10, 8))
    embers(mb, R, 0, 0, .04, 1.1, 1.1, 34, .0)
    for i in range(7):
        a = 6.2832*i/7+.3
        with tint(mb, '#6A4A34'): log(mb, R, (.12*math.cos(a), .12*math.sin(a), .10), (.82*math.cos(a), .82*math.sin(a), .07), .055, wob=.12, seg=1)
    for i, a in enumerate((-2.3, -1.6, -.85, .4, 2.6)):                                            # fiamme tra le pietre
        with put(mb, .50*math.cos(a), .50*math.sin(a), .08, math.degrees(a)+90):
            h = .30+.08*(i % 3); p = [(-.09, 0, 0), (.09, 0, 0), (.07, -.03, h*.45), (.02, -.05, h), (-.075, -.03, h*.5)]
            wf_glow(mb, p, '#FFD070', [.4, .4, .75, 1., .8])
    for a in (.52, 2.62, 4.71): lbox(mb, .40*math.cos(a)-.11, .40*math.cos(a)+.11, .40*math.sin(a)-.11, .40*math.sin(a)+.11, 0, .36, .75)
    wf_kettle(mb, R, 0, 0, .34, .56, .80, WF_COPPER, WF_RED, .35)
    wf_ladle(mb, R, (.86, -.30, 1.55), (.20, -.06, 1.08), WF_RED)
    for i, col in enumerate((WF_AMBER, WF_AMBER, WF_CREAM)): wf_cake(mb, R, -.98+.02*i, -.30, i*.095, .18, .09, col, i == 2)
    wf_cake(mb, R, -.86, -.62, 0, .14, .08, WF_RED, True)
    wf_logs(mb, R, .98, .34, (3, 2), .55, .07, 20)
    return mb, [((-.78, -.78, 0), (.78, .78, 1.2)), ((-1.18, -.78, 0), (-.72, -.10, .3))]

def wax_cauldron_b(R):
    """Due paioli appesi a una trave di ferro su forcelle di quercia, sopra un focolare lungo: cera d'ambra e cera rossa."""
    mb = MB()
    wf_stone_ring(mb, R, 0, 0, 1.0, .48, .18, 18)
    with tint(mb, WF_SOOT): quad(mb, [(-.9, -.4, .03), (.9, -.4, .03), (.9, .4, .03), (-.9, .4, .03)], PLASTER, .7)
    for x in (-.48, .48):
        embers(mb, R, x, 0, .05, .75, .65, 22, .34)
        for a in (-.5, .6): 
            with tint(mb, '#6A4A34'): log(mb, R, (x-.36*math.cos(a), -.36*math.sin(a), .10), (x+.36*math.cos(a), .36*math.sin(a), .12), .055, wob=.12, seg=1)
    for sg in (-1, 1):
        with tint(mb, KWOOD2):
            log(mb, R, (sg*1.22, 0, 0), (sg*1.22, 0, 1.86), .075, wob=.08)
            for q in (-1, 1): log(mb, R, (sg*1.22, q*.42, 0), (sg*1.22, 0, .74), .048, wob=.08, seg=1); log(mb, R, (sg*1.22, 0, 1.78), (sg*1.22, q*.14, 2.06), .045, wob=.05, seg=1)
        with tint(mb, KIRON): cut_box(mb, sg*1.22-.10, sg*1.22+.10, -.10, .10, .80, .09, 1.)
    with tint(mb, KIRON):
        rod(mb, R, (-1.40, 0, 1.92), (1.40, 0, 1.92), .038)
        cord(mb, [Vector((1.44, .12*math.cos(a), 1.92+.12*math.sin(a))) for a in (6.2832*i/10 for i in range(11))], .016, KIRON)
    for x, wax, hot, r in ((-.48, WF_AMBER, .7, .34), (.48, WF_RED, .35, .30)):
        z = .52; h = .46
        wf_kettle(mb, R, x, 0, z, r, h, '#4C4E58', wax, hot)
        with tint(mb, KIRON):
            bail = [Vector((x+r*math.cos(a), 0, z+h+.34*math.sin(a))) for a in (math.pi*i/10 for i in range(11))]
            cord(mb, bail, .016, KIRON)
            y_ = z+h+.34
            for i in range(int((1.92-y_)/.10)):
                zz = y_+.05+i*.10
                lst_bar(mb, (x, 0, zz-.06), (x, 0, zz+.06), .008) if i % 2 else cord(mb, [Vector((x+(.035 if i % 2 == 0 else 0)*math.cos(a), (.035 if i % 2 else 0)*math.cos(a), zz+.065*math.sin(a))) for a in (6.2832*k/8 for k in range(9))], .010, KIRON)
            cord(mb, [Vector((x+.05*math.cos(a), 0, 1.93+.05*math.sin(a))) for a in (math.pi*k/6 for k in range(7))], .016, KIRON)
    wf_ladle(mb, R, (.05, -.55, 1.45), (.40, -.08, .97), WF_RED)
    with put(mb, -1.62, -.20, 0):
        barrel(mb, R, .24, .50); wf_molten(mb, R, 0, 0, .46, .17, WF_AMBER, .25)
    for i in range(3): wf_cake(mb, R, 1.60+.015*i, -.22, i*.09, .17, .085, WF_RED, i == 2)
    return mb, [((-1.05, -.55, 0), (1.05, .55, 1.0)), ((-1.33, -.45, 0), (-1.10, .45, 2.1)), ((1.10, -.45, 0), (1.33, .45, 2.1)), ((-1.88, -.46, 0), (-1.36, .06, .52))]

def wax_rack(R):
    """Rastrelliera di candele a immersione (tre ordini di stanghe) e cassetta di bastoni di ceralacca, sgocciolatoio in basso."""
    mb = MB(); W = .95
    with tint(mb, KWOOD2):
        for sg in (-1, 1):
            plank(mb, R, (sg*W, 0, 1.12), (.11, .11, 2.20), long=2, bev=.025); plank(mb, R, (sg*W, 0, .055), (.14, .92, .11), long=1, bev=.025)
            for q in (-1, 1): rod(mb, R, (sg*W, q*.38, .10), (sg*W, 0, .66), .034)
            lathe(mb, [(.075, 2.22, .9), (.085, 2.27, 1.2), (0, 2.36, 1.1)], WOODS[1], c=(sg*W, 0, 0), n=L3(10, 7, 5))
        plank(mb, R, (0, 0, .30), (2*W+.12, .09, .10))
    for j, (z, h, r) in enumerate(((2.12, .40, .030), (1.60, .34, .036), (1.14, .26, .034))):
        for y in (-.15, .15):
            with tint(mb, KWOOD): rod(mb, R, (-W-.12, y, z), (W+.12, y, z), .022)
            for sg in (-1, 1):
                with tint(mb, KIRON): rod(mb, R, (sg*W, 0, z-.02), (sg*W, y, z-.02), .016)
            m = 9
            for i in range(m):
                x = -W+.16+i*(2*W-.32)/(m-1)+(.035 if y > 0 else -.02); col = (WF_CREAM, WF_AMBER, WF_RED, WF_CREAM)[(i//3+j) % 4]
                if R.random() < .08: continue
                hh = h*R.uniform(.82, 1.08)
                for dx in (-.031, .031) if y < 0 else (0,):
                    lst_bar(mb, (x, y, z+.022), (x+dx, y, z-.075), .005); wf_candle(mb, x+dx, y, z-.07, hh, r*(1 if y < 0 else 1.2), col, L3(5, 4, 3))
    # sgocciolatoio e cassette di bastoni
    with tint(mb, KWOOD):
        plank(mb, R, (0, 0, .48), (2*W-.1, .56, .05))
        for y in (-.28, .28): plank(mb, R, (0, y, .54), (2*W-.1, .035, .09))
    for x, col in ((-.55, WF_RED), (.0, '#6E2A40'), (.55, '#2E5A48')):
        with tint(mb, KWOOD2):
            for y in (-.20, .20): plank(mb, R, (x, y, .58), (.46, .03, .14))
            for q in (-.23, .23): plank(mb, R, (x+q, 0, .58), (.03, .40, .14), long=1)
        for j in range(2):
            for i in range(6-j):
                xx = x-.165+.066*i+.033*j
                with tint(mb, col): rod(mb, R, (xx, -.17+R.uniform(-.015, .015), .615+j*.052), (xx+R.uniform(-.006, .006), .17+R.uniform(-.015, .015), .615+j*.052), .026)
    for x, col in ((-.62, WF_AMBER), (-.20, WF_CREAM), (.55, WF_AMBER)): wf_cake(mb, R, x, -.30, 0, .15, .10, col, True)
    with put(mb, .28, .0, .0): barrel(mb, R, .16, .24); wf_molten(mb, R, 0, 0, .215, .11, WF_RED, .1)
    return mb, [((-W-.10, -.46, 0), (W+.10, .46, 2.3))]

def wax_bench(R):
    """Banco dei sigilli: piano di quercia, casellario delle matrici sul fondo, lettere sigillate, fornellino col cucchiaio di cera, candela."""
    mb = MB(); H = .86
    with tint(mb, KWOOD):
        for i in range(3): plank(mb, R, (0, -.27+i*.27, H-.04), (2.10, .262, .085), bev=.016)
    with tint(mb, KWOOD2):
        for x in (-.92, .92):
            for y in (-.32, .32): lathe(mb, [(.075, 0, .8), (.052, .09, 1), (.065, .16, 1.1), (.048, .30, .9), (.062, .55, 1.1), (.072, H-.08, 1)], WOODS[1], c=(x, y, 0), n=L3(10, 7, 4))
            plank(mb, R, (x, 0, .22), (.08, .64, .08), long=1)
        plank(mb, R, (0, .30, .24), (1.84, .07, .07))
        plank(mb, R, (.45, .0, .70), (.86, .66, .16))                                             # cassetti
        for x in (.24, .66):
            with tint(mb, KWOOD): cut_box(mb, x-.19, x+.19, -.36, -.33, .76, .12, 1.05)
            with tint(mb, WF_BRASS): lathe(mb, [(.022, 0, .9), (.03, .02, 1.3), (0, .035, 1.2)], PLASTER, c=(x, -.38, .69), n=L3(8, 6, 4))
        plank(mb, R, (-.45, .0, .26), (.86, .60, .045))
    for x, y, n in ((-.62, .0, 4), (-.25, .05, 2)):
        for i in range(n):
            with tint(mb, ('#5A2620', '#2C3040', '#3E3424', '#7A6038')[(i+n) % 4]): cut_box(mb, x-.17+R.uniform(-.02, .02), x+.17, y-.12, y+.12, .285+(i+1)*.065, .06, 1.05)
    # casellario
    with tint(mb, KWOOD2):
        for i in range(8): plank(mb, R, (-.93+i*.266, .42, H+.46), (.262, .04, .92), long=2)
        for x in (-1.06, -.53, 0, .53, 1.06): plank(mb, R, (x, .30, H+.45), (.045, .22, .90), long=2)
        for z in (H+.02, H+.32, H+.62): plank(mb, R, (0, .30, z), (2.12, .22, .035))
    with tint(mb, KWOOD):
        plank(mb, R, (0, .28, H+.93), (2.30, .32, .07), bev=.02)
        for sg in (-1, 1): rod(mb, R, (sg*1.06, .20, H+.55), (sg*1.06, -.05, H+.03), .025)
    for row, z in enumerate((H+.04, H+.34, H+.64)):
        for c_ in range(4):
            x0 = -1.03+c_*.53
            if (row*3+c_) % 5 == 2: [wf_scroll(mb, R, x0+.12+.10*i, .29, z+.0+(.06 if i == 1 else 0), .20, 90) for i in range(3)]
            elif (row+c_) % 4 == 3: [wf_letter(mb, R, x0+.23, .29, z+i*.014, .30, .16, R.uniform(-6, 6), i == 4) for i in range(5)]
            else: [wf_matrix(mb, R, x0+.11+i*.15, .27, z, 1.15+.2*((i+row) % 3 == 0)) for i in range(3)]
    seal(mb, 0, H+1.09, .26, .13)
    for i, x in enumerate((-.80, -.55, .55)): lst_lamp(mb, R, x, .30, H+.965, .62, False) if i == 2 else wf_cake(mb, R, x, .29, H+.965, .10, .09, WF_AMBER if i else WF_RED, True)
    # piano di lavoro
    with tint(mb, '#2F4A6E'): cut_box(mb, -.38, .30, -.34, .10, H+.006, .008, 1.0, .002)
    wf_letter(mb, R, -.12, -.16, H+.008, .34, .24, -8); wf_letter(mb, R, .17, .03, H+.008, .24, .16, 14, False)
    wf_matrix(mb, R, .10, -.22, H+.004, 1.5, '#3E2A22')
    for i in range(4): wf_letter(mb, R, -.62+R.uniform(-.015, .015), -.08, H+.004+i*.013, .26, .18, R.uniform(-12, 12), i == 3)
    for i, (x, y) in enumerate(((.34, -.24), (.45, -.14), (.33, -.08), (.50, -.28))): wf_matrix(mb, R, x, y, H, 1.0+.15*(i % 2))
    # fornellino di ferro col cucchiaio di cera
    with put(mb, .76, -.08, H):
        with tint(mb, KIRON):
            lathe(mb, [(.12, .08, .8), (.15, .10, 1.1), (.16, .14, 1.3), (.13, .14, .5), (0, .11, .4)], IRON, n=L3(14, 9, 6))
            for i in range(3): a = 2.1*i; rod(mb, R, (.13*math.cos(a), .13*math.sin(a), 0), (.10*math.cos(a), .10*math.sin(a), .10), .012)
        wf_molten(mb, R, 0, 0, .135, .12, '#FF7A30', .5)
        with tint(mb, WF_BRASS): lathe(mb, [(0, .17, .8), (.055, .18, 1), (.075, .22, 1.3), (.062, .218, .7)], PLASTER, n=L3(12, 8, 5)); rod(mb, R, (.06, 0, .21), (.30, -.10, .25), .012)
        wf_molten(mb, R, 0, 0, .212, .062, WF_RED, .25)
    wf_stick_candle(mb, R, -.90, -.20, H+.005, .24); wf_stick_candle(mb, R, -.86, .02, H+.005, .16, WF_AMBER)
    for i in range(3):
        with tint(mb, WF_RED): rod(mb, R, (.62+.05*i, -.36, H+.02), (.80+.05*i, -.28, H+.02), .018)
    with put(mb, -.20, -.74, 0):                                                                   # sgabello
        with tint(mb, KWOOD): lathe(mb, [(0, .46, .9), (.21, .46, .8), (.21, .53, 1.1), (0, .54, 1.)], WOODS[1], n=L3(14, 9, 6))
        with tint(mb, KWOOD2): [rod(mb, R, (.19*math.cos(2.09*i), .19*math.sin(2.09*i), 0), (.10*math.cos(2.09*i), .10*math.sin(2.09*i), .48), .03) for i in range(3)]
    hidden_tuft(mb, R, .3, .2)
    return mb, [((-1.08, -.42, 0), (1.08, .46, H)), ((-1.12, .18, H), (1.12, .46, H+1.0)), ((-.43, -.97, 0), (.03, -.51, .54))]

def wax_press(R):
    """Torchio dei sigilli: basamento di calcare, spalle di quercia, vite di ferro col bilanciere a due masse, piatto e matrice."""
    mb = MB()
    wf_block(mb, R, -.62, .62, -.40, .40, -.05, .36, .20, (.3, .55), .045)
    lbox(mb, -.72, .72, -.50, .50, .36, .48, 1.14)
    with tint(mb, KWOOD2):
        for sg in (-1, 1):
            plank(mb, R, (sg*.55, 0, 1.30), (.18, .30, 1.66), long=2, bev=.04)
            for q in (-1, 1): rod(mb, R, (sg*.55, q*.38, .50), (sg*.55, q*.10, 1.05), .048)
        plank(mb, R, (0, 0, 1.92), (1.46, .36, .28), bev=.05); plank(mb, R, (0, 0, 2.12), (1.56, .42, .09), bev=.03); plank(mb, R, (0, 0, .62), (.94, .50, .28), bev=.03)
    for sg in (-1, 1):
        with tint(mb, KIRON):
            for z in (.56, 1.86): 
                cut_box(mb, sg*.55-.12, sg*.55+.12, -.19, .19, z+.08, .08, 1.)
                for q in (-1, 1): lathe(mb, [(.028, 0, .9), (.018, .024, 1.6), (0, .028, 1.4)], IRON, c=(sg*.55, q*.19, z+.02), n=L3(8, 6, 4))
    # vite
    with tint(mb, KIRON):
        lathe(mb, [(.075, 1.05, .8), (.075, 1.78, 1.1)], IRON, n=L3(14, 9, 6))
        lathe(mb, [(.14, 1.72, .8), (.17, 1.77, 1.2), (.15, 1.79, .7)], IRON, n=L3(8, 8, 6))
        if C.lod < 2:
            m = L3(120, 48, 0); cord(mb, [Vector((.085*math.cos(6.2832*7*i/m), .085*math.sin(6.2832*7*i/m), 1.10+.62*i/m)) for i in range(m+1)], .014, KIRON)
        lathe(mb, [(.075, 2.16, 1), (.11, 2.19, 1.2), (.085, 2.34, 1), (0, 2.36, 1)], IRON, n=L3(14, 9, 6))
        rod(mb, R, (-.92, 0, 2.27), (.92, 0, 2.27), .032)
        for sg in (-1, 1):
            lathe(mb, [(0, -.11, .7), (.085, -.075, .9), (.115, 0, 1.3), (.085, .075, 1), (0, .11, 1.2)], IRON, c=(sg*.94, 0, 2.27), n=L3(14, 9, 6))
    with tint(mb, ROPE): cord(mb, [Vector((-.94, 0, 2.17)), Vector((-.90, -.20, 1.65)), Vector((-.66, -.22, 1.25))], .016, ROPE)
    # piatto premente, guide, matrice e documento
    with tint(mb, KIRON):
        cut_box(mb, -.36, .36, -.24, .24, 1.08, .10, 1.1)
        for sg in (-1, 1): rod(mb, R, (sg*.36, 0, 1.03), (sg*.47, 0, 1.03), .022)
    with tint(mb, WF_BRASS): lathe(mb, [(.16, .93, .8), (.17, .98, 1.3), (.11, .99, .8)], PLASTER, n=L3(16, 10, 6))
    with tint(mb, KIRON): cut_box(mb, -.34, .34, -.23, .23, .79, .035, .9)
    wf_letter(mb, R, 0, -.02, .79, .46, .32, 3)
    # cuneo di lettere finite, matrici di ricambio, ciotola di cera
    for i in range(5): wf_letter(mb, R, -.40+R.uniform(-.012, .012), -.28, .48+i*.013, .24, .17, R.uniform(-10, 10), i == 4)
    for i in range(4): wf_matrix(mb, R, .20+.11*i, -.38, .48, 1.2)
    with tint(mb, KWOOD): plank(mb, R, (.78, 0, 1.05), (.28, .34, .045))
    with tint(mb, KWOOD2): rod(mb, R, (.62, 0, .82), (.88, 0, 1.03), .025)
    for i in range(3): wf_matrix(mb, R, .72+.08*i, -.07+.07*(i % 2), 1.075, 1.3)
    with put(mb, -.88, -.30, 0):
        barrel(mb, R, .18, .42); wf_molten(mb, R, 0, 0, .385, .125, WF_RED, .2)
    with put(mb, .95, -.32, 0, 15):
        crate(mb, R, .40, .30)
        for i in range(4): wf_scroll(mb, R, -.09+.06*i, 0, .19+.02*(i % 2), .30, 90+R.uniform(-12, 12))
    seal(mb, 0, 1.92, -.19, .10)
    hidden_tuft(mb, R, 0, .15)
    return mb, [((-.72, -.50, 0), (.72, .50, 2.15)), ((-1.08, -.50, 0), (-.72, -.10, .45)), ((.73, -.55, 0), (1.18, -.08, .35))]

def wax_channel(R):
    """Canale di colata lungo 4 m in X: crogiolo acceso a sinistra, doccia di calcare in discesa con la cera rossa, paratoia, banco delle forme a destra."""
    mb = MB(); xa, xb = -1.45, .72; za, zb = 1.22, .90; zz = lambda x: lerp(za, zb, (x-xa)/(xb-xa))
    # crogiolo su fornello di conci
    wf_block(mb, R, -2.18, -1.42, -.40, .40, -.05, .86, .29, (.3, .5), .045, 1., (1, 2, 3))
    with put(mb, 0, -.40, 0):
        wf_ash(mb, R, arch_gap(-2.225, -1.375, -1.80, .22, .24), -.05, .86, .29, (.25, .4), .045)
        with tint(mb, WF_SOOT): quad(mb, [(-2.03, -.004, 0), (-1.57, -.004, 0), (-1.57, -.004, .47), (-2.03, -.004, .47)], PLASTER, .5)
        for i, (x, h) in enumerate(((-1.93, .24), (-1.80, .36), (-1.68, .27))):
            wf_glow(mb, [(x-.08, -.012-.002*i, .02), (x+.08, -.012-.002*i, .02), (x+.03, -.012-.002*i, h*.6), (x+.02, -.012-.002*i, h), (x-.05, -.012-.002*i, h*.55)], '#FFD070', [.35, .35, .8, 1., .8])
        with tint(mb, KIRON): [rod(mb, R, (x, -.035, .02), (x, -.035, .44), .012) for x in (-1.96, -1.80, -1.64)]
    lbox(mb, -2.26, -1.34, -.48, .48, .86, .97, 1.14)
    wf_kettle(mb, R, -1.80, .02, .95, .35, .50, '#4C4E58', WF_RED, .45)
    with tint(mb, KIRON): rod(mb, R, (-1.55, 0, 1.33), (-1.38, 0, za+.12), .045)
    # doccia di calcare
    m = L3(4, 3, 2)
    for i in range(m):
        a, b = lerp(xa, xb, i/m)+.006, lerp(xa, xb, (i+1)/m)-.006
        for y0, y1, h0, h1 in ((-.24, .24, -.16, -.05), (-.24, -.13, -.05, .09), (.13, .24, -.05, .09)):
            P_ = [(x, y, zz(x)+h) for h in (h0, h1) for y in (y0, y1) for x in (a, b)]
            q = R.uniform(.92, 1.1)
            for f, k, ax in (((0, 1, 5, 4), 1., 'xz'), ((3, 2, 6, 7), .9, 'xz'), ((4, 5, 7, 6), 1.12, 'xy'), ((2, 3, 1, 0), .68, 'xy'), ((2, 0, 4, 6), .9, 'yz'), ((1, 3, 7, 5), .9, 'yz')): lface(mb, [P_[j] for j in f], k*q, ax)
    n = L3(18, 9, 4)
    for i in range(n):
        a, b = lerp(xa, xb+.06, i/n), lerp(xa, xb+.06, (i+1)/n); ua, ub = .28+.24*n3((i*.8, 0, 0), 1.), .28+.24*n3(((i+1)*.8, 0, 0), 1.)
        ya, yb = .128*(1+.0*i), .128
        with tint(mb, WF_RED), fired(True):
            for s0, s1, c0, c1 in ((-ya, 0, .85, 1.25), (0, ya, 1.25, .85)):
                mb.add([(a, s0, zz(a)+.012), (b, s0, zz(b)+.012), (b, s1, zz(b)+.012+(.012 if s1 == 0 else 0)), (a, s1, zz(a)+.012+(.012 if s1 == 0 else 0))], [(0, 1, 2, 3)], [uv(LITC, u, .5) for u in (ua, ub, ub, ua)], [c0, c0, c1, c1], smooth=False)
    for x in (-.85, .12):                                                                          # pilastrini della doccia
        h = zz(x)-.17; wf_block(mb, R, x-.15, x+.15, -.17, .17, -.05, h-.10, .26, (.3, .5), .04); lbox(mb, x-.23, x+.23, -.27, .27, h-.10, h+.02, 1.12)
    # paratoia
    gx = -.35
    with tint(mb, KWOOD2):
        for y in (-.29, .29): plank(mb, R, (gx, y, zz(gx)+.10), (.07, .08, .52), long=2)
        plank(mb, R, (gx, 0, zz(gx)+.39), (.10, .72, .08)); plank(mb, R, (gx, 0, zz(gx)+.19), (.04, .26, .16))
    with tint(mb, KIRON): rod(mb, R, (gx, 0, zz(gx)+.24), (gx, 0, zz(gx)+.54), .016); cord(mb, [Vector((gx, .08*math.cos(a), zz(gx)+.60+.08*math.sin(a))) for a in (6.2832*i/10 for i in range(11))], .014, KIRON)
    # filo di cera che cade nel collettore del banco
    for s_ in (1, -1):
        with tint(mb, WF_RED), fired(True):
            sheet(mb, lambda u, v: Vector((xb+.06+.10*v**.6+s_*.0, (u-.5)*.20*(1-.45*v)+.004*s_, lerp(zz(xb)+.012, .79, v))), 2, L3(5, 3, 2), FIRE, 1.1, lambda u, v: (.2+.3*v, .5), flip=s_ < 0)
    # banco delle forme
    with tint(mb, KWOOD):
        for i in range(3): plank(mb, R, (1.45, -.30+i*.30, .70), (1.42, .29, .09), bev=.016)
    with tint(mb, KWOOD2):
        for x in (.86, 2.04):
            for y in (-.34, .34): plank(mb, R, (x, y, .33), (.11, .11, .66), long=2, bev=.02)
            plank(mb, R, (x, 0, .22), (.08, .70, .08), long=1)
        plank(mb, R, (1.45, 0, .22), (1.2, .09, .07))
    with tint(mb, KIRON): cut_box(mb, .76, 1.08, -.16, .16, .80, .055, 1.1); cut_box(mb, 1.02, 1.95, -.035, .035, .765, .02, 1.)
    wf_molten(mb, R, .92, 0, .805, .13, WF_RED, .4)
    for i, x in enumerate((1.22, 1.55, 1.88)):
        for j, y in enumerate((-.25, .25)):
            with tint(mb, '#B9A07A' if (i+j) % 2 else '#A8A29A'): lathe(mb, [(.135, 0, .75), (.15, .06, 1.15), (.12, .065, 1.2), (.105, .035, .6)], PLASTER, c=(x, y, .745), n=L3(14, 9, 6))
            if i == 0 or (i == 1 and j == 0): wf_molten(mb, R, x, y, .80, .108, WF_RED, .3 if i == 0 else .12)
            elif i == 1: wf_molten(mb, R, x, y, .785, .108, WF_AMBER, .5)
            else: wf_cake(mb, R, x, y, .775, .11, .045, WF_RED if j else WF_AMBER, True)
            with tint(mb, KIRON): rod(mb, R, (x, y*.12, .77), (x, y*.45, .775), .012)
    for i in range(4): wf_cake(mb, R, 2.02, .02, .745+i*.05, .10, .046, WF_RED if i % 2 else WF_CREAM, i == 3)
    wf_matrix(mb, R, 2.02, -.24, .745, 1.5)
    for x, y, col in ((1.15, -.05, WF_AMBER), (1.55, .05, WF_AMBER), (1.85, -.02, WF_CREAM)): wf_cake(mb, R, x, y, .265, .16, .10, col, True)
    with put(mb, .42, -.50, 0): barrel(mb, R, .18, .32); wf_molten(mb, R, 0, 0, .29, .125, WF_RED, .05)
    hidden_tuft(mb, R, 0, .1)
    return mb, [((-2.26, -.48, 0), (-1.34, .48, 1.5)), ((-1.45, -.28, 0), (.74, .28, 1.3)), ((.74, -.46, 0), (2.18, .46, .82))]

WEST_FOUNDRY = {"hold_arch_foundry": arch_foundry, "hold_arch_wax_cauldron_a": wax_cauldron, "hold_arch_wax_cauldron_b": wax_cauldron_b,
                "hold_arch_wax_rack": wax_rack, "hold_arch_wax_bench": wax_bench, "hold_arch_wax_press": wax_press, "hold_arch_wax_channel": wax_channel}
