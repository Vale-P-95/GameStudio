# ---------- Cedar Deep, villaggio sulle funi: arredi delle passerelle ad anello (piano a 6 m) e del terreno sotto
# Montacarichi con cesto, provviste, filo dei panni e scacciaspiriti. Fronte verso -Y, metri, eroe di riferimento 1,70 m.
# Prefisso lf_ per non pestare gli altri moduli; primitive cp_ di cedar_camp.py.
LF_POST, LF_BEAM, LF_BONE, LF_BRASS = '#8A4A2A', '#9A5630', '#E6D8B4', '#B98A3A'
LF_WICK, LF_WICK2, LF_WICK_D = '#B8823E', '#96602E', '#6E4424'
LF_TERRA = ('#A2562F', '#8E4A2A', '#B26A3A')
def lf_wrap(mb, x, y, z, r, k=3, col=CP_ROPE):
    """Legatura sottile: giri fitti di spago attorno a un palo verticale."""
    if C.lod == 2: return
    m = L3(14, 7, 4); turns = k if not C.lod else 2
    cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+(a/6.2832-turns/2)*.028*k/turns)) for a in (6.2832*i/m for i in range(m*turns+1))], .0155, col)
def lf_weave(mb, R, x, y, z, r, h, col=LF_WICK, col2=LF_WICK2, belly=.06, handles=False):
    """Cesto intrecciato vero: stecche verticali e giri orizzontali che passano sopra e sotto, orlo ritorto. Aperto in alto."""
    n, m = L3(32, 16, 8), L3(9, 4, 2)
    def prof(v): return r*(.76+.24*v+belly*math.sin(math.pi*v))
    rows = [(prof(v), h*v) for v in (j/m for j in range(m+1))]
    for j in range(m):                                                                            # fuori intrecciato
        (r0, z0), (r1, z1) = rows[j], rows[j+1]
        for i in range(n):
            over = (i+j) % 2; bump = (1.035 if over else .975) if C.lod < 2 else 1.
            a0, a1 = 6.2832*i/n, 6.2832*(i+1)/n; am = (a0+a1)/2
            V = [Vector((x+math.cos(a)*rr*bk, y+math.sin(a)*rr*bk, z+zz)) for a, rr, zz, bk in
                 ((a0, r0, z0, .985), (am, r0, z0, bump), (a1, r0, z0, .985), (a0, r1, z1, .985), (am, r1, z1, bump), (a1, r1, z1, .985))]
            cp_flat(mb, V, [(0, 1, 4, 3), (1, 2, 5, 4)], col if over else col2, [.62, .95, .62, .80, 1.15, .80])
    V = [Vector((x+math.cos(6.2832*i/(n//2))*rr*.90, y+math.sin(6.2832*i/(n//2))*rr*.90, z+zz)) for rr, zz in (rows[0], rows[m//2], rows[-1]) for i in range(n//2)]
    w = n//2
    cp_flat(mb, V, [(j*w+i, (j+1)*w+i, (j+1)*w+(i+1) % w, j*w+(i+1) % w) for j in range(2) for i in range(w)], col2, [.35]*w+[.45]*w+[.6]*w, smooth=True)
    cp_turn(mb, LF_WICK_D, [(0, .012, .5), (rows[0][0]*.95, .012, .6), (rows[0][0], .0, .8)], (x, y, z), n=n)
    cp_turn(mb, LF_WICK_D, [(0, .03, .5), (rows[0][0]*.92, .03, .6)], (x, y, z), n=n)
    top = rows[-1][0]
    cp_loop(mb, (x, y, z+h), top*.97, top*.97, r*.085, '#8A5A2E', k=L3(28, 12, 8))
    if C.lod < 2: cp_loop(mb, (x, y, z+h*.07), rows[0][0]*1.03, rows[0][0]*1.03, r*.05, LF_WICK_D, k=L3(24, 10, 6))
    if handles:
        for sg in (-1, 1): cp_loop(mb, (x+sg*top*.99, y, z+h), r*.22, r*.22, .018, '#8A5A2E', k=L3(10, 6, 4), a0=0, a1=3.1416, plane='yz')
def lf_loaf(mb, R, p, s, col='#C88A42'):
    cp_puff(mb, R, p, (s*1.5, s*1.05, s*.72), col, p=2.3, n=L3(12, 8, 6), m=L3(7, 5, 3), rz=R.uniform(0, 180))
    if C.lod == 0:
        for k in (-.3, 0, .3): cord(mb, [Vector((p[0]+k*s, p[1]-s*.28, p[2]+s*.30)), Vector((p[0]+k*s+s*.08, p[1], p[2]+s*.375)), Vector((p[0]+k*s+s*.16, p[1]+s*.28, p[2]+s*.30))], .010, '#E8C07A')
def lf_fruit(mb, R, p, s, col):
    cp_puff(mb, R, p, (s*2, s*2, s*1.85), col, p=2.0, n=L3(8, 6, 5), m=L3(5, 4, 3), rz=R.uniform(0, 180))
    if C.lod == 0: cord(mb, [Vector((p[0], p[1], p[2]+s*.85)), Vector((p[0]+s*.15, p[1], p[2]+s*1.35))], .007, '#5A3A20')
def lf_jar(mb, R, x, y, z, r, h, col, lid='#8A5A34', band=True):
    """Orcio di coccio: pancia, spalla dipinta, due prese, tappo di legno o tela legata."""
    n = L3(18, 11, 7)
    cp_turn(mb, col, [(0, 0, .5), (r*.62, 0, .6), (r*.86, h*.16, .85), (r, h*.40, 1.02), (r*.98, h*.58, 1.14), (r*.80, h*.76, 1.05), (r*.50, h*.85, .80), (r*.46, h*.92, .9), (r*.62, h*.95, 1.15), (r*.60, h, 1.1), (r*.40, h, .6)], (x, y, z), n=n)
    if band and C.lod < 2:
        cp_turn(mb, '#E0BE80', [(r*1.012, h*.54, 1.), (r*1.005, h*.60, 1.), (r*.975, h*.63, 1.)], (x, y, z), n=n)
        cp_turn(mb, '#4A2416', [(r*.992, h*.505, 1.), (r*1.018, h*.535, 1.)], (x, y, z), n=n)
        k = L3(14, 8, 0)
        for i in range(k):
            a = 6.2832*i/k; d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0)); c = Vector((x, y, z+h*.66))+d*r*.945
            cp_flat(mb, [c-t*r*.09, c+t*r*.09, c-d*r*.09+Vector((0, 0, h*.07))], [(0, 1, 2)], '#4A2416', both=True)
    for sg in (-1, 1): cp_curve(mb, R, [(x+sg*r*.52, y, z+h*.91), (x+sg*r*.90, y, z+h*.88), (x+sg*r*.99, y, z+h*.76), (x+sg*r*.80, y, z+h*.70)], r*.085, col)
    if lid == 'tela':
        cp_turn(mb, '#D8C49A', [(r*.66, h*.93, .75), (r*.68, h*1.01, 1.05), (r*.45, h*1.07, 1.1), (0, h*1.09, 1.1)], (x, y, z), n=n)
        cp_loop(mb, (x, y, z+h*.975), r*.69, r*.69, .012, k=L3(12, 8, 5))
    else:
        cp_turn(mb, lid, [(r*.58, h*.99, .7), (r*.55, h*1.05, 1.05), (r*.14, h*1.07, 1), (r*.13, h*1.13, 1.15), (0, h*1.14, 1.1)], (x, y, z), n=n)
def lf_crate(mb, R, W, D, H):
    """Cassa di assi: quattro montanti, doghe con fessure, saetta sul davanti, chiodi, coperchio."""
    for sx in (-1, 1):
        for sy in (-1, 1): cp_box(mb, R, (sx*(W/2-.03), sy*(D/2-.03), H/2), (.065, .065, H), '#6E3A20')
    for i, z in enumerate((H*.18, H*.50, H*.82)):
        for sg in (-1, 1):
            cp_box(mb, R, (0, sg*(D/2-.012), z), (W-.04, .028, H*.29), R.choice((CP_WOOD, '#A8663A', '#8E4C2C')))
            cp_box(mb, R, (sg*(W/2-.012), 0, z), (.028, D-.06, H*.29), R.choice((CP_WOOD, '#A8663A', '#8E4C2C')), long=1)
    cp_box(mb, R, (0, -D/2-.012, H/2), (math.hypot(W-.12, H-.12), .022, .065), '#7A4024', long=0, rot=Matrix.Rotation(-math.atan2(H-.12, W-.12), 4, 'Y'))
    for i in range(3): cp_box(mb, R, (0, -D/2+D*(i+.5)/3, H+.018), (W+.03, D/3-.008, .034), R.choice((CP_WOOD, '#A8663A')), long=0)
    if C.lod == 0:
        for sx in (-1, 1):
            for z in (H*.07, H*.93): cp_bead(mb, (sx*(W/2-.035), -D/2-.028, z), .014, CP_IRON)
def lf_roll(mb, R, c, L, r, col, stripe):
    """Coperta arrotolata lungo X, legata con due corde; spirale in testa."""
    x, y, z = c
    with put(mb, x, y, z, 0, 0, 90):
        cp_turn(mb, col, [(r*.86, -L/2, .7), (r, -L*.40, 1.), (r*.97, 0, 1.08), (r, L*.40, 1.), (r*.86, L/2, .7)], n=L3(14, 9, 6))
        for s_ in (-1, 1): cp_turn(mb, stripe, [(r*1.012, s_*L*.30-.028, 1.), (r*1.012, s_*L*.30+.028, 1.)], n=L3(14, 9, 6))
    for s_ in (-1, 1):
        cp_turn_x = x+s_*L/2
        cp_flat(mb, [(cp_turn_x, y+math.cos(6.2832*i/10)*r*.86, z+math.sin(6.2832*i/10)*r*.86) for i in range(10)], [tuple(range(10))[::s_]], col, .65)
        if C.lod == 0: cord(mb, [Vector((cp_turn_x+s_*.004, y+math.cos(a)*r*.82*a/14, z+math.sin(a)*r*.82*a/14)) for a in (14*i/34 for i in range(35))], .008, stripe)
        if C.lod < 2: cp_loop(mb, (x+s_*L*.20, y, z), r*1.03, r*1.03, .014, k=L3(14, 9, 6), plane='yz')
def lf_coil(mb, R, x, y, z, r, turns=4, tail=True):
    """Rotolo di corda steso: spire concentriche e sovrapposte, capo libero."""
    k = L3(22, 12, 8)
    for j in range(L3(turns, 3, 2)):
        for q in L3((1., .73, .46), (1., .66), (.9,)):
            if q < .9 and j >= L3(turns, 3, 2)-(1 if q > .6 else 2): continue
            rr = r*q*(1-.04*(j % 2)); ox, oy = R.gauss(0, .006), R.gauss(0, .006)
            cord(mb, [Vector((x+ox+math.cos(a)*rr, y+oy+math.sin(a)*rr, z+.018+j*(.031 if C.lod == 0 else .045))) for a in (6.2832*i/k for i in range(k+1))], .0165 if C.lod < 2 else .03, ('#C29A5C', '#A8824A')[j % 2])
    if tail: cord(mb, [Vector((x+r, y, z+.02+.031*turns)), Vector((x+r*1.10, y-r*.5, z+.07)), Vector((x+r*.7, y-r*.95, z+.018)), Vector((x+r*.15, y-r*1.10, z+.018))], .0165, '#C29A5C')
# ====================================================================== il montacarichi delle provviste
def lf_hoist(R):
    """Braccio con carrucola sul bordo del piano (origine sul bordo): il cesto pende nel vuoto, 6 m di corda, circa 0,9 m dal suolo."""
    mb = MB(); PY = .34; top = 2.22; jz = 2.02; wy = -.74; wz = 1.80; wr = .15
    # piede: due travi a croce imbullonate sul tavolato, due puntoni
    cp_box(mb, R, (0, PY+.02, .055), (.86, .14, .11), '#6E3A20'); cp_box(mb, R, (0, PY+.02, .075), (.14, .70, .11), '#7A4226', long=1)
    cp_stick(mb, R, (0, PY, 0), (0, PY+.01, top), .11, .092, LF_POST, wob=.08, seg=L3(5, 2, 1))
    for sg in (-1, 1): cp_stick(mb, R, (sg*.37, PY+.02, .09), (sg*.07, PY, .66), .052, .045, LF_BEAM, seg=1)
    cp_stick(mb, R, (0, PY+.33, .10), (0, PY+.07, .66), .052, .045, LF_BEAM, seg=1)
    lf_wrap(mb, 0, PY, .68, .112, 4)
    # braccio, saetta e legature
    cp_stick(mb, R, (0, PY+.30, jz+.015), (0, wy-.16, jz), .085, .070, LF_BEAM, wob=.06, seg=L3(4, 2, 1))
    cp_stick(mb, R, (0, PY-.03, 1.34), (0, wy+.36, jz-.06), .058, .050, LF_POST, seg=L3(3, 1, 1))
    lf_wrap(mb, 0, PY, jz-.03, .108, 5); lf_wrap(mb, 0, PY, 1.36, .112, 3); cp_cross_lash(mb, (0, PY-.11, jz), .10); cp_lash(mb, (0, wy+.36, jz), .09, ax='y', k=3)
    if C.lod < 2:
        cord(mb, [Vector((0, PY, top-.02)), Vector((0, (PY+wy)/2, jz+.14)), Vector((0, wy+.02, jz+.07))], .022, CP_ROPE); cp_lash(mb, (0, wy+.02, jz), .082, ax='y', k=2)
    # carrucola: staffe di ferro, ruota di legno con la gola
    for sg in (-1, 1):
        cp_box(mb, R, (sg*.058, wy, (wz+jz)/2), (.018, .075, jz-wz+.07), CP_IRON, long=2, bev=.006)
        if C.lod == 0: cp_bead(mb, (sg*.072, wy, wz), .022, CP_STEEL); cp_bead(mb, (sg*.072, wy, jz-.02), .016, CP_STEEL)
    with put(mb, 0, wy, wz, 0, 0, 90):
        cp_turn(mb, '#8E5630', [(0, -.046, .7), (wr*.7, -.046, .85), (wr, -.042, 1.15), (wr, -.026, 1.05), (wr*.74, -.008, .6), (wr*.74, .008, .6), (wr, .026, 1.05), (wr, .042, 1.15), (wr*.7, .046, .85), (0, .046, .7)], n=L3(18, 11, 7))
    cp_turn(mb, CP_IRON, [(0, -.02, .8), (.022, -.02, 1), (.022, .02, 1), (0, .02, .8)], (0, wy, wz))
    # argano sul palo: tamburo, fiancate, manovella
    dz = .98; dy = PY-.19
    for sg in (-1, 1): cp_box(mb, R, (sg*.19, PY-.12, dz), (.045, .22, .15), '#6E3A20', long=1)
    with put(mb, 0, dy, dz, 0, 0, 90):
        cp_turn(mb, LF_BEAM, [(0, -.23, .7), (.085, -.22, .9), (.085, -.16, 1), (.062, -.15, .8), (.062, .15, .8), (.085, .16, 1), (.085, .22, .9), (0, .23, .7)], n=L3(12, 8, 6))
    if C.lod < 2:
        k = L3(7, 4, 0)
        for i in range(k): cp_loop(mb, (-.12+.24*i/max(1, k-1), dy, dz), .082, .082, .021, k=L3(9, 7, 5), plane='yz')
    else: cp_turn(mb, CP_ROPE, [(.09, dz-.02, 1), (.09, dz+.02, 1)], (0, dy, 0))
    cord(mb, [Vector((.23, dy, dz)), Vector((.29, dy, dz))], .022, CP_IRON); cord(mb, [Vector((.29, dy, dz)), Vector((.29, dy-.04, dz-.19))], .022, CP_IRON)
    cp_stick(mb, R, (.27, dy-.04, dz-.19), (.42, dy-.04, dz-.19), .030, .028, CP_PALE, seg=1)
    # corda: dal tamburo sopra la carrucola, poi giu' 6 m fino al nodo delle brache
    cord(mb, [Vector((0, dy+.02, dz+.085)), Vector((0, wy+wr*.9, wz+.075))], .024, CP_ROPE)
    cord(mb, [Vector((0, wy+math.cos(a)*(wr*.82), wz+math.sin(a)*(wr*.82))) for a in (math.radians(30+150*i/6) for i in range(7))], .024, CP_ROPE)
    hy = wy-wr*.82; knot = wz-6.0
    cord(mb, [Vector((0, hy+.012*math.sin(i*1.3), lerp(wz, knot, i/8))) for i in range(9)], .026, CP_ROPE)
    lf_wrap(mb, 0, hy, knot+.02, .034, 4)
    cp_loop(mb, (0, hy, knot-.07), .045, .065, .017, CP_IRON, k=L3(10, 7, 5), plane='xz')
    # il cesto con le provviste
    bz = knot-.95; br = .36; bh = .42; hk = Vector((0, hy, knot-.13))
    for i in range(4):
        a = math.radians(45+90*i); rim = Vector((math.cos(a)*br*1.0, hy+math.sin(a)*br*1.0, bz+bh))
        cord(mb, [hk, hk.lerp(rim, .5), rim], .019, CP_ROPE)
        if C.lod < 2:
            low = Vector((math.cos(a)*br*.83, hy+math.sin(a)*br*.83, bz+.02)); mid = Vector((math.cos(a)*br*1.08, hy+math.sin(a)*br*1.08, bz+bh*.5)); cord(mb, [rim, mid, low], .017, CP_ROPE); cp_lash(mb, rim, .034, k=2)
    lf_weave(mb, R, 0, hy, bz, br, bh, belly=.10)
    cp_turn(mb, '#3A2416', [(br*.90, bh*.70, .8), (0, bh*.70, .6)], (0, hy, bz))
    lf_loaf(mb, R, (-.12, hy-.10, bz+bh+.01), .14); lf_loaf(mb, R, (-.16, hy+.12, bz+bh-.02), .12, '#B5742F'); lf_loaf(mb, R, (-.05, hy+.02, bz+bh+.075), .11)
    for p, c in (((.14, -.15, .00), '#B0322A'), ((.23, -.04, -.01), '#C4502A'), ((.11, -.03, .045), '#D08A2C'), ((.19, -.14, .065), '#A52C2A')):
        lf_fruit(mb, R, (p[0], hy+p[1], bz+bh+p[2]), .060, c)
    lf_jar(mb, R, .10, hy+.15, bz+bh-.16, .11, .30, LF_TERRA[0], lid='tela', band=False)
    if C.lod < 2:
        def drape(u, v):                                                                          # telo che esce dall'orlo e ricade davanti
            a = math.radians(-128+62*u); k = 1-v; q = br*(.62+.46*min(1, k*2.2)+.05*math.sin(u*11)*max(0, k-.45))
            z_ = bz+bh+.075*math.sin(math.pi*min(1, k*2.2))*(1 if k < .5 else 0)-max(0, k-.42)*.50*(1+.18*math.sin(u*7))+.02
            return Vector((math.cos(a)*q, hy+math.sin(a)*q, z_))
        out = 1 if cp_surface_n(drape, .5, .2).y < 0 else -1
        cp_cloth(mb, drape, L3(9, 5, 3), L3(9, 5, 3), '#9A3A22', out=out, under=.65, thick_=.012)
        cp_band(mb, drape, .08, .22, k=4, out=out, base='#E4C88A', a='#23422F', b='#6E2416', edge=False)
    for i in range(L3(5, 3, 0)):
        a = R.uniform(.5, 2.6); cp_sprig(mb, R, (.02, hy+.08, bz+bh), (.02+math.cos(a)*.26, hy+.08+math.sin(a)*.24, bz+bh+R.uniform(.12, .26)), .06, R.choice(('#5A6A30', '#46552A')), L3(6, 4, 2))
    # sul piano: un rotolo di corda e un sacco in attesa di scendere
    lf_coil(mb, R, -.36, PY+.20, 0, .16, 3, tail=False)
    return mb, [((-.14, PY-.14, 0), (.14, PY+.16, top)), ((-.43, PY-.05, 0), (.43, PY+.37, .14))]
# ====================================================================== provviste vicino al tronco
def lf_stores(R):
    """Gruppo compatto (1,4 x 0,8): cassa con coperta, orci, ceste, corda arrotolata."""
    mb = MB()
    with put(mb, -.42, .09, 0, 4): lf_crate(mb, R, .52, .44, .42)
    lf_roll(mb, R, (-.43, .11, .555), .50, .115, '#2F5240', '#C68A2C')
    lf_jar(mb, R, .04, .13, 0, .21, .66, LF_TERRA[1])
    lf_jar(mb, R, .02, -.23, 0, .135, .36, LF_TERRA[2], lid='tela')
    # cesta alta con coperchio conico
    lf_weave(mb, R, .46, .17, 0, .19, .50, LF_WICK2, '#7A4C26', belly=.14, handles=True)
    cp_turn(mb, LF_WICK, [(.205, .49, .7), (.21, .52, 1.05), (.14, .575, .9), (.145, .59, 1.1), (.05, .635, 1), (.035, .67, 1.15), (0, .68, 1.1)], (.46, .17, 0), n=L3(18, 11, 7))
    if C.lod < 2:
        for rr, z in ((.175, .555), (.095, .612)): cp_loop(mb, (.46, .17, z), rr, rr, .010, LF_WICK_D, k=L3(16, 9, 6))
    # cesta bassa di frutta e radici
    lf_weave(mb, R, .46, -.17, 0, .20, .24, belly=.12, handles=True)
    cp_turn(mb, '#4A2E18', [(.19, .17, .9), (0, .18, .7)], (.46, -.17, 0))
    for i in range(L3(13, 8, 4)):
        a = i*2.4; d = .15*math.sqrt((i+.5)/L3(13, 8, 4)); lf_fruit(mb, R, (.46+math.cos(a)*d, -.17+math.sin(a)*d, .245+.06*(1-d/.15)), .050, R.choice(('#B0322A', '#C4502A', '#D08A2C', '#8E2A34')))
    lf_coil(mb, R, -.40, -.245, 0, .125, 4)
    # tazza di legno sulla cassa e mazzetto appoggiato all'orcio
    cp_turn(mb, CP_PALE, [(0, 0, .6), (.045, 0, .8), (.055, .09, 1.1), (.044, .09, .7), (0, .07, .4)], (-.21, -.04, .455), n=L3(10, 7, 5))
    if C.lod < 2:
        for i in range(L3(6, 4, 0)):
            cp_sprig(mb, R, (-.16, -.14, .03), (-.19+R.uniform(-.07, .09), -.06+R.uniform(-.05, .03), R.uniform(.30, .42)), .055, R.choice(('#5A6A30', '#6E6430')), L3(6, 4, 2))
        cp_loop(mb, (-.165, -.125, .10), .022, .022, .012, k=6)
    return mb, [((-.69, -.14, 0), (-.16, .32, .68)), ((-.17, -.36, 0), (.25, .35, .75)), ((.25, -.38, 0), (.68, .37, .66))]
# ====================================================================== filo dei panni e delle erbe
def lf_washline(R):
    """Due paletti a 2,4 m, corda con pancia, panni (superficie 3: si muovono al vento) e mazzi di erbe."""
    mb = MB(); X = 1.17; H = 1.62; s_ = .09
    for sg in (-1, 1):
        x = sg*X
        cp_box(mb, R, (x, 0, .045), (.13, .54, .09), '#6E3A20', long=1); cp_box(mb, R, (x, 0, .06), (.22, .12, .09), '#7A4226')
        cp_stick(mb, R, (x, 0, 0), (x+sg*.015, 0, H+.14), .062, .052, LF_POST, wob=.10, seg=L3(4, 2, 1))
        for sy in (-1, 1): cp_stick(mb, R, (x, sy*.23, .07), (x, sy*.035, .48), .032, .028, LF_BEAM, seg=1)
        cp_stick(mb, R, (x-.09, 0, H+.045), (x+.09, 0, H+.05), .026, .024, CP_PALE, seg=1)
        lf_wrap(mb, x, 0, H, .063, 4); lf_wrap(mb, x, 0, .50, .064, 2)
    a, b = Vector((-X, -.03, H)), Vector((X, -.03, H))
    def line(x): t = (x+X)/(2*X); return H-s_*4*t*(1-t)
    cord(mb, [Vector((x, -.03, line(x))) for x in (lerp(-X, X, i/L3(20, 10, 5)) for i in range(L3(20, 10, 5)+1))], .019, CP_ROPE)
    def cloth_(x0, x1, L, col, sd, bands=(), fr=None):
        top = max(line(x0), line(x1), line((x0+x1)/2))
        def f(u, v):
            x = lerp(x0, x1, u); k = 1-v; wid = 1-.07*math.sin(math.pi*min(1, k*1.3))
            x = (x0+x1)/2+(x-(x0+x1)/2)*wid
            return Vector((x, -.03+k*(.075*math.sin(u*9.4+sd)+.030*math.sin(u*17+sd*2))-.016*(1-k), line(x)+.014-k*L*(1+.045*math.sin(u*6+sd))))
        out = 1 if cp_surface_n(f, .5, .5).y < 0 else -1
        cp_cloth(mb, f, L3(14, 7, 4), L3(9, 5, 2), col, hang=top, out=out, q=lambda u, v: .90+.16*math.sin(u*9.4+sd+1.1)*(1-v)-.06*(v > .96))
        if C.lod < 2:                                                                             # motivi sulle due facce
            for v0, v1, base, c1, c2 in bands: cp_band(mb, f, v0, v1, k=4, out=out, hang=top, both=True, base=base, a=c1, b=c2)
        if fr and C.lod < 2: cp_fringe(mb, R, f, 0., 18, .065, fr, hang=top)
        for u in (.07, .93):                                                                      # mollette di legno a cavallo della corda
            x = lerp(x0, x1, u)
            if C.lod < 2: cp_box(mb, R, (x, -.052, line(x)-.005), (.030, .022, .10), CP_PALE, long=2, bev=.005); cp_box(mb, R, (x, -.008, line(x)-.005), (.030, .022, .10), CP_PALE, long=2, bev=.005)
    cloth_(-1.05, -.50, .78, '#2F5846', 1.3, bands=((.10, .28, '#23422F', CP_OCHRE, CP_RUST),), fr=CP_OCHRE)
    cloth_(-.42, -.10, .50, '#DCCBA2', 4.0, bands=((.08, .20, '#A0401F', CP_CREAM, '#6E2416'),))
    cloth_(.36, .78, .92, '#9A3A22', 2.2, bands=((.10, .25, '#E4C88A', '#23422F', '#6E2416'), (.74, .84, '#E4C88A', '#23422F', '#6E2416')), fr=CP_CREAM)
    for x, kind, L in ((.02, 'erbe', .40), (.22, 'erbe', .34), (.89, 'erbe', .44), (1.04, 'funghi', .34)):
        zt = line(x)-.015; cp_hang_bunch(mb, R, x, -.03, zt, kind, L)
        if kind == 'erbe' and C.lod < 2:
            for i in range(L3(4, 2, 0)):
                p = (x+R.uniform(-.06, .06), -.03+R.uniform(-.05, .02), zt-L-R.uniform(.0, .08)); cp_sprig(mb, R, (x, -.03, zt-L*.4), p, .05, R.choice(('#55702E', '#7A6A34', '#6A4E6A')), L3(6, 4, 2))
    # catino di legno con un panno ripiegato ai piedi del paletto
    cp_turn(mb, '#8E5630', [(0, 0, .5), (.17, 0, .7), (.21, .17, 1.05), (.185, .17, .7), (.155, .06, .45), (0, .05, .4)], (-.82, .04, 0), n=L3(14, 9, 6))
    for z in (.04, .13): cp_loop(mb, (-.82, .04, z), .172+z*.24, .172+z*.24, .011, CP_IRON, k=L3(16, 9, 6))
    cp_puff(mb, R, (-.83, .05, .15), (.27, .24, .12), '#D8C49A', p=2.6, n=L3(14, 9, 6), rough=.16)
    cp_puff(mb, R, (-.78, -.01, .19), (.18, .16, .07), '#2F5846', p=2.6, n=L3(10, 7, 5), rough=.14)
    return mb, [((sg*X-.09, -.09, 0), (sg*X+.09, .09, H+.14)) for sg in (-1, 1)]
# ====================================================================== scacciaspiriti
def lf_feather(mb, R, p, L, col, az=0.):
    p = Vector(p); t = Vector((math.cos(az), math.sin(az), 0)); d = Vector((0, 0, -1))
    V = [p, p+d*L*.25+t*L*.15, p+d*L*.68+t*L*.13, p+d*L+t*L*.02, p+d*L*.68-t*L*.09, p+d*L*.25-t*L*.12, p+d*L*.45]
    cp_flat(mb, V, [(0, 1, 6), (1, 2, 6), (6, 4, 5), (0, 6, 5)], col, [1., 1.1, 1.05, .85, .85, .9, .95], both=True)
    cp_flat(mb, V, [(6, 2, 3), (6, 3, 4)], col, .72, both=True)
    if C.lod == 0: cord(mb, [p+Vector((0, 0, .02)), p+d*L*.5, p+d*L*.9], .0045, '#E8DCC0')
def lf_bone(mb, R, c, L, r, horiz=False, az=0.):
    with put(mb, *c, az, 0, 90 if horiz else 0):
        cp_turn(mb, LF_BONE, [(0, -L/2, .7), (r*1.5, -L/2+r*.7, .9), (r*1.25, -L/2+r*1.9, 1), (r*.72, -L*.22, .85), (r*.66, L*.1, 1), (r*.8, L/2-r*2, 1), (r*1.55, L/2-r*.8, 1.1), (0, L/2, .9)], n=L3(8, 5, 4))
def lf_ribbon(mb, R, x, y, z, L, w, col, sd, az):
    def f(u, v):
        k = 1-v; t = Vector((math.cos(az), math.sin(az), 0)); q = Vector((-t.y, t.x, 0)); tw = 1.1*math.sin(k*3+sd)*k
        side = (t*math.cos(tw)+q*math.sin(tw))*(u-.5)*w*(1-.25*k)
        return Vector((x, y, z-k*L))+side+t*(.07*k*math.sin(k*5+sd))+q*(.05*k*k)
    cp_cloth(mb, f, L3(3, 2, 1), L3(10, 6, 3), col, hang=z, q=lambda u, v: .9+.18*math.sin(v*9+sd))
    cp_fringe(mb, R, f, 0., 4, .05, col, hang=z)
def lf_charms(R):
    """Grappolo appeso (origine in alto, scende di circa 1,1 m): cerchio di tralcio, canne di legno, ossi, dischi intagliati, piume e nastri."""
    mb = MB(); hz = -.26; hr = .20
    cp_loop(mb, (0, 0, -.028), .028, .032, .012, k=L3(10, 7, 5), plane='xz')
    cord(mb, [Vector((0, 0, -.05)), Vector((0, 0, -.13))], .016, CP_ROPE)
    lf_wrap(mb, 0, 0, -.13, .02, 3)
    hoop = lambda a, rr=hr: Vector((math.cos(a)*rr, math.sin(a)*rr, hz))
    for i in range(3):
        a = 6.2832*i/3+.5; cord(mb, [Vector((0, 0, -.13)), Vector((0, 0, -.13)).lerp(hoop(a), .5), hoop(a)], .009, CP_ROPE)
    for j, c in enumerate(('#8A5430', '#6E3E22')):                                                # due tralci intrecciati
        m = L3(40, 18, 8); cord(mb, [hoop(6.2832*i/m, hr+.011*math.sin(i*6.2832*5/m+j*3.14))+Vector((0, 0, .013*math.cos(i*6.2832*5/m+j*3.14))) for i in range(m+1)], .0162, c)
    for az in (.25, 1.82):
        d = Vector((math.cos(az), math.sin(az), 0))*(hr+.06); cp_stick(mb, R, -d+Vector((0, 0, hz)), d+Vector((0, 0, hz+.008)), .017, .015, CP_PALE, seg=1)
    cp_lash(mb, (0, 0, hz), .032, ax='z', k=2)
    def strand(p, z1):
        cord(mb, [Vector((p.x, p.y, p.z)), Vector((p.x, p.y, z1))], .0075, CP_ROPE)
    def bead(p, z, col, r=.022):
        cp_bead(mb, (p.x, p.y, z), r, col, r*1.2)
    def disc(p, z, r, az, mark):
        with put(mb, p.x, p.y, z, az):
            cp_turn_disc = [(r*math.cos(6.2832*i/L3(14, 9, 6)), r*math.sin(6.2832*i/L3(14, 9, 6))) for i in range(L3(14, 9, 6))]
            cp_prism(mb, R, cp_turn_disc, .026, '#B8763E')
            if C.lod < 2:
                for sy in (-1, 1):
                    cp_loop(mb, (0, sy*.015, 0), r*.74, r*.74, .0065, '#5E3222', k=L3(14, 9, 0), plane='xz')
                    y = sy*.0165; cp_flat(mb, [(0, y, r*.5), (r*.3, y, -r*.05), (0, y, -r*.5), (-r*.3, y, -r*.05)], [(0, 1, 2, 3)], mark, both=True)
    kinds = ('canna', 'osso', 'disco', 'canna', 'osso', 'disco', 'piuma', 'canna')
    for i, kind in enumerate(kinds):
        a = 6.2832*i/len(kinds)+.2; p = hoop(a); z = hz-R.uniform(.07, .17)
        lf_wrap(mb, p.x, p.y, hz, .024, 2)
        if kind == 'canna':
            L = R.uniform(.20, .30); strand(p, z); r = .024
            cp_turn(mb, R.choice(('#A8643A', '#C08850', '#8E5630')), [(r*.5, -L, .4), (r, -L+.035, .8), (r*.98, -L*.5, 1.1), (r, -.008, 1), (r*.4, 0, .9), (0, .004, .9)], (p.x, p.y, z), n=L3(9, 6, 4))
            for q in (.14, .24): cp_turn(mb, '#4A2816', [(r*1.07, -L*q-.006, 1), (r*1.07, -L*q+.006, 1)], (p.x, p.y, z), n=L3(9, 6, 4))
        elif kind == 'osso':
            L = R.uniform(.15, .20); strand(p, z-L); bead(p, z+.03, '#4E8F86'); lf_bone(mb, R, (p.x, p.y, z-L/2), L, .017)
            strand(Vector((p.x, p.y, z-L)), z-L-.08); lf_bone(mb, R, (p.x, p.y, z-L-.10), .11, .012, horiz=False)
        elif kind == 'disco':
            strand(p, z-.05); bead(p, hz-.05, '#A0401F'); disc(p, z-.11, .065, math.degrees(a)+90, R.choice(('#A0401F', '#2F5846')))
            strand(Vector((p.x, p.y, z-.175)), z-.23); lf_feather(mb, R, (p.x, p.y, z-.23), .17, '#D9C9A0', az=a+1.57)
        else:
            strand(p, z-.20); bead(p, z, '#C68A2C'); cp_acorn(mb, R, (p.x, p.y, z-.16), .034); bead(p, z-.19, '#4E8F86', .018)
            lf_feather(mb, R, (p.x, p.y, z-.20), .20, '#C8854A', az=a+1.57)
    # corda centrale: campanella di bronzo, battaglio intagliato e coda di piume
    c = Vector((0, 0, hz)); strand(c, -.78)
    cp_turn(mb, LF_BRASS, [(.062, -.50, .8), (.066, -.485, 1.3), (.05, -.46, 1.), (.038, -.41, 1.15), (.026, -.385, 1.), (0, -.375, 1.2)], n=L3(12, 8, 5))
    cp_turn(mb, '#4A2E16', [(.05, -.497, .6), (0, -.47, .4)], n=L3(12, 8, 5))
    bead(c, -.36, '#A0401F', .024); bead(c, -.56, '#4E8F86', .020)
    disc(c, -.70, .085, 0, '#A0401F')
    for dx, L, col in ((-.035, .24, '#8A4A22'), (.035, .21, '#E0D0A8'), (0, .29, '#2F5846')):
        cord(mb, [Vector((0, 0, -.78)), Vector((dx, 0, -.83))], .006, CP_ROPE); lf_feather(mb, R, (dx, 0, -.83), L*.85, col, az=dx*9)
    for i, (col, L, a) in enumerate((('#A0401F', .72, 1.0), ('#2F6A62', .60, 3.0), (CP_OCHRE, .52, 4.6), ('#8E2A34', .42, 5.7))):
        p = hoop(a, hr*1.03); lf_ribbon(mb, R, p.x, p.y, hz-.01, L, .065, col, i*1.9, a+1.57)
    return mb, []
LOFT = {"forest_rope_hoist": cp_free(lf_hoist), "forest_loft_stores": cp_free(lf_stores), "forest_loft_washline": cp_free(lf_washline), "forest_loft_charms": cp_free(lf_charms)}
