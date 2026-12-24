# ---------- Scrivenhold, banchi di cibo e attrezzi di mestiere (tavole 196 e 197): rastrelliera delle salsicce, banco delle spezie,
# torchio per la carta, telaio da cucitura e tavolo delle torte. Fronte a -Y, z = 0 a terra, metri.
T197_PEWTER, T197_CLAY, T197_CRUST, T197_LINEN, T197_COPPER = '#9A9A9E', '#8A5A3A', '#D89A48', '#E6D9BC', '#A85C3C'

def _t197_tube(mb, pts, rad, col, n=None, k=1.):
    """Tubo liscio a tinta unita lungo pts, raggio per punto, teste chiuse."""
    n = n or L3(10, 6, 4); P_ = [Vector(p) for p in pts]; m = len(P_); rad = rad if isinstance(rad, (list, tuple)) else [rad]*m; vs, cs = [], []
    ref = Vector((0, 1, 0)) if abs((P_[-1]-P_[0]).normalized().y) < .8 else Vector((0, 0, 1))     # un solo riferimento: il tubo non si torce
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(ref).normalized(); t = s_.cross(d)
        for j in range(n): a = 2*math.pi*j/n; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rad[i]); cs.append(k*(1.+.18*math.sin(a)))
    F = [(i*n+j, (i+1)*n+j, (i+1)*n+(j+1) % n, i*n+(j+1) % n) for i in range(m-1) for j in range(n)]+[tuple(range(n)), tuple((m-1)*n+j for j in range(n))[::-1]]
    with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .3+.4*(j % n)/n, .5) for _ in range(m) for j in range(n)], cs)

def _t197_turn(mb, x, y, z, prof, col, n=None, r=None):
    """Solido di rotazione a tinta unita: prof = [(raggio, quota, luce)]."""
    with tint(mb, col): lathe(mb, prof, r or PLASTER, (x, y, z), n=n or L3(16, 10, 6))

def _t197_box(mb, x0, x1, y0, y1, z0, z1, col, k=1., c=.010):
    with tint(mb, col): cut_box(mb, x0, x1, y0, y1, z1, z1-z0, k, min(c, (z1-z0)*.3))

def _t197_beam(mb, R, a, b, w, d, col=KWOOD):
    """Trave squadrata tra due punti nel piano YZ o XZ."""
    a, b = Vector(a), Vector(b); v = b-a; L = v.length
    rot = v.to_track_quat('X', 'Z').to_matrix().to_4x4()
    with tint(mb, col): plank(mb, R, (a+b)/2, (L, w, d), rot, bev=.008)

def _t197_cloth(mb, x0, x1, path, col=T197_LINEN, stripe=AWAX):
    """Telo posato e ricadente: path = [(y, z)] dal retro al bordo davanti, a due facce, con orlo colorato in fondo."""
    n = len(path)-1
    def f(u, v):
        i = min(n-1, int(v*n)); t = v*n-i; y, z = (lerp(a, b, t) for a, b in zip(path[i], path[i+1])); h = min(1, v*2)
        return Vector((lerp(x0, x1, u)+.02*math.sin(v*5)*(u-.5), y-.012*math.sin(u*14)*h, z+.004*math.sin(u*11)))
    for fl in (False, True):
        g = lambda u, v, fl=fl: f(u, v)+Vector((0, 0, -.006 if fl else 0))
        with tint(mb, col): sheet(mb, g, L3(10, 6, 3), n*L3(3, 2, 1), PLASTER, lambda u, v: .9+.14*math.sin(u*11), flip=not fl)
    with tint(mb, stripe): sheet(mb, lambda u, v: f(u, .9+.06*v)+Vector((0, -.004, .004)), L3(10, 6, 3), 1, PLASTER, flip=True)

def _t197_stack(mb, R, x, y, z, w, d, h, rz=0, n=None):
    """Pila di fogli sfalsati."""
    n = n or L3(8, 4, 1)
    with put(mb, x, y, z, rz):
        for i in range(n):
            j, k = R.uniform(-.012, .012), R.uniform(-.012, .012)
            _t197_box(mb, -w/2+j, w/2+j, -d/2+k, d/2+k, h*i/n, h*(i+.93)/n, R.choice((KPAPER, '#E2D3B2', '#F1E7CF')), R.uniform(.92, 1.06), .004)

# ---- salsicce
def _t197_sausage(mb, x, y, z, L, bend):
    """Salsiccia appesa: z = attacco in alto."""
    m = L3(10, 6, 3); pts = [(x+bend*math.sin(math.pi*i/m), y, z-L*i/m) for i in range(m+1)]
    rad = [.052*max(.22, math.sin(math.pi*(.06+.88*i/m))**.35) for i in range(m+1)]
    _t197_tube(mb, pts, rad, '#9A3428')
    if C.lod < 2:
        for p in (pts[0], pts[-1]): _t197_turn(mb, p[0], p[1], p[2]-.016, [(.006, 0, .8), (.020, .016, 1), (.006, .032, .8)], '#C9A878', L3(8, 6, 4))

def sausage_rack(R):
    """Rastrelliera delle salsicce: zoccolo di calcare, pancone, due ritti con barra di ferro e ganci, tagliere, teglia, telo e lanterna."""
    mb = MB()
    for a, b in ((-1.0, -.34), (-.34, .33), (.33, 1.0)): lbox(mb, a+.004, b-.004, -.42, .42, 0, .13, 1.0+.06*(a < 0))
    for sx in (-.86, .86):
        for y in (-.30, .30): _t197_box(mb, sx-.055, sx+.055, y-.055, y+.055, .13, .60, KWOOD2)
        _t197_box(mb, sx-.06, sx+.06, -.30, .30, .22, .32, KWOOD2)
    for i in range(4): _t197_box(mb, -.97, .97, -.38+.19*i, -.195+.19*i, .60, .70, KWOOD, R.uniform(.9, 1.06))
    for sx in (-.84, .84):
        _t197_box(mb, sx-.06, sx+.06, .08, .20, .70, 2.08, KWOOD)
        _t197_box(mb, sx-.075, sx+.075, .065, .215, 2.08, 2.13, KIRON)
        for z in (.72, 1.90): _t197_box(mb, sx-.068, sx+.068, .072, .208, z, z+.09, KIRON)
        for sy in (-1, 1): _t197_beam(mb, R, (sx, .14+sy*.26, .70), (sx, .14+sy*.04, 1.02), .06, .07, KWOOD2)
        if C.lod == 0:
            for z in (.765, 1.945): _t197_turn(mb, sx, .07, z, [(.018, -.014, .8), (.014, .012, 1.3), (0, .018, 1)], KGOLD, 6)
    with tint(mb, KIRON): rod(mb, R, (-.98, .14, 1.96), (.98, .14, 1.96), .020)
    for i in range(6):
        x = -.56+.225*i; z = 1.96
        cord(mb, [Vector((x, .14+.028*math.sin(a), z+.028*math.cos(a))) for a in (math.pi*q/5 for q in range(-4, 3))]+[Vector((x, .14, z-.085))], .008, KIRON)
        _t197_sausage(mb, x, .14, z-.085, (.46, .52, .48, .62, .55, .58)[i], (.03, .035, -.02, .06, -.035, .02)[i])
    _t197_box(mb, -.80, -.14, -.31, .13, .70, .735, T197_CLAY, 1.15)
    for x, y, a in ((-.62, -.10, .25), (-.42, -.17, -.15)):
        d = Vector((math.cos(a), math.sin(a), 0))*.12; c = Vector((x, y, .785))
        _t197_tube(mb, [c-d, c-d*.7, c+d], [.030, .050, .050], '#9A3428')
        with put(mb, *(c+d), math.degrees(a)), tint(mb, '#D8786A'):
            with put(mb, 0, 0, 0, 0, 0, 90): lathe(mb, [(.049, 0, .9), (0, .006, 1.2)], PLASTER, n=L3(10, 6, 4))
        if C.lod == 0:
            for _ in range(5): p = c+d*1.07+Vector((-math.sin(a), math.cos(a), 0))*R.uniform(-.025, .025); _t197_box(mb, p.x-.006, p.x+.006, p.y-.006, p.y+.006, p.z+R.uniform(-.03, .018), p.z+.028, '#F0DCC0')
    _t197_turn(mb, .42, -.08, .70, [(.25, 0, .7), (.30, .075, 1.1), (.315, .08, 1.25), (.285, .08, .9), (.24, .025, .6), (0, .022, .75)], '#4A4A54', L3(24, 14, 8))
    _t197_cloth(mb, .36, .70, [(-.16, .785), (-.30, .786), (-.385, .76), (-.41, .62), (-.42, .42)])
    with tint(mb, KIRON): rod(mb, R, (-.90, .14, 1.90), (-1.13, .14, 1.90), .016); rod(mb, R, (-.90, .14, 1.68), (-1.08, .14, 1.90), .010); rod(mb, R, (-1.10, .14, 1.90), (-1.10, .14, 1.80), .007)
    with put(mb, -1.10, .14, 1.37): lantern_box(mb, R, .065, .095, .22)
    return mb, [((-1.0, -.42, 0), (1.0, .42, .74)), ((-.90, .06, .74), (-.78, .22, 2.13)), ((.78, .06, .74), (.90, .22, 2.13))]

# ---- spezie
def _t197_bowl(mb, R, x, y, z, r, col, spice, hh):
    _t197_turn(mb, x, y, z, [(r*.55, 0, .65), (r*.95, r*.40, 1.0), (r*1.05, r*.55, 1.25), (r*.90, r*.55, .7), (r*.82, r*.45, .55)], col)
    with tint(mb, spice): lathe(mb, [(r*.90, r*.47, .75), (r*.62, r*.47+hh*.55, 1.0), (r*.28, r*.47+hh*.92, 1.1), (0, r*.47+hh, 1.15)], PLASTER, (x, y, z), n=L3(16, 10, 6), wob=.06, seed=R.random()*9)

def _t197_drawer(mb, R, x, z, w, h, out, fill):
    """Cassetto: frontale con anello d'ottone; se aperto mostra le sponde e i grani."""
    y = -.33-out
    _t197_box(mb, x-w/2, x+w/2, y-.028, y, z, z+h, KWOOD, R.uniform(.98, 1.14))
    if out:
        for sx in (-1, 1): _t197_box(mb, x+sx*(w/2-.02)-.012, x+sx*(w/2-.02)+.012, y, -.30, z+.015, z+h*.82, KWOOD2)
        _t197_box(mb, x-w/2+.02, x+w/2-.02, y, -.30, z+.015, z+h*.66, fill, .7)
        if C.lod < 2:
            for _ in range(L3(34, 10, 0)): p = (x+R.uniform(-w/2+.05, w/2-.05), R.uniform(y+.018, -.345), z+h*.66); s = R.uniform(.011, .018); _t197_turn(mb, *p, [(s, 0, .8), (s*.7, s*.9, 1.15), (0, s*1.2, 1)], fill, 5)
    cord(mb, [Vector((x+.032*math.sin(a), y-.038, z+h*.45+.032*math.cos(a))) for a in (2*math.pi*i/10 for i in range(11))], .007, KGOLD)
    _t197_turn(mb, x, y-.034, z+h*.45+.020, [(.010, 0, .8), (.016, .012, 1.2), (.006, .026, 1)], KGOLD, 6)

def spice_counter(R):
    """Banco delle spezie: cassettiera di legno con tre file di cassetti, piano di pietra, ciotole colme, vaso d'ottone, paletta, ampolla e telo."""
    mb = MB()
    for x in (-.60, .60):
        for y in (-.29, .29): _t197_box(mb, x-.075, x+.075, y-.07, y+.07, 0, .10, KWOOD2)
    _t197_box(mb, -.66, .66, -.33, .33, .08, .86, KWOOD2)
    _t197_box(mb, -.68, .68, -.35, .34, .08, .14, KWOOD, 1.0)
    for sx in (-1, 1): _t197_box(mb, sx*.645-.035, sx*.645+.035, -.365, -.32, .14, .86, KWOOD, .95)
    for row, z in enumerate((.165, .395, .625)):
        for col in range(3):
            out, fill = ((0, None), (0, None), (0, None)) [col] if row != 1 else ((.17, '#8A6A2E'), (.13, '#6E8434'), (.19, '#A8342A'))[col]
            _t197_drawer(mb, R, -.40+.40*col, z, .375, .21, out, fill)
    lbox(mb, -.72, .72, -.40, .38, .86, .95, 1.1)
    for x, y, r, sp, hh in ((-.50, -.02, .135, '#E0A020', .11), (.14, .11, .145, '#B8261E', .13), (-.22, -.20, .125, '#3A3E50', .045), (.22, -.22, .12, '#F2EEE4', .065), (.47, .02, .11, '#7A8A3A', .04)):
        _t197_bowl(mb, R, x, y, .95, r, T197_CLAY, sp, hh)
    _t197_turn(mb, -.14, .17, .95, [(.08, 0, .7), (.12, .06, 1.1), (.125, .15, 1), (.085, .20, .8), (.10, .215, 1.2), (.06, .25, 1), (.015, .265, .9), (.03, .29, 1.25), (0, .31, 1)], KGOLD)
    _t197_tube(mb, [(.47, .02, 1.02), (.55, .10, 1.09), (.63, .18, 1.15)], [.012, .014, .022], T197_CLAY)
    _t197_turn(mb, .63, -.08, .95, [(.042, 0, .8), (.05, .02, 1.1), (.048, .10, 1.2), (.02, .125, .9), (.022, .15, 1.1), (0, .155, 1)], '#B08A28', L3(10, 8, 5))
    _t197_cloth(mb, .40, .66, [(-.19, .985), (-.32, .975), (-.405, .957), (-.425, .86)])
    return mb, [((-.72, -.40, 0), (.72, .38, .96))]

# ---- torchio
def _t197_screw(mb, z0, z1, r=.050):
    n = max(2, int((z1-z0)/L3(.034, .068, .2))); h = (z1-z0)/n
    prof = [p for i in range(n) for p in ((r*.72, z0+h*i, .6), (r, z0+h*(i+.5), 1.25))]+[(r*.72, z1, .6)]
    with tint(mb, KIRON): lathe(mb, prof, IRON, n=L3(12, 8, 5)) if C.lod < 2 else lathe(mb, [(r*.9, z0, .8), (r*.9, z1, 1)], IRON, n=5)

def paper_press(R):
    """Torchio per la carta: banco basso, basamento a cornice, due ritti, traversa, vite con manubrio di legno, piatto e risma."""
    mb = MB()
    for x in (-.46, .46):
        for y in (-.30, .30): _t197_box(mb, x-.065, x+.065, y-.065, y+.065, 0, .38, KWOOD2)
        _t197_box(mb, x-.045, x+.045, -.30, .30, .12, .19, KWOOD2)
    _t197_box(mb, -.56, .56, -.40, .40, .38, .45, KWOOD, .95)
    for x in (-.40, .40):
        for y in (-.28, .28): _t197_box(mb, x-.07, x+.07, y-.07, y+.07, .45, .53, KWOOD2)
    _t197_box(mb, -.50, .50, -.36, .36, .53, .63, KWOOD)
    for y in (-.33, .33): _t197_box(mb, -.50, .50, y-.045, y+.045, .63, .655, KWOOD, 1.15)
    for x in (-.455, .455): _t197_box(mb, x-.045, x+.045, -.285, .285, .63, .655, KWOOD, 1.1)
    _t197_stack(mb, R, 0, -.02, .632, .60, .46, .13, 0, L3(11, 5, 1))
    _t197_box(mb, -.19, .17, -.42, -.20, .657, .662, '#F1E7CF', 1.05, .001)
    _t197_box(mb, -.28, .28, -.22, .20, .765, .86, KWOOD, 1.05, .016)
    for sx in (-1, 1):
        x = sx*.39
        _t197_box(mb, x-.065, x+.065, -.07, .07, .63, 1.24, KWOOD, .95)
        _t197_box(mb, x-.075, x+.075, -.082, .082, .63, .73, KIRON)
        _t197_box(mb, x-.072, x+.072, -.078, .078, 1.02, 1.09, KGOLD, .9, .004)
        for dx in (-.045, .045):
            if C.lod < 2: _t197_turn(mb, x+dx, -.088, .68, [(.018, -.014, .8), (.014, .012, 1.3), (0, .02, 1)], KGOLD, 6)
    _t197_box(mb, -.53, .53, -.095, .095, 1.20, 1.37, KWOOD, 1.0, .018)
    for x in (-.39, .39):
        with put(mb, x, -.096, 1.285, 0, 90), tint(mb, KIRON): lathe(mb, [(.036, 0, .8), (.026, .018, 1.2), (0, .026, 1)], IRON, n=L3(8, 6, 4))
    for z, r in ((.86, .105), (1.37, .095)):
        _t197_turn(mb, 0, 0, z, [(r, 0, .7), (r*.95, .028, 1.15), (r*.72, .045, .8), (0, .048, 1)], KIRON if z < 1 else KGOLD)
    _t197_screw(mb, .90, 1.20); _t197_screw(mb, 1.41, 1.56)
    _t197_turn(mb, 0, 0, 1.55, [(.065, 0, .8), (.075, .015, 1.15), (.070, .10, 1), (.035, .12, .8), (.028, .145, 1.2), (0, .155, 1)], KIRON)
    with tint(mb, KIRON): rod(mb, R, (-.18, 0, 1.60), (.18, 0, 1.60), .022)
    for sx in (-1, 1): _t197_tube(mb, [(sx*x, 0, 1.60) for x in (.15, .17, .22, .31, .35, .37)], [.022, .034, .028, .042, .036, .010], '#8A4E2C')
    return mb, [((-.56, -.40, 0), (.56, .40, .66)), ((-.53, -.10, .66), (.53, .10, 1.70))]

# ---- telaio da cucitura
def _t197_table(mb, R, w, d, h, n=4):
    """Tavolo a cavalletti: piano di assi a quota h, gambe a X e traversa."""
    for i in range(n): _t197_box(mb, -w/2, w/2, -d/2+d*i/n+.003, -d/2+d*(i+1)/n-.003, h-.06, h, KWOOD, R.uniform(.9, 1.06))
    for x in (-w/2+.16, w/2-.16):
        for sg in (-1, 1): _t197_beam(mb, R, (x+sg*.012, -sg*(d/2-.08), .03), (x+sg*.012, sg*(d/2-.14), h-.08), .075, .065, KWOOD2)
        _t197_box(mb, x-.05, x+.05, -d/2+.04, d/2-.04, h-.11, h-.058, KWOOD2)
        for y in (-d/2+.08, d/2-.08): _t197_box(mb, x-.055, x+.055, y-.07, y+.07, 0, .06, KWOOD2)
    _t197_box(mb, -w/2+.12, w/2-.12, -.032, .032, h*.45-.035, h*.45+.035, KWOOD2)

def stitching_frame(R):
    """Telaio da cucitura sul tavolo: due fianchi a cavalletto, due traverse, quattro pioli con le corde, filo rosso, ago, risme, mazzetta legata e rocchetto."""
    mb = MB(); H = .76; _t197_table(mb, R, 1.30, .72, H)
    for x in (-.50, .14):
        _t197_box(mb, x-.035, x+.035, -.27, .27, H, H+.055, KWOOD2)
        for sg in (-1, 1):
            _t197_beam(mb, R, (x, sg*.235, H+.045), (x, sg*.165, H+.38), .055, .055)
            _t197_beam(mb, R, (x, sg*.225, H+.06), (x, -sg*.03, H+.20), .040, .045, KWOOD2)
            if C.lod < 2: _t197_turn(mb, x+(-.04 if x < 0 else .04), sg*.23, H+.03, [(.015, -.012, .8), (.012, .012, 1.3), (0, .016, 1)], KGOLD, 6)
    for y in (-.17, .17):
        _t197_box(mb, -.58, .22, y-.028, y+.028, H+.36, H+.425, KWOOD, 1.08)
        for x in (-.55, .19): _t197_box(mb, x-.030, x+.030, y-.033, y+.033, H+.355, H+.43, KGOLD, .9, .004)
    for i, x in enumerate((-.40, -.24, -.08, .08)):
        for y in (-.17, .17): _t197_turn(mb, x, y, H+.425, [(.014, 0, .8), (.012, .08, 1.1), (.017, .09, 1.2), (0, .10, 1)], T197_CLAY, L3(8, 6, 4))
        col = AWAX if i == 1 else '#D8C49A'
        cord(mb, [Vector((x, .17, H+.46)), Vector((x+.01, -.17, H+.46))], .006, col)
        cord(mb, [Vector((x+.01, -.17, H+.46)), Vector((x+.012, -.205, H+.40)), Vector((x+.012, -.17, H+.355))], .006, col)
    _t197_stack(mb, R, -.18, .01, H, .44, .30, .085)
    cord(mb, [Vector(p) for p in ((-.24, .17, H+.465), (-.20, -.02, H+.33), (-.10, -.19, H+.44), (-.03, -.24, H+.10), (-.01, -.27, H+.008), (.06, -.31, H+.006), (.02, -.335, H+.006), (.10, -.34, H+.006), (.18, -.29, H+.006))], .006, AWAX)
    _t197_tube(mb, [(-.24, -.05, H+.38), (-.08, -.11, H+.40), (.02, -.15, H+.41)], [.002, .006, .004], '#C8CCD4', L3(6, 4, 3))
    bale(mb, R, .40, -.08, H, .25, .18, .075, -14)
    _t197_stack(mb, R, .42, .19, H, .27, .20, .045, 9)
    with put(mb, .34, -.29, H+.048, 25):
        with put(mb, 0, 0, 0, 0, 0, 90):
            for z in (-.075, .060): _t197_turn(mb, 0, 0, z, [(0, 0, .8), (.048, 0, .9), (.048, .015, 1.15), (0, .015, 1)], '#A8825A', L3(12, 8, 6))
            _t197_turn(mb, 0, 0, -.060, [(.030, 0, .8), (.038, .02, 1.1), (.033, .045, .8), (.039, .07, 1.15), (.033, .095, .8), (.036, .12, 1)], '#D8C49A', L3(12, 8, 6))
    return mb, [((-.65, -.36, 0), (.65, .36, H)), ((-.58, -.24, H), (.22, .24, H+.43))]

# ---- torte
def _t197_pie(mb, R, x, y, z, r=.15, cut=False):
    """Torta a graticcio nella teglia di peltro; cut = manca uno spicchio davanti e si vede il ripieno."""
    a0, a1 = (-1.0, 4.55) if cut else (0, 2*math.pi); n = L3(28, 16, 8)
    def ring(prof, col, wob=0.):
        P_ = [(rr, zz, s) for rr, zz, s in prof]; m = len(P_)
        vs = [(x+rr*(1+wob*math.sin(9*a))*math.cos(a), y+rr*(1+wob*math.sin(9*a))*math.sin(a), z+zz) for a in (lerp(a0, a1, i/n) for i in range(n+1)) for rr, zz, _ in P_]
        with tint(mb, col): mb.add(vs, [(i*m+q, (i+1)*m+q, (i+1)*m+q+1, i*m+q+1) for i in range(n) for q in range(m-1)], [uv(PLASTER, tri_wave(i*.17), .2+.6*q/(m-1)) for i in range(n+1) for q in range(m)], [s for _ in range(n+1) for *_, s in P_])
    ring([(r*.80, 0, .65), (r*1.02, .045, 1.05), (r*1.10, .052, 1.3), (r*.98, .052, .8)], T197_PEWTER)
    ring([(r*1.02, .050, .7), (r*.99, .072, 1.0), (r*.90, .078, 1.2), (r*.82, .062, .85)], T197_CRUST, .025)
    ring([(r*.82, .060, .75), (r*.55, .070, .85), (0, .074, .9)], '#B8621E')
    g = r*.84
    for o in ((-.62, -.21, .21, .62) if C.lod < 2 else (-.4, .4)):
        h = g*math.sqrt(1-o*o); o *= g
        for q in (0, 1):
            lo, hi = (-h, h)
            if cut and q == 1 and o > -r*.1: lo = max(lo, o*.55)                            # le strisce si fermano al taglio
            if cut and q == 0: lo = max(lo, abs(o)*1.2 if abs(o) < r*.4 else lo)
            if hi-lo < .03: continue
            zt = .083+.004*q
            with put(mb, x, y, z, 90*q+12): _t197_box(mb, o-r*.075, o+r*.075, lo, hi, zt-.014, zt, T197_CRUST, 1.08, .004)
    if not cut: return
    for a, flip in ((a0, False), (a1, True)):                                                  # le due facce del taglio
        c, s = math.cos(a), math.sin(a)
        for r0, r1_, z0, z1, col in ((0, r*.99, .012, .070, '#8A3A18'), (0, r*.99, .004, .018, T197_CRUST), (r*.82, r*1.0, .018, .075, T197_CRUST)):
            d = (0 if col == '#8A3A18' else .0015)*(-1 if flip else 1); pts = [(x+rr*c-d*s, y+rr*s+d*c, z+zz) for rr, zz in ((r0, z0), (r1_, z0), (r1_, z1), (r0, z1))]
            with tint(mb, col): quad(mb, pts[::-1] if flip else pts, PLASTER, 1.)
    if C.lod == 0:
        for _ in range(14):
            a = R.choice((a0, a1)); q = R.uniform(.15, .75)*r; s = R.uniform(.008, .015)
            _t197_turn(mb, x+q*math.cos(a), y+q*math.sin(a), z+R.uniform(.015, .045), [(s, 0, .8), (s*.8, s, 1.2), (0, s*1.4, 1)], '#C0601C', 5)

def _t197_mug(mb, R, x, y, z, s=1., rz=0):
    with put(mb, x, y, z, rz, s=s):
        _t197_turn(mb, 0, 0, 0, [(.072, 0, .8), (.076, .03, 1), (.066, .17, 1.05), (.066, .19, 1.1), (.055, .19, .5), (.055, .155, .45), (0, .155, .55)], '#8A5A34', r=WOODS[0])
        for zz, rr in ((.022, .080), (.140, .073)): _t197_turn(mb, 0, 0, zz, [(rr-.006, -.012, .7), (rr, 0, 1.2), (rr-.006, .012, .8)], KIRON)
        _t197_turn(mb, 0, 0, .172, [(.069, 0, .8), (.072, .012, 1.3), (.064, .022, .9)], KGOLD)
        _t197_tube(mb, [(.064, 0, .15), (.11, 0, .155), (.128, 0, .10), (.11, 0, .045), (.068, 0, .04)], .013, '#6E4428', L3(8, 5, 4))

def pie_table(R):
    """Tavolo delle torte: due torte a graticcio sul tagliere, una tagliata sul telo, tre boccali, brocca di rame, piattino, cucchiaio e coltello."""
    mb = MB(); H = .76; _t197_table(mb, R, 1.55, .80, H)
    _t197_box(mb, -.62, .06, -.31, -.01, H, H+.035, T197_CLAY, 1.1)
    _t197_box(mb, -.74, -.62, -.20, -.12, H, H+.030, T197_CLAY, 1.1)
    _t197_pie(mb, R, -.45, -.16, H+.035, .14); _t197_pie(mb, R, -.12, -.16, H+.035, .14)
    _t197_cloth(mb, .20, .72, [(.02, H+.008), (-.22, H+.010), (-.39, H+.008), (-.425, H-.06), (-.44, H-.20)])
    _t197_pie(mb, R, .42, -.08, H+.012, .19, True)
    for x, y, s, rz in ((-.58, .20, 1.12, 200), (-.34, .27, 1.18, 160), (-.11, .22, .98, 20)): _t197_mug(mb, R, x, y, H, s, rz)
    _t197_turn(mb, .24, .22, H, [(.065, 0, .7), (.070, .02, 1), (.105, .09, 1.15), (.095, .15, 1), (.055, .21, .8), (.052, .25, 1), (.072, .30, 1.2), (.062, .30, .6), (.045, .26, .45), (0, .26, .5)], T197_COPPER, L3(18, 12, 7))
    _t197_tube(mb, [(.30, .22, H+.27), (.37, .22, H+.265), (.39, .22, H+.18), (.34, .22, H+.10), (.31, .22, H+.09)], .016, T197_COPPER, L3(8, 5, 4))
    _t197_tube(mb, [(.18, .22, H+.278), (.135, .22, H+.305)], [.028, .008], T197_COPPER)
    _t197_turn(mb, .06, -.29, H, [(.06, 0, .7), (.092, .022, 1.15), (.082, .024, .9), (.055, .010, .7), (0, .010, .85)], '#C8B088', L3(18, 12, 7))
    _t197_tube(mb, [(-.20, -.35, H+.014), (-.09, -.355, H+.012)], [.010, .012], T197_CLAY)
    with put(mb, -.065, -.357, H): _t197_turn(mb, 0, 0, 0, [(.015, 0, .8), (.032, .016, 1.1), (.022, .017, .8), (0, .008, .7)], T197_CLAY)
    _t197_tube(mb, [(.66, -.30, H+.030), (.73, -.22, H+.024)], [.015, .017], '#4A3528')
    _t197_tube(mb, [(.66, -.30, H+.030), (.62, -.345, H+.022), (.57, -.37, H+.016)], [.012, .022, .003], '#A8ACB4', L3(6, 4, 3))
    return mb, [((-.775, -.40, 0), (.775, .40, H+.04))]

TRADES197 = {"hold_sausage_rack": sausage_rack, "hold_spice_counter": spice_counter, "hold_paper_press": paper_press, "hold_stitching_frame": stitching_frame, "hold_pie_table": pie_table}
