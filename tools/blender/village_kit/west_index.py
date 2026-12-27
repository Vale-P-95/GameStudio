# ---------- Scrivenhold ovest, distretto degli archivi (estensione, tavola 6): la Torre degli Indici e l'arco d'ingresso.
# Calcare chiaro (materiale LIME), rame verderame, ferro, legno scuro, finestre accese con gli scaffali in controluce.
# La torre si sale: scala elicoidale esterna (1,3 m) dal fianco destro della porta fino al ballatoio a 15,2 m.
WIX_H, WIX_A0, WIX_SWEEP, WIX_STEP, WIX_W = 15.2, 300., 560., 8., 1.30
WIX_K = WIX_H/WIX_SWEEP
WIX_COPPER = ('#2E7D74', '#2A6D6E', '#3B8C7E', '#337A70', '#45907F')
WIX_WOOD, WIX_WOOD2 = '#6E4A32', '#4E3424'
WIX_BOOKS = ('#7A2E26', '#4A3A28', '#8A6434', '#2C3A52', '#9C7C48', '#3E5A40', '#D8C79E')

def wix_r(z): return lerp(4.25, 3.85, max(0., min(1., z/WIX_H)))
def wix_pol(r, a, z): a = math.radians(a); return Vector((r*math.cos(a), r*math.sin(a), z))

def wix_face(mb, pts, k=1., col=None):
    """Faccia libera: di calcare (UV in metri) oppure, con col, tinta sull'atlante."""
    n = (Vector(pts[1])-Vector(pts[0])).cross(Vector(pts[2])-Vector(pts[0]))
    if col is None:
        ax = 'xy' if abs(n.z) > max(abs(n.x), abs(n.y)) else None
        uvs = [(p[0]/TILE, p[1]/TILE) if ax else ((math.atan2(p[1], p[0])*math.hypot(p[0], p[1]))/TILE, p[2]/TILE) for p in pts]
        if not ax and max(u for u, _ in uvs)-min(u for u, _ in uvs) > 1.: uvs = [(u if u > 0 else u+2*math.pi*math.hypot(p[0], p[1])/TILE, v) for (u, v), p in zip(uvs, pts)]
        ks = k if isinstance(k, (list, tuple)) else [k]*len(pts)
        mb.add(pts, [tuple(range(len(pts)))], uvs, list(ks), LIME, smooth=False)
    else:
        ks = k if isinstance(k, (list, tuple)) else [k]*len(pts)
        with tint(mb, col): mb.add(pts, [tuple(range(len(pts)))], [uv(PLASTER, *q) for q in ((.1, .1), (.6, .15), (.65, .6), (.15, .55), (.4, .7), (.3, .3))[:len(pts)]], list(ks), smooth=False)

def wix_solid(mb, r0, r1, a0, a1, z0, z1, k=1., col=None, rise=0., inner=False, ends=True, bottom=True, n=1):
    """Settore d'anello pieno da r0 a r1, angoli a0..a1, quote z0..z1; rise = salita da a0 ad a1 (strisce elicoidali)."""
    for i in range(n):
        p, q = lerp(a0, a1, i/n), lerp(a0, a1, (i+1)/n); dp, dq = rise*i/n, rise*(i+1)/n
        A, B = wix_pol(r1, p, z0+dp), wix_pol(r1, q, z0+dq); C_, D = wix_pol(r1, q, z1+dq), wix_pol(r1, p, z1+dp)
        E, F = wix_pol(r0, p, z0+dp), wix_pol(r0, q, z0+dq); G, H = wix_pol(r0, q, z1+dq), wix_pol(r0, p, z1+dp)
        wix_face(mb, [A, B, C_, D], k, col); wix_face(mb, [D, C_, G, H], k*1.1, col)
        if bottom: wix_face(mb, [E, F, B, A], k*.62, col)
        if inner: wix_face(mb, [F, E, H, G], k*.75, col)
        if ends and i == 0: wix_face(mb, [E, A, D, H], k*.82, col)
        if ends and i == n-1: wix_face(mb, [B, F, G, C_], k*.82, col)

def wix_ring(mb, R, r0, r1, z0, z1, m, k=1., a0=0., a1=360., inner=False):
    """Anello di conci di calcare: fasce, cornicioni, zoccoli, ballatoio."""
    m = max(1, m if C.lod < 2 else m//2)
    for i in range(m):
        p, q = lerp(a0, a1, i/m), lerp(a0, a1, (i+1)/m); g = .12 if C.lod < 2 else 0.
        wix_solid(mb, r0, r1, p+g, q-g, z0, z1, k*R.uniform(.93, 1.08), inner=inner, ends=True)

def wix_wall(mb, R, rf, z0, z1, holes=(), course=.54, k=1.):
    """Muro tondo a conci smussati, giunti sfalsati e fughe in ombra. rf(z) = raggio. holes = [(angolo, mezza apertura in gradi, z basso, z alto)]."""
    n = max(1, round((z1-z0)/L3(course, course, 1.2))); zs = sorted({*[lerp(z0, z1, i/n) for i in range(n+1)], *[z for h in holes for z in h[2:] if z0 < z < z1]})
    zz = [zs[0]]
    for z in zs[1:]:
        if z-zz[-1] > .03: zz.append(z)
    for j, (za, zb) in enumerate(zip(zz, zz[1:])):
        cut = []
        for ac, hd, h0, h1 in holes:
            if h0 < (za+zb)/2 < h1:
                s = (ac-hd) % 360
                cut += [(s, s+2*hd)] if s+2*hd <= 360 else [(s, 360.), (0., s+2*hd-360)]
        free, at = [], 0.
        for s, e in sorted(cut):
            if s > at: free.append((at, s))
            at = max(at, e)
        if at < 360: free.append((at, 360.))
        off = R.uniform(0, 20)
        for s, e in free:
            m = max(1, math.ceil((e-s)/9.))                                                 # fondo delle fughe
            for i in range(m):
                p, q = lerp(s, e, i/m), lerp(s, e, (i+1)/m)
                wix_face(mb, [wix_pol(rf(za)-.012, p, za), wix_pol(rf(za)-.012, q, za), wix_pol(rf(zb)-.012, q, zb), wix_pol(rf(zb)-.012, p, zb)], .56 if C.lod < 2 else .95)
            if C.lod == 2: continue
            X_ = [s]; step = math.degrees(1.12/rf(za))*L3(1, 1.8, 3); x = s+step*(R.uniform(.3, .6) if j % 2 else R.uniform(.8, 1.1))
            while x < e-step*.4: X_.append(x); x += step*R.uniform(.75, 1.3)
            X_.append(e)
            for p, q in zip(X_, X_[1:]):
                g = .006; gd = math.degrees(g/rf(za)); c = .028; cd = math.degrees(c/rf(za)); d = .03+R.uniform(-.008, .016); e_ = k*R.choice((.88, .95, 1., 1.04, 1.10))
                if q-p < 2*(gd+cd)+.1: continue
                O = [(p+gd, za+g), (q-gd, za+g), (q-gd, zb-g), (p+gd, zb-g)]; I = [(p+gd+cd, za+g+c), (q-gd-cd, za+g+c), (q-gd-cd, zb-g-c), (p+gd+cd, zb-g-c)]
                if zb-za < .12: O = I = [(p+gd, za+g), (q-gd, za+g), (q-gd, zb-g), (p+gd, zb-g)]
                Po = [wix_pol(rf(z), a, z) for a, z in O]; Pi = [wix_pol(rf(z)+d, a, z) for a, z in I]
                wix_face(mb, Pi, [e_*.95, e_*.95, e_*1.05, e_*1.05])
                if C.lod == 0 and zb-za >= .12:
                    for i, kk in enumerate((.62, .82, 1.22, .86)): wix_face(mb, [Po[i], Po[(i+1) % 4], Pi[(i+1) % 4], Pi[i]], e_*kk)

def wix_bead(mb, pts, r, col):
    """Tondino leggero lungo una serie di punti (al posto della corda ritorta, troppo pesante qui)."""
    with tint(mb, col):
        for p, q in zip(pts, pts[1:]): lst_bar(mb, p, q, r)

def wix_shelves(mb, R, hw, sill, zs, y):
    """Scaffali d'archivio in controluce dietro i vetri: ripiani, montanti, faldoni e rotoli."""
    with tint(mb, '#3A281C'):
        z = sill
        while z < zs+hw*.7:
            half = hw if z <= zs else math.sqrt(max(0, hw*hw-(z-zs)**2))
            cut_box(mb, -half, half, y-.05, y+.03, z+.05, .05, 1., .004); z += .46
        for x in ((-hw*.34, hw*.34) if hw > .6 else (0,)): cut_box(mb, x-.025, x+.025, y-.06, y+.03, zs+hw*math.sqrt(1-(x/hw)**2)-.04, zs+hw*math.sqrt(1-(x/hw)**2)-.04-sill, 1., .004)
    if C.lod == 2: return
    z = sill+.05
    while z < zs+hw*.5:
        half = (hw if z+.3 <= zs else math.sqrt(max(0, hw*hw-(z+.3-zs)**2)))-.03; x = -half
        while x < half-.07:
            w = R.uniform(.06, .12)*L3(1, 2.2, 3); h = R.uniform(.22, .36); w = min(w, half-x)
            if R.random() < .14: x += w; continue
            yy = y-.035-R.uniform(0, .02); col = R.choice(WIX_BOOKS)
            wix_face(mb, [(x, yy, z), (x+w-.01, yy, z), (x+w-.01, yy, z+h), (x, yy, z+h)], R.uniform(.8, 1.1), col)
            if C.lod == 0: wix_face(mb, [(x, yy-.003, z+h*.7), (x+w-.01, yy-.003, z+h*.7), (x+w-.01, yy-.003, z+h*.7+.03), (x, yy-.003, z+h*.7+.03)], 1.1, KGOLD)
            x += w
        z += .46

def wix_book(mb, W, x, t, y0, y1, z, h, col, tilt=0.):
    """Libro in piedi col dorso verso -Y: dorso bombato con tre nervi e due filetti d'oro, piatti di tela, taglio di carta rientrato in testa."""
    with put(mb, x+t/2, 0, z, 0, 0, tilt):
        n = L3(4, 2, 1); a = t/2; P = [(-a, y1)]+[(-a*math.cos(math.pi*i/n), y0-a*.55*math.sin(math.pi*i/n)) for i in range(n+1)]+[(a, y1)]
        with tint(mb, col):
            for i, (p, q) in enumerate(zip(P, P[1:])): k = .72 if i in (0, n+1) else .82+.36*math.sin(math.pi*(i-.5)/n); mb.add([(*p, 0), (*q, 0), (*q, h), (*p, h)], [(0, 1, 2, 3)], [uv(PLASTER, .3+.05*i, v) for i, v in ((0, .2), (1, .2), (1, .5), (0, .5))], [k*.85, k*.85, k*1.1, k*1.1], smooth=False)
            mb.add([(*p, h) for p in P], [tuple(range(len(P)))], [uv(PLASTER, .5, .5)]*len(P), [.95]*len(P), smooth=False)
        with tint(mb, '#E6D9B8'): quad(mb, [(-a+.006, y0+.012, h+.002), (a-.006, y0+.012, h+.002), (a-.006, y1, h+.002), (-a+.006, y1, h+.002)], PLASTER, 1.05)
        if C.lod: return
        for zz, c, b in ((.16, KGOLD, .010), (.30, col, .016), (.52, col, .016), (.74, col, .016), (.86, KGOLD, .010)):
            with tint(mb, c):
                for i in range(1, n+1): p, q = P[i], P[i+1]; s_ = 1.09; mb.add([(p[0]*s_, y0+(p[1]-y0)*s_-.004, h*zz-b/2), (q[0]*s_, y0+(q[1]-y0)*s_-.004, h*zz-b/2), (q[0]*s_, y0+(q[1]-y0)*s_-.004, h*zz+b/2), (p[0]*s_, y0+(p[1]-y0)*s_-.004, h*zz+b/2)], [(0, 1, 2, 3)], [uv(PLASTER, .3, .3)]*4, [1.15]*4, smooth=False)
def wix_niche(mb, R, cx, hw, sill, zs):
    """Nicchia dei registri: armadio di quercia incassato nel pilone, tre palchetti di volumi interi, una lampada in alto e la grata di ferro che la chiude.
    Il fondo e' legno, non luce: i libri si leggono perche' la lampada li prende da davanti."""
    W, d, top = random.Random(repr((cx > 0, sill))), .42, zs+hw; n = L3(12, 8, 4); out = [(cx-hw, sill)]+arc(cx, hw, zs, n)+[(cx+hw, sill)]
    for (xa, za), (xb, zb) in zip(out, out[1:]+out[:1]): lface(mb, [(xa, .10, za), (xb, .10, zb), (xb, 0, zb), (xa, 0, za)], .70, 'yz' if abs(xa-xb) < abs(za-zb) else 'xy')
    with tint(mb, '#7A5234'):                                                                    # dentro: legno, piu' chiaro verso la lampada
        for (xa, za), (xb, zb) in zip(out, out[1:]+out[:1]): mb.add([(xa, d, za), (xb, d, zb), (xb, .10, zb), (xa, .10, za)], [(0, 1, 2, 3)], [uv(WOODS[0], .1, .2), uv(WOODS[0], .4, .2), uv(WOODS[0], .4, .8), uv(WOODS[0], .1, .8)], [.45, .45, .85, .85], smooth=False)
        g = [(x, d, z) for x, z in out]; mb.add(g, [tuple(range(len(g)))], [town_uv(.03+.40*((z-sill)/(top-sill))**3) for _, _, z in g], [.35+.45*(z-sill)/(top-sill) for _, _, z in g], smooth=False)
    TOWN_WARM[0] = .55; ks = (sill+.02, sill+.45, sill+.87)
    with tint(mb, '#8A5E3C'): [cut_box(mb, cx-hw+.004, cx+hw-.004, .11, d, z, .035, 1.1, .006) for z in ks]
    for j, z in enumerate(ks):
        x = cx-hw+.02; e = cx+hw-.02
        while x < e-.035:
            t = min(W.uniform(.042, .085)*L3(1, 1.6, 2.6), e-x); h = min(W.uniform(.25, .345), .36); gap = W.random()
            if j == 1 and gap < .12 and x > cx: break                                            # il posto di un volume in consultazione
            f0 = len(mb.f); wix_book(mb, W, x, t-.004, .17+W.uniform(-.015, .03), d-.01, z, h, W.choice(WIX_BOOKS[:6]), 5. if j == 1 and gap < .24 and x+t < e-.05 else 0.); town_warm(mb, f0, (.05, .09, .16)[j]*W.uniform(.8, 1.2), (1.,)); x += t+(.03 if j == 1 and gap < .24 else 0)
    f0 = len(mb.f)
    with tint(mb, '#D8C79E'):                                                                    # in alto, sotto l'arco, rotoli coricati
        for k, (px, pz) in enumerate(((-.17, 0), (-.05, 0), (.07, 0), (-.11, .10), (.01, .10)) if C.lod < 2 else ()): lathe_y(mb, cx+px, .16, d-.03, ks[2]+.40+pz, .052, L3(9, 6, 4), 1.0-.06*k)
    town_warm(mb, f0, .22, (1.,))
    with put(mb, cx, .10, zs+.26, s=.55): lantern(mb, R, 0, 0, 0)
    for i in range(m := L3(11, 7, 5)):                                                           # ghiera e davanzale come prima
        a = math.pi*(i+.5)/m; w = 2*(hw+.075)*math.tan(math.pi/2/m); key = i == m//2
        with put(mb, cx-hw*math.cos(a), 0, zs+hw*math.sin(a), 0, 0, math.degrees(a)-90): lbox(mb, -w/2+.006, w/2-.006, -.10-(.05 if key else 0), .02, 0, .15+(.08 if key else 0), 1.06+.08*(i % 2))
    for sg in (-1, 1): lbox(mb, cx+sg*(hw+.075)-.105, cx+sg*(hw+.075)+.105, -.13, .02, zs-.20, zs, 1.12)
    lbox(mb, cx-hw-.15, cx+hw+.15, -.20, .03, sill-.16, sill, 1.12)
    for px in (-.24, 0, .24): zt = zs+math.sqrt(max(0, hw*hw-px*px)); lst_bar(mb, Vector((cx+px, .045, sill)), Vector((cx+px, .045, zt)), .011)   # grata: tre ferri verticali, due orizzontali
    for z in (sill+.62, zs): lst_bar(mb, Vector((cx-hw, .045, z)), Vector((cx+hw, .045, z)), .012)
def lathe_y(mb, x, y0, y1, z, r, n, k):
    """Rotolo di carta coricato lungo Y: fianco e testa con la spirale scura."""
    C_ = [(x+r*math.cos(2*math.pi*i/n), z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    for i in range(n): a, b = C_[i], C_[(i+1) % n]; e = k*(.75+.35*math.sin(2*math.pi*(i+.5)/n)); mb.add([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], [(0, 3, 2, 1)], [uv(PLASTER, .3, .1*i)]*4, [e]*4, smooth=False)
    mb.add([(a, y0, b) for a, b in C_], [tuple(range(n))], [uv(PLASTER, .5, .5)]*n, [k*.9]*n, smooth=False); q = [(x+(a-x)*.45, y0-.002, z+(b-z)*.45) for a, b in C_]; mb.add(q, [tuple(range(n))], [uv(PLASTER, .5, .5)]*n, [k*.4]*n, smooth=False)
def wix_window(mb, R, a, rf, sill, hw=.55, spring=1.35, sill_floor=False):
    """Finestra ad arco su un'edicola piana: conci, ghiera, davanzale, vetro acceso, scaffali e grata di piombo."""
    zs = sill+spring; W = hw+.26; lo, hi = sill-(.0 if sill_floor else .18), zs+hw+.26; r = rf((lo+hi)/2)
    with put(mb, *wix_pol(r+.08, a, 0), a+90):
        lwall(mb, -W, W, lo, hi, [(0, hw, [(sill, zs)])], 1.04)
        for sg in (-1, 1): lface(mb, [(sg*W, .32, lo), (sg*W, 0, lo), (sg*W, 0, hi), (sg*W, .32, hi)][::-sg], .84, 'yz')
        lface(mb, [(-W, 0, hi), (W, 0, hi), (W, .32, hi), (-W, .32, hi)], 1.1, 'xy'); lface(mb, [(-W, .32, lo), (W, .32, lo), (W, 0, lo), (-W, 0, lo)], .7, 'xy')
        lbox(mb, -W-.05, W+.05, -.10, .02, hi-.02, hi+.10, 1.12)
        lopening(mb, R, 0, hw, sill, zs, True, .44, .17, False, sill_floor, glow='#D8903E')
        wix_shelves(mb, R, hw-.02, sill, zs, .38)
        if C.lod < 2:
            path = [(-hw, sill)]+arc(0, hw, zs, L3(8, 6, 4))+[(hw, sill)]
            wix_bead(mb, [Vector((x, .13, z)) for x, z in path], .045, WIX_WOOD2)
            with tint(mb, '#33333C'):
                lst_bar(mb, (0, .13, sill), (0, .13, zs+hw), .020); lst_bar(mb, (-hw, .13, zs), (hw, .13, zs), .020); lst_bar(mb, (-hw, .13, sill+.66), (hw, .13, sill+.66), .014)
    return (a, math.degrees((hw+.18)/r), lo+.05, hi-.05)

def wix_dial(mb, R, r):
    """L'indice: quadrante acceso con dodici linguette colorate, tacche, due lancette e ghiera dorata, senza lettere. Sul piano y = 0 verso -Y, centro nell'origine."""
    n = L3(48, 32, 16)
    with put(mb, 0, 0, 0, 0, 90):
        lathe(mb, [(r*1.30, -.25, .55), (r*1.30, .06, .8), (r*1.22, .16, 1.05), (r*1.10, .17, .9), (r*1.04, .08, .6), (r, .08, .5)], PLASTER, n=n)
        with tint(mb, KGOLD): lathe(mb, [(r*1.05, .07, .8), (r*1.01, .15, 1.15), (r*.95, .08, .8)], PLASTER, n=n); lathe(mb, [(r*.66, .07, .8), (r*.63, .11, 1.1), (r*.60, .07, .8)], PLASTER, n=n)
    with tint(mb, '#FFD489'), fired(True):
        mb.add([(0, -.07, 0)]+[(r*.96*math.cos(2*math.pi*i/n), -.07, r*.96*math.sin(2*math.pi*i/n)) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(LITC, .45, .45)]+[uv(LITC, .45+.1*math.cos(2*math.pi*i/n), .45+.1*math.sin(2*math.pi*i/n)) for i in range(n)], [1.05]+[.82]*n, smooth=False)
    for i in range(12):
        a0, a1 = math.pi/6*i+.05, math.pi/6*(i+1)-.05; P_ = [(q*math.cos(a), -.085, q*math.sin(a)) for q, a in ((r*.70, a0), (r*.92, a0), (r*.92, a1), (r*.70, a1))]
        wix_face(mb, P_, 1., (AWAX, ABLUE, '#3E6A48', '#B8863C')[i % 4])
        with tint(mb, KIRON):
            a = math.pi/6*i; lst_bar(mb, (r*.64*math.cos(a), -.095, r*.64*math.sin(a)), (r*.95*math.cos(a), -.095, r*.95*math.sin(a)), r*.016)
            if C.lod == 0:
                for q in (1, 2): b = a+q*math.pi/18; lst_bar(mb, (r*.52*math.cos(b), -.085, r*.52*math.sin(b)), (r*.58*math.cos(b), -.085, r*.58*math.sin(b)), r*.008)
    with tint(mb, KIRON):
        for ang, L_, w in ((math.radians(62), .80, .10), (math.radians(196), .56, .14)):
            d = Vector((math.cos(ang), 0, math.sin(ang))); s = Vector((-math.sin(ang), 0, math.cos(ang))); y = Vector((0, -.14 if L_ > .7 else -.12, 0))
            P_ = [y-d*r*.14+s*r*w*.25, y+d*r*L_*.72+s*r*w*.25, y+d*r*L_*.72+s*r*w*.6, y+d*r*L_, y+d*r*L_*.72-s*r*w*.6, y+d*r*L_*.72-s*r*w*.25, y-d*r*.14-s*r*w*.25]
            mb.add(P_, [(0, 6, 5, 1), (2, 4, 3), (1, 5, 4, 2)] if d.cross(s).y < 0 else [(1, 5, 6, 0), (3, 4, 2), (2, 4, 5, 1)], [uv(IRON, .3, .5)]*7, [1.]*7, smooth=False)
    with put(mb, 0, -.15, 0, 0, 90), tint(mb, KGOLD): lathe(mb, [(r*.12, 0, .7), (r*.10, .05, 1.15), (0, .08, 1)], PLASTER, n=L3(16, 10, 6))

def wix_dome(mb, R, prof, gores=16, c=(0, 0), dormers=()):
    """Cupola di rame verderame a spicchi, con costoloni e giunti. prof = [(raggio, z)] dalla gronda in su."""
    sub = L3(3, 2, 1); n = gores if C.lod < 2 else gores//2
    for g in range(n):
        a0, a1 = 360*g/n, 360*(g+1)/n; tone = WIX_COPPER[(g*3) % 5]
        for q, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
            with tint(mb, WIX_COPPER[(g*3+q) % 5] if (g+q) % 4 == 0 else tone):
                for s in range(sub):
                    p, e = lerp(a0, a1, s/sub), lerp(a0, a1, (s+1)/sub); bel = lambda t: 1+.035*math.sin(math.pi*t)
                    P_ = [wix_pol(r0*bel(s/sub), p, z0), wix_pol(r0*bel((s+1)/sub), e, z0), wix_pol(r1*bel((s+1)/sub), e, z1), wix_pol(r1*bel(s/sub), p, z1)]
                    mb.add([v+Vector((c[0], c[1], 0)) for v in P_], [(0, 1, 2, 3)], [uv(PLASTER, *t) for t in ((s/sub, q*.11), ((s+1)/sub, q*.11), ((s+1)/sub, q*.11+.1), (s/sub, q*.11+.1))], [.82+.22*(q/len(prof))]*4, smooth=False)
        pts = [wix_pol(r+.03, a0, z)+Vector((c[0], c[1], 0)) for r, z in prof]
        with tint(mb, '#5FA596'):
            for p, q in zip(pts, pts[1:]): lst_bar(mb, p, q, .045 if prof[0][0] > 2 else .025)
    if C.lod < 2 and prof[0][0] > 2:
        for r, z in prof[2:-1:2]: wix_bead(mb, [wix_pol(r*1.03+.01, 360*i/32, z) for i in range(33)], .026, '#2A625C')
    for a in dormers:
        r, z = prof[3]
        with put(mb, *wix_pol(r+.12, a, z), a+90):
            with tint(mb, '#D9B56A'), fired(True): quad(mb, [(-.18, -.02, .05), (.18, -.02, .05), (.18, -.02, .38), (-.18, -.02, .38)], LITC, 1.)
            with tint(mb, '#5FA596'):
                for x in (-.21, .21): plank(mb, R, (x, -.03, .21), (.07, .09, .42), long=2)
                plank(mb, R, (0, -.04, .02), (.52, .14, .06))
            for sg in (-1, 1):
                P_ = [(0, -.14, .66), (sg*.34, -.14, .38), (sg*.34, .55, .38), (0, .55, .66)]
                wix_face(mb, P_ if sg < 0 else P_[::-1], 1.0, WIX_COPPER[1])
            wix_face(mb, [(-.3, -.03, .40), (.3, -.03, .40), (0, -.03, .63)], .9, WIX_COPPER[3])

def wix_cupola(mb, R, z, s=1.):
    """Lanterna in cima: zoccolo, otto colonnine, vetri accesi, cappello di rame e guglia. Alta 4,1*s."""
    with put(mb, 0, 0, z, s=s):
        wix_ring(mb, R, .35, 1.12, 0, .22, 8, 1.05)
        with tint(mb, KGOLD): lathe(mb, [(.98, .22, .8), (.92, .34, 1.1), (.80, .36, .8)], PLASTER, n=L3(24, 16, 8))
        with tint(mb, '#FFC45C'), fired(True): lathe(mb, [(.66, .34, 1.), (.66, 1.55, 1.12)], LITC, n=8)
        for i in range(8):
            a = 45*i+22.5
            with tint(mb, KSTONE): lathe(mb, [(.11, .34, .8), (.075, .50, 1.1), (.065, 1.35, 1.), (.11, 1.52, 1.1)], PLASTER, c=tuple(wix_pol(.80, a, 0)), n=L3(8, 6, 4))
            if C.lod < 2: wix_bead(mb, [wix_pol(.80, a+45*t/4, 1.30+.24*math.sin(math.pi*t/4)) for t in range(5)], .035, KGOLD)
        wix_ring(mb, R, .5, 1.02, 1.54, 1.74, 8, 1.1)
        wix_dome(mb, R, [(1.14, 1.72), (.90, 1.86), (.80, 2.15), (.62, 2.45), (.34, 2.66), (.14, 2.74)], 8)
        with tint(mb, '#3A3C46'): rod(mb, R, (0, 0, 2.7), (0, 0, 4.1), .035)
        with tint(mb, KGOLD):
            lathe(mb, [(.09, 2.70, .8), (.17, 2.86, 1.15), (.06, 3.02, .9), (.11, 3.14, 1.1), (.03, 3.3, 1.)], PLASTER, n=L3(14, 9, 6))
            rod(mb, R, (-.30, 0, 3.62), (.30, 0, 3.62), .022)
            with put(mb, 0, 0, 4.02): lathe(mb, [(0, -.12, .8), (.09, 0, 1.15), (0, .12, 1)], PLASTER, n=L3(10, 7, 4))

def wix_copper_roof(mb, R, x0, x1, y0, y1, z0, z1, n=6):
    """Falda di rame a lastre con costoline: gronda (y0, z0), colmo (y1, z1)."""
    for i in range(n):
        a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n)
        wix_face(mb, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], 1.0, WIX_COPPER[(i*2) % 5])
        wix_face(mb, [(a, y1, z1-.08), (b, y1, z1-.08), (b, y0, z0-.08), (a, y0, z0-.08)], .7, WIX_WOOD2)
        wix_face(mb, [(a, y0, z0-.08), (b, y0, z0-.08), (b, y0, z0), (a, y0, z0)], 1.1, WIX_COPPER[4])
    with tint(mb, '#5FA596'):
        for i in range(n+1): x = lerp(x0, x1, i/n); lst_bar(mb, (x, y0, z0+.02), (x, y1, z1+.02), .026)

def wix_stair(mb, R):
    """Scala elicoidale: pedate di calcare, cosciale di legno, mensoloni, ringhiera di ferro con lanterne."""
    m = int(round(WIX_SWEEP/WIX_STEP)); rise = WIX_H/m; post = []
    for i in range(m):
        a = WIX_A0+WIX_STEP*i; z = rise*(i+1); r = wix_r(z); ri, ro = r-.06, r+WIX_W
        wix_solid(mb, ri, ro+.05, a, a+WIX_STEP*.96, z-.09, z, R.uniform(.90, 1.06))
        if z <= 1.6:                                                                          # primi gradini pieni fino a terra
            wix_solid(mb, ri, ro, a, a+WIX_STEP, -.3, z-.09, R.uniform(.85, 1.0), bottom=False)
        else:
            d = rise*WIX_STEP/WIX_STEP
            wix_solid(mb, ri, ro-.09, a, a+WIX_STEP, z-rise-.24, z-rise-.14, 1., WIX_WOOD2, rise=d, ends=i == m-1)       # sottoscala di assi
            wix_solid(mb, ro-.09, ro+.04, a, a+WIX_STEP, z-rise-.34, z-rise-.02, 1. if i % 2 else .9, WIX_WOOD, rise=d, ends=i == m-1)
            wix_face(mb, [wix_pol(ri, a, z-rise-.14), wix_pol(ro, a, z-rise-.14), wix_pol(ro, a, z-.09), wix_pol(ri, a, z-.09)], .6)
        if i % 5 == 2 and z > 2.2:                                                             # mensolone di legno con saetta
            aa = a+WIX_STEP*.5
            with tint(mb, WIX_WOOD):
                log(mb, R, wix_pol(r-.05, aa, z-.36), wix_pol(ro-.02, aa, z-.36), .085, .075, wob=.03, seg=1)
                log(mb, R, wix_pol(wix_r(z-1.35), aa, z-1.35), wix_pol(r+WIX_W*.78, aa, z-.42), .075, .06, wob=.03, seg=1)
            lbox_a = wix_r(z-1.35)
            wix_solid(mb, lbox_a-.02, lbox_a+.16, aa-1.6, aa+1.6, z-1.66, z-1.35, 1.12)
        post.append((a+WIX_STEP*.5, z, ro-.07))
    with tint(mb, KIRON):
        prev = None
        for i, (a, z, r) in enumerate([(WIX_A0, rise*.4, wix_r(0)+WIX_W-.07)]+post+[(WIX_A0+WIX_SWEEP, WIX_H, wix_r(WIX_H)+WIX_W-.07)]):
            p, top = wix_pol(r, a, z), wix_pol(r, a, z+1.0)
            if C.lod < 2 or i % 3 == 0: lst_bar(mb, p, top, .024 if i % 4 == 0 else .014)
            if C.lod == 0 and 0 < i: lst_bar(mb, wix_pol(r, a-WIX_STEP*.5, z-rise*.5), wix_pol(r, a-WIX_STEP*.5, z-rise*.5+1.0), .012)
            if prev:
                lst_bar(mb, prev[1], top, .032); lst_bar(mb, prev[0]+Vector((0, 0, .12)), p+Vector((0, 0, .12)), .018)
            prev = (p, top)
    for i in range(6, len(post), 11):
        a, z, r = post[i]
        with tint(mb, KIRON): lst_bar(mb, wix_pol(r, a, z), wix_pol(r, a, z+1.55), .035)
        lst_hung(mb, R, *wix_pol(r+.02, a, z+1.55), .02, 1.15)

def wix_balcony(mb, R):
    """Ballatoio in cima alla scala: lastre, modiglioni di calcare e ringhiera; aperto dove la scala sale."""
    r, H = wix_r(WIX_H), WIX_H; ro = r+WIX_W; a0 = (WIX_A0+WIX_SWEEP) % 360; a1 = a0+250
    wix_ring(mb, R, 3.35, ro+.06, H-.16, H, 18, 1.08, a0, a1)
    wix_ring(mb, R, r-.1, ro-.10, H-.30, H-.16, 14, .9, a0, a1)
    for i in range(12):
        a = a0+250*(i+.5)/12
        for q, z0, z1 in ((1.05, H-.50, H-.30), (.72, H-.74, H-.50), (.40, H-1.0, H-.74)):
            wix_solid(mb, r-.05, r+q, a-2.2, a+2.2, z0, z1, 1.02+.05*(i % 2))
    rr = ro-.07; m = L3(64, 36, 12)
    with tint(mb, KIRON):
        for i in range(m+1):
            a = a0+250*i/m
            lst_bar(mb, wix_pol(rr, a, H), wix_pol(rr, a, H+1.0), .03 if i % 8 == 0 else .013)
            if i:
                b = a0+250*(i-1)/m
                for h, t in ((1.0, .032), (.12, .018)): lst_bar(mb, wix_pol(rr, b, H+h), wix_pol(rr, a, H+h), t)
        for q in range(5): lst_bar(mb, wix_pol(lerp(3.5, rr, q/5), a1-.6, H), wix_pol(lerp(3.5, rr, q/5), a1-.6, H+1.0), .016)
        lst_bar(mb, wix_pol(3.5, a1-.6, H+1.0), wix_pol(rr, a1-.6, H+1.0), .032)
    for a in (a0+100, a1-2):
        with tint(mb, KIRON): lst_bar(mb, wix_pol(rr, a, H), wix_pol(rr, a, H+1.6), .035)
        lst_hung(mb, R, *wix_pol(rr, a, H+1.6), .02, 1.2)

def wix_porch(mb, R):
    """Portale d'ingresso in calcare con porta di quercia e pensilina di legno e rame."""
    r = wix_r(1.8)
    with put(mb, 0, -r-.22, 0):
        lwall(mb, -1.6, 1.6, -.3, 3.85, [(0, .95, [(-.3, 2.35)])], 1.05)
        for sg in (-1, 1): lface(mb, [(sg*1.6, .6, -.3), (sg*1.6, 0, -.3), (sg*1.6, 0, 3.85), (sg*1.6, .6, 3.85)][::-sg], .84, 'yz')
        lface(mb, [(-1.6, 0, 3.85), (1.6, 0, 3.85), (1.6, .6, 3.85), (-1.6, .6, 3.85)], 1.1, 'xy')
        lcourse(mb, -1.68, 1.68, 3.66, ((.14, .08), (.12, .18)))
        lopening(mb, R, 0, .95, .02, 2.35, False, .40, .28, False, False)
        hold_gate(mb, R, 0, .95, 2.35, .36, '#6A452C')
        with tint(mb, KGOLD):
            for x in (-.6, -.25, .25, .6):
                for z in (.5, 1.2, 1.9): cut_box(mb, x-.03, x+.03, .24, .30, z+.03, .06, 1.1)
        with put(mb, 0, -.12, 3.45): open_book(mb, R, 0, 0, .30)
        for sg in (-1, 1):
            lbox(mb, sg*1.38-.18, sg*1.38+.18, -.16, .02, -.3, 3.66, 1.08)
            with put(mb, sg*1.38, -.16, 2.55): lst_wall_lantern(mb, R)
        # pensilina
        with tint(mb, WIX_WOOD):
            for sg in (-1, 1):
                lbox(mb, sg*2.05-.2, sg*2.05+.2, -1.55, -1.15, -.3, .35, .98)
                log(mb, R, (sg*2.05, -1.35, .33), (sg*2.05, -1.35, 3.95), .11, .10, wob=.02)
                log(mb, R, (sg*2.05, -1.35, 3.95), (sg*2.05, .30, 4.55), .08, .08, wob=.02, seg=1)
                log(mb, R, (sg*2.05, -1.35, 3.2), (sg*1.35, -1.35, 3.95), .065, .06, wob=.02, seg=1)
                log(mb, R, (sg*2.05, -1.35, 3.2), (sg*2.05, -.55, 4.2), .065, .06, wob=.02, seg=1)
            log(mb, R, (-2.3, -1.35, 3.98), (2.3, -1.35, 3.98), .12, .12, wob=.02)
        wix_copper_roof(mb, R, -2.4, 2.4, -1.7, .35, 4.02, 4.78, 9)
        lbox(mb, -1.45, 1.45, -.75, 0, -.2, .02, .92); lbox(mb, -1.8, 1.8, -1.15, -.75, -.3, -.06, .86)

def wix_annex(mb, R):
    """Banco degli indici sotto la scala: tettoia di legno con schedari, tavolo, rotoli e casse."""
    a = 188.; r = wix_r(1.5)
    with put(mb, *wix_pol(r, a, 0), a+90):
        with tint(mb, WIX_WOOD):
            for x in (-1.7, 1.7):
                log(mb, R, (x, -1.75, 0), (x, -1.75, 2.55), .09, .085, wob=.03); log(mb, R, (x, -1.75, 2.5), (x, .1, 3.05), .07, .07, wob=.02, seg=1)
                log(mb, R, (x, -1.75, 2.0), (x*.68, -1.75, 2.55), .05, .05, wob=.02, seg=1)
            log(mb, R, (-1.95, -1.75, 2.55), (1.95, -1.75, 2.55), .10, .10, wob=.02)
        wix_copper_roof(mb, R, -2.0, 2.0, -2.05, .15, 2.60, 3.30, 7)
        with tint(mb, WIX_WOOD2):                                                             # schedario a cassettini
            cut_box(mb, -1.55, .35, -.45, .05, 1.85, 1.85, 1.)
        for i in range(6):
            for j in range(5):
                x, z = -1.50+.30*i, .18+.32*j
                with tint(mb, ('#8A6444', '#7A5236', '#9A7250')[(i+j*2) % 3]): cut_box(mb, x, x+.27, -.50, -.44, z+.28, .28, 1.)
                if C.lod < 2:
                    with tint(mb, KGOLD): cut_box(mb, x+.09, x+.18, -.525, -.50, z+.19, .05, 1.1, .004)
        with tint(mb, WIX_WOOD):
            plank(mb, R, (.3, -1.15, .84), (1.7, .7, .08))
            for x in (-.45, 1.05):
                for y in (-1.42, -.88): plank(mb, R, (x, y, .41), (.09, .09, .82), long=2)
        for i in range(9):
            x = -.35+.17*i+R.uniform(-.03, .03)
            with tint(mb, R.choice(WIX_BOOKS)): y_, _, h = -1.32+R.uniform(-.05, .1), R.random(), R.uniform(.05, .26) if i % 3 else .06; cut_box(mb, x, x+.13, y_, -1.02, .876+h, h, 1., .008)   # poggia sul tavolo
        for x, y in ((-.2, -1.38), (.5, -1.40), (1.0, -.95)):
            with tint(mb, KPAPER): log(mb, R, (x, y, .93), (x+.32, y+.08, .93), .045, .045, wob=.02, seg=1)
        with put(mb, 1.45, -.45, 0): barrel(mb, R, .27, .70, col='#8A6444')
        for i in range(7): lst_bar(mb, (1.45+.12*math.cos(i), -.45+.12*math.sin(i), .62), (1.45+.2*math.cos(i), -.45+.2*math.sin(i), 1.05+.04*(i % 3)), .035)
        for x, s, h in ((-1.45, .55, .42), (-1.40, .42, .34)):
            with put(mb, x, -1.45, .0 if s > .5 else .42): crate(mb, R, s, h)
        lst_hung(mb, R, .9, -1.6, 2.5, .12, .95); lst_lamp(mb, R, -.55, -1.2, .88, 1.1)

def wix_index_tower(R):
    """Torre degli Indici: fusto tondo di calcare con scala elicoidale esterna, finestre con gli scaffali, grande indice sul fronte,
    ballatoio, sala alta con otto finestroni, cupola di rame verderame e lanterna. Circa 28 m; porta a -Y."""
    mb = MB(); H = WIX_H
    # zoccolo a due gradoni
    wix_wall(mb, R, lambda z: 4.55, -.3, .55, (), .42, .92); wix_ring(mb, R, 4.1, 4.66, .55, .72, 26, 1.12)
    holes = [(270, math.degrees(1.5/wix_r(1.8)), -.3, 3.8), wix_window(mb, R, 270, wix_r, 5.2, .60, 1.35)]
    for a, sills in ((315, (2.7, 5.9)), (0, (4.0, 7.3)), (45, (5.3, 8.4)), (90, (6.6, 9.9)), (135, (1.5, 7.7)), (180, (9.0,)), (225, (3.2, 10.2))):
        for s in sills: holes.append(wix_window(mb, R, a, wix_r, s, .52 if s < 7 else .48, 1.3 if s < 9 else 1.15))
    wix_wall(mb, R, wix_r, .72, H-.3, holes, .55)
    wix_ring(mb, R, 3.3, wix_r(H)+.10, H-.3, H-.02, 24, 1.1)
    # indice
    with put(mb, 0, -wix_r(12.2)-.30, 12.2, s=.85):                                        # libero sopra la testa di chi sale
        wix_dial(mb, R, 1.50)
        for i in range(9):
            a = math.pi*(.08+.84*i/8)
            with put(mb, -2.08*math.cos(a), .14, 2.08*math.sin(a), 0, 0, math.degrees(a)-90): lbox(mb, -.34, .34, -.22, .2, -.04, .24+.08*(i == 4), 1.05+.08*(i % 2))
    # sala alta
    rd = lambda z: 3.45
    hd = [wix_window(mb, R, 22.5+45*i, rd, H+.75, .66, 1.80) for i in range(8) if i != 3]
    hd.append(wix_window(mb, R, 157.5, rd, H+.02, .66, 2.53, True))
    wix_wall(mb, R, rd, H-.05, H+3.75, hd, .52)
    for i in range(8):
        a = 45*i
        with put(mb, *wix_pol(3.45, a, 0), a+90):
            lbox(mb, -.24, .24, -.16, .08, H, H+.45, 1.02); lbox(mb, -.16, .16, -.12, .08, H+.45, H+3.35, 1.10); lbox(mb, -.26, .26, -.20, .08, H+3.35, H+3.62, 1.16)
    # cornicione
    wix_ring(mb, R, 3.3, 3.62, H+3.62, H+3.86, 26, 1.05)
    m = L3(40, 26, 12)
    for i in range(m): a = 360*(i+.5)/m; wix_solid(mb, 3.5, 3.92, a-1.6, a+1.6, H+3.86, H+4.08, 1.0)
    wix_ring(mb, R, 3.3, 4.08, H+4.08, H+4.30, 28, 1.14)
    wix_ring(mb, R, 3.3, 4.28, H+4.30, H+4.46, 22, 1.08)
    z = H+4.44
    wix_dome(mb, R, [(4.38, z), (4.02, z+.16), (3.80, z+.45), (3.70, z+1.05), (3.48, z+1.85), (3.00, z+2.65), (2.30, z+3.32), (1.50, z+3.80), (.95, z+4.02)], 16, dormers=[22.5+45*i for i in range(8)])
    for i in range(8):
        p = wix_pol(4.12, 45*i, z+.05)
        with tint(mb, KGOLD): lathe(mb, [(.09, 0, .8), (.05, .14, 1.1), (.13, .30, 1.15), (.04, .46, .9), (0, .72, 1.1)], PLASTER, c=tuple(p), n=L3(9, 6, 4))
    wix_cupola(mb, R, z+3.94, 1.0)
    wix_stair(mb, R); wix_balcony(mb, R); wix_porch(mb, R); wix_annex(mb, R)
    for a, z_ in ((318, 6.0), (42, 2.2)):
        with put(mb, *wix_pol(wix_r(z_)+.04, a, z_), a+90): lst_wall_lantern(mb, R)
    for a, z_ in ((243, 6.9), (300, 14.0)):
        with put(mb, *wix_pol(wix_r(z_)+.10, a, 0), a+90): lst_banner(mb, R, 0, z_-.1, 1.7 if z_ < 10 else 2.0, .75, -.16)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, wix_tower_coll()

# ---------- collisioni della torre: superfici chiuse, facce verso l'esterno
def wix_cslab(V, F, r0, r1, a0, a1, z0, z1, rise=0.):
    k = len(V)
    V += [tuple(wix_pol(r, a, z+d)) for a, d in ((a0, 0.), (a1, rise)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    F += [tuple(k+i for i in f) for f in ((1, 5, 6, 2), (2, 6, 7, 3), (0, 4, 5, 1), (4, 0, 3, 7), (0, 1, 2, 3), (5, 4, 7, 6))]

def wix_tower_coll():
    V, F = [], []
    def disc(r, z0, z1, n=16):
        k = len(V); V.extend(tuple(wix_pol(r, 360*i/n, z)) for z in (z0, z1) for i in range(n))
        F.extend((k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i) for i in range(n)); F.append(tuple(k+n+i for i in range(n))); F.append(tuple(k+i for i in range(n-1, -1, -1)))
    disc(4.55, -.3, .7); disc(4.23, .7, 5.0); disc(4.12, 5.0, 10.0); disc(4.00, 10.0, WIX_H); disc(3.56, WIX_H, 19.6)
    H, W = WIX_H, WIX_W; m = 35; d = WIX_SWEEP/m
    for i in range(m):
        a = WIX_A0+d*i; z = WIX_K*d*i; r = wix_r(z+.2)
        wix_cslab(V, F, r-.1, r+W, a, a+d, z-.18, z+.10, WIX_K*d)
        wix_cslab(V, F, r+W-.14, r+W, a, a+d, z+.10, z+1.15, WIX_K*d)
    a0 = (WIX_A0+WIX_SWEEP) % 360; r = wix_r(H)
    for i in range(12):
        p, q = a0+250*i/12, a0+250*(i+1)/12
        wix_cslab(V, F, 3.45, r+W+.06, p, q, H-.25, H); wix_cslab(V, F, r+W-.14, r+W, p, q, H, H+1.1)
    wix_cslab(V, F, 3.45, r+W, a0+249, a0+250.5, H, H+1.1)
    y = -wix_r(1.8)-.22
    B = [('mesh', V, F), ((-1.6, y, -.3), (-.95, y+.6, 3.85)), ((.95, y, -.3), (1.6, y+.6, 3.85)), ((-.95, y+.3, -.3), (.95, y+.6, 3.3)),
         ((-2.25, y-1.55, -.3), (-1.85, y-1.15, 4.0)), ((1.85, y-1.55, -.3), (2.25, y-1.15, 4.0))]
    a = 188.; c = wix_pol(wix_r(1.5), a, 0)
    V2, F2 = [], []
    def box(x0, x1, y0, y1, z0, z1):
        k = len(V2); t = math.radians(a+90)
        V2.extend((c.x+x*math.cos(t)-y_*math.sin(t), c.y+x*math.sin(t)+y_*math.cos(t), z) for x in (x0, x1) for y_ in (y0, y1) for z in (z0, z1))
        F2.extend(tuple(k+i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
    box(-1.55, .35, -.52, .05, 0, 1.85); box(-.55, 1.15, -1.5, -.8, 0, .9); box(1.18, 1.72, -.72, -.18, 0, .75); box(-1.73, -1.12, -1.75, -1.15, 0, .76)
    for x in (-1.7, 1.7): box(x-.09, x+.09, -1.84, -1.66, 0, 2.55)
    B.append(('mesh', V2, F2))
    return B

# ---------- arco d'ingresso del distretto
def wix_arch_gate(R):
    """Porta del distretto degli archivi: due piloni di calcare con nicchie di libri, arco di 4 m (chiave a 5,4), attico con l'indice,
    torrette con cupolini di rame, cancelli di ferro aperti, stendardi e lanterne. Passaggio lungo Y."""
    mb = MB(); X, Y, hw, zs, top = 3.7, 1.0, 2.0, 3.4, 6.45
    for s in (1, -1):                                                                          # fronte e retro
        with put(mb, 0, -Y*s, 0, 0 if s > 0 else 180):
            lwall(mb, -X, X, -.3, top, [(0, hw, [(-.3, zs)]), (-2.92, .40, [(1.35, 2.55)]), (2.92, .40, [(1.35, 2.55)])])
            m = L3(17, 13, 7)
            for i in range(m):
                a = math.pi*(i+.5)/m; key = i == m//2; w = (hw+.3)*math.tan(math.pi/2/m)
                with put(mb, -hw*math.cos(a), 0, zs+hw*math.sin(a), 0, 0, math.degrees(a)-90):
                    lbox(mb, -w+.008, w-.008, -.16-(.10 if key else 0)-(.03 if i % 2 else 0), .02, 0, .52+(.18 if key else 0), 1.04+.10*(i % 2))
                    lbox(mb, -w*1.14+.004, w*1.14-.004, -.22, .02, .52+(.18 if key else 0), .64+(.18 if key else 0), 1.16)
            for sg in (-1, 1):
                z = .55; q = 0
                while z < zs-.3:                                                                # conci dello stipite alternati
                    lbox(mb, *sorted((sg*(hw-.01), sg*(hw+(.55 if q % 2 else .36)))), -.14, .02, z+.008, z+.40, 1.0+.1*(q % 2)); z += .41; q += 1
                lbox(mb, *sorted((sg*(hw-.06), sg*(hw+.62))), -.20, .02, zs-.22, zs+.02, 1.14)
                z = .55; q = 0
                while z < top-.35:                                                              # cantonali
                    lbox(mb, *sorted((sg*(X-(.52 if q % 2 else .34)), sg*(X+.08))), -.12, .02, z+.008, z+.42, .98+.12*(q % 2)); z += .43; q += 1
                lbox(mb, *sorted((sg*(hw-.04), sg*(X+.16))), -.26, .04, -.3, .34, .96); lbox(mb, *sorted((sg*(hw-.02), sg*(X+.11))), -.19, .04, .34, .55, 1.10)
                x = sg*2.92                                                                     # nicchia con i libri
                wix_niche(mb, R, x, .40, 1.35, 2.55)
                lst_banner(mb, R, sg*2.98, 5.65, 2.05, .74, -.26)
                with put(mb, sg*2.30, -.05, 4.55): lst_wall_lantern(mb, R)
            lcourse(mb, -X-.12, X+.12, top-.12, ((.14, .12), (.16, .26), (.14, .40)))
            for i in range(L3(22, 22, 8)):
                m_ = L3(22, 22, 8); x = -X+(i+.5)*2*X/m_; lbox(mb, x-.08, x+.08, -.32, 0, top-.34, top-.12, .96)
            with put(mb, 0, -.36, 5.98): open_book(mb, R, 0, 0, .34)
    for sg in (-1, 1):                                                                        # fianchi e pareti del passaggio
        with put(mb, sg*X, 0, 0, 90*sg):
            lwall(mb, -Y, Y, -.3, top, [(0, .34, [(3.4, 4.5)])], .9)
            lopening(mb, R, 0, .34, 3.4, 4.5, True, .26, .14, False, False, False, glow='#D8903E')
            with put(mb, 0, -.02, 2.35): lst_wall_lantern(mb, R)
            lcourse(mb, -Y, Y, top-.12, ((.14, .12), (.16, .26), (.14, .40))); lcourse(mb, -Y, Y, .34, ((.12, .10),))
        for j in range(7):
            a, b = -.3+j*(zs+.3)/7, -.3+(j+1)*(zs+.3)/7
            cuts = (-Y, -.35, .45, Y) if j % 2 else (-Y, .05, Y)
            for y0, y1 in zip(cuts, cuts[1:]):
                e = R.uniform(.72, .86); P_ = [(sg*hw, y0+.006, a+.006), (sg*hw, y1-.006, a+.006), (sg*hw, y1-.006, b-.006), (sg*hw, y0+.006, b-.006)]
                lface(mb, P_[::-1] if sg > 0 else P_, e, 'yz')
            P_ = [(sg*(hw+.012), -Y, a), (sg*(hw+.012), Y, a), (sg*(hw+.012), Y, b), (sg*(hw+.012), -Y, b)]; lface(mb, P_[::-1] if sg > 0 else P_, .5, 'yz')
    n = L3(14, 10, 6); pts = arc(0, hw, zs, n)                                                 # volta a botte
    for i, ((xa, za), (xb, zb)) in enumerate(zip(pts, pts[1:])):
        lface(mb, [(xa, -Y, za), (xa, Y, za), (xb, Y, zb), (xb, -Y, zb)], .60+.08*(i % 2), 'xy')
    for y in (-.45, .45): wix_bead(mb, [Vector((x*.975, y, zs+(z-zs)*.975)) for x, z in pts], .075, '#B9AC92')
    lface(mb, [(-X, -Y, top+.30), (X, -Y, top+.30), (X, Y, top+.30), (-X, Y, top+.30)], .75, 'xy')
    # attico con l'indice e il tetto d'ardesia
    A, z0, z1 = 1.75, top+.30, top+1.95
    for s in (1, -1):
        with put(mb, 0, -.62*s, 0, 0 if s > 0 else 180):
            lwall(mb, -A, A, z0, z1, (), 1.0)
            with put(mb, 0, -.10, z0+.98): wix_dial(mb, R, .66)
            for sg in (-1, 1):
                lbox(mb, sg*1.55-.2, sg*1.55+.2, -.16, .02, z0, z1, 1.08)
                for k in range(5):
                    wix_book(mb, R, sg*1.10-.22+.09*k, .078, -.10, 0, z0+.10, .42+.05*(k % 3), WIX_BOOKS[k])
                lbox(mb, sg*1.10-.3, sg*1.10+.3, -.14, .02, z0, z0+.10, 1.14)
            lcourse(mb, -A, A, z1-.05, ((.12, .12), (.12, .24)))
    for sg in (-1, 1): lface(mb, [(sg*A, -sg*.62, z0), (sg*A, sg*.62, z0), (sg*A, sg*.62, z1), (sg*A, -sg*.62, z1)], .9, 'yz')
    zr = z1+1.15
    with put(mb, 0, 0, 0): slate_gable(mb, R, -A-.12, A+.12, .98, z1+.12, zr, AROOF, board=(1, 1))
    for sg in (-1, 1): lface(mb, [(sg*A, -sg*.62, z1), (sg*A, sg*.62, z1), (sg*A, 0, zr-.2)], .92, 'yz')
    with put(mb, 0, 0, zr+.1), tint(mb, KGOLD): lathe(mb, [(.10, 0, .8), (.06, .18, 1.1), (.16, .36, 1.15), (.04, .55, .9), (0, .95, 1.1)], PLASTER, n=L3(10, 7, 5))
    # torrette sui piloni
    for sg in (-1, 1):
        with put(mb, sg*2.80, 0, top+.30):
            wix_ring(mb, R, .2, .86, 0, .28, 8, 1.06)
            wix_wall(mb, R, lambda z: .68, .28, 1.55, [(270, 24, .42, 1.36), (90, 24, .42, 1.36), (0 if sg > 0 else 180, 24, .42, 1.36)], .32)
            for a in (270, 90, 0 if sg > 0 else 180):
                with put(mb, *wix_pol(.66, a, 0), a+90):
                    lopening(mb, R, 0, .24, .45, 1.08, True, .20, .10, False, False, False, glow='#E49A45')
                    lwall(mb, -.30, .30, .40, 1.40, [(0, .24, [(.45, 1.08)])], 1.05)
                    with tint(mb, '#33333C'): lst_bar(mb, (0, .08, .45), (0, .08, 1.32), .014); lst_bar(mb, (-.24, .08, .98), (.24, .08, .98), .012)
            wix_ring(mb, R, .2, .84, 1.55, 1.70, 10, 1.1); wix_ring(mb, R, .2, .94, 1.70, 1.82, 8, 1.14)
            wix_dome(mb, R, [(1.0, 1.80), (.84, 1.95), (.78, 2.25), (.62, 2.60), (.36, 2.88), (.12, 3.0)], 10)
            with tint(mb, KGOLD): lathe(mb, [(.12, 2.96, .8), (.07, 3.10, 1.1), (.13, 3.24, 1.15), (.03, 3.40, .9), (0, 3.95, 1.1)], PLASTER, n=L3(10, 7, 5))
        for y in (-1.0, 1.0):
            pinnacle(mb, sg*3.62, y*.92, top+.28, .62)
            pinnacle(mb, sg*1.98, y*.92, top+.28, .46)
    for sg in (-1, 1):                                                                        # cancelli di ferro aperti contro il passaggio
        x = sg*(hw-.10)
        with tint(mb, KIRON):
            for z in (.22, 1.15, 2.95): lst_bar(mb, (x, -.82, z), (x, .82, z), .035)
            m = L3(10, 8, 5)
            for i in range(m+1):
                y = lerp(-.82, .82, i/m); h = 3.05+.30*math.sin(math.pi*i/m)
                lst_bar(mb, (x, y, .10), (x, y, h), .022)
                with tint(mb, KGOLD): lathe(mb, [(.04, h, .8), (.052, h+.05, 1.1), (0, h+.17, 1)], IRON if C.lod == 2 else PLASTER, c=(x, y, 0), n=L3(6, 5, 4))
            if C.lod == 0:
                for i in range(m):
                    y = lerp(-.82, .82, (i+.5)/m); wix_bead(mb, [Vector((x, y+.07*math.cos(t), 1.62+.11*math.sin(t))) for t in (math.pi*q/3 for q in range(7))], .012, '#3A3A42')
    lst_hung(mb, R, 0, 0, zs+hw, .45, 1.6)
    with put(mb, 2.8, 0, 0): hidden_tuft(mb, R, 0, 1.0)                                  # dentro il pilone, non nel passaggio
    B = [((-X-.16, -Y-.26, -.3), (-hw, Y+.26, .55)), ((hw, -Y-.26, -.3), (X+.16, Y+.26, .55)),
         ((-X, -Y, .55), (-hw+.16, Y, zs)), ((hw-.16, -Y, .55), (X, Y, zs)), ((-X, -Y, zs), (-1.6, Y, zs+1.2)), ((1.6, -Y, zs), (X, Y, zs+1.2)),
         ((-X, -Y, zs+hw-.45), (X, Y, top+.30)), ((-A, -.62, top+.30), (A, .62, top+1.95))]
    return mb, B

WEST_INDEX = {"hold_arch_index_tower": wix_index_tower, "hold_arch_gate": wix_arch_gate}
