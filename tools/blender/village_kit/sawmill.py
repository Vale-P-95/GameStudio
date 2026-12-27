# ---------- Cedar Deep: segheria ad acqua (concept cedar-deep-case-segheria-sheet, pannello in alto)
# Cinque pezzi che si montano sull'origine della segheria (pavimento a z = 0, fronte verso -Y): vedi SAWMILL_PLACE.
# La ruota ha l'origine sul mozzo e l'asse lungo Y di Blender (Z di Godot). Il terreno sotto puo' scendere di 3,5 m.
MILL_WOOD, MILL_DARK, MILL_RED, MILL_PALE = '#8A5A3A', '#6A4430', '#B8442A', '#E2AE6A'
MILL_STONE = ('#6A6E80', '#7C808E', '#5C6072', '#73707E', '#848A94')
MILL_SHINGLE = ('#B8713C', '#A5622F', '#C98544', '#8E5A34', '#B46A38', '#9C6A40', '#D09050')
MILL_MOSS = ('#5F7A34', '#6E8A3C', '#4F6A2E', '#8A9A48')
WHEEL_AT = (10.0, -2.0, 1.6)
MILL_DOOR = 2.05                                      # x della porta sul fondo, dentro il capannone
# nome: (spostamento in metri sugli assi di Blender dall'origine della segheria, rotazione in gradi attorno a Z)
SAWMILL_PLACE = {"forest_sawmill": [((0, 0, 0), 0)], "forest_waterwheel": [(WHEEL_AT, 0)], "forest_log_flume": [((12.45, -2.0, 0), 0)],
                 "forest_log_chute": [((-5.0, 6.3, 0), -20)], "forest_mill_walkway": [((-10.25, -4.45, -.35), 0), ((-16.25, -4.45, -.35), 0)]}
def V3(x, y, z): return Vector((x, y, z))
def timber(mb, R, a, b, w=.24, t=None, col=MILL_WOOD, side=None, bev=.028):
    """Trave squadrata a spigoli consumati da a a b."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); side = Vector(side) if side else (V3(1, 0, 0) if abs(d.x) < .9 else V3(0, 0, 1))
    t = t or w
    with tint(mb, col):
        if min(w, t) >= .105: lay(mb, R, a, b, w, t, side, bev=bev); return
        s_ = (side-d*side.dot(d)).normalized()*w/2; n = s_.cross(d).normalized()*t/2; rs = R.choice(WOODS); u0 = R.uniform(0, .4); q = R.uniform(.8, 1.); u1 = min(1, u0+(b-a).length/2.1)   # listelli sottili: senza smusso
        P_ = [p+x*s_+y*n for p in (a, b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)]
        mb.add(P_, F, [uv(rs, u0 if i < 4 else u1, .25+.5*(i % 4 in (1, 2))) for i in range(8)], [q]*8, smooth=False)
def peg(mb, R, p, d=(0, -1, 0), r=.035):
    """Cavicchio di legno che sporge dalla trave."""
    if C.lod: return
    p, d = Vector(p), Vector(d)
    with tint(mb, '#C89A66'): log(mb, R, p-d*.03, p+d*.06, r, r*.85, wob=.1, seg=1, ends=(0, 1))
def shingles(mb, R, f, su=.30, sv=.34, moss=0.):
    """Scandole di cedro a corsi sfalsati sulla falda f(u, v), v = 0 in gronda: ognuna con tono, lunghezza e piega proprie."""
    k = (1, 1.6, 2.8)[C.lod]; su, sv = su*k, sv*k; W = (f(1, 0)-f(0, 0)).length; L = sum((f(.5, (i+1)/6)-f(.5, i/6)).length for i in range(6)); rows, cols = max(2, round(L/sv)), max(2, round(W/su))
    for r_ in range(rows):
        off = .5*(r_ % 2)
        for i in range(-1 if off else 0, cols):
            u0, u1 = max(0, (i+off+.02)/cols), min(1, (i+off+.97)/cols)
            if u1-u0 < .2/cols: continue
            v0 = r_/rows+R.uniform(-.22, .12)/rows; v1 = min(1, (r_+1.35)/rows)
            a, b, c, d = f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1); n = (b-a).cross(d-a).normalized(); fl = n.z < 0; n = -n if fl else n
            th = R.uniform(.045, .085); tw = R.uniform(-.012, .012); P_ = [a+n*(th+tw), b+n*(th-tw), c+n*.016, d+n*.016, a+n*.008, b+n*.008, d+n*.008, c+n*.008]
            F = [(0, 1, 2, 3), (4, 5, 1, 0), (6, 4, 0, 3) if i % 2 else (5, 7, 2, 1)]; F = [q[::-1] for q in F] if fl else F
            if C.lod == 2: F = F[:1]
            q = R.uniform(.78, 1.10); col = R.choice(MILL_SHINGLE)
            with tint(mb, col):
                rs = R.choice(WOODS); uo, vo = R.uniform(0, .75), R.uniform(0, .2)
                mb.add(P_, F, [uv(rs, uo+x*.2, vo+y*.7) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1), (0, .05), (1, .05), (0, .9), (1, .9))], [q*1.08, q*1.08, q*.80, q*.80, q*.45, q*.45, q*.4, q*.4], smooth=False)
    if moss:
        for _ in range(L3(int(W*moss), int(W*moss*.4), 0)):
            u, v = R.random(), R.random()**2.4; p = f(u, v)
            for i in range(L3(3, 1, 1)): q = p+V3(R.gauss(0, .14), R.gauss(0, .08), 0); cushion(mb, R, q+V3(0, 0, .03), R.uniform(.06, .15), R.choice(MILL_MOSS))
def under_roof(mb, R, f, W, step=1.3):
    """Assito e puntoni visti da sotto."""
    fl = (f(.6, .4)-f(.4, .4)).cross(f(.5, .5)-f(.5, .3)).z < 0
    with tint(mb, '#7A5438'): sheet(mb, lambda u, v: f(u, v)-V3(0, 0, .05), L3(12, 6, 3), L3(8, 4, 2), W_PAINT[1], .75, lambda u, v: (tri_wave(u*6), tri_wave(v*3)), flip=not fl)
    n = max(2, round(W/step))
    for i in range(n+1):
        u = i/n*.97+.015; timber(mb, R, f(u, -.015)-V3(0, 0, .14), f(u, 1.)-V3(0, 0, .14), .13, .15, MILL_DARK, (1, 0, 0), .02)
def mill_dry_wall(mb, R, x0, x1, z0, z1, d=.5, moss=1.):
    """Muro a secco muschiato lungo X: conci spaccati con la faccia verso -Y in y = 0 e fondo scuro dietro."""
    quad(mb, [(x0+.1, .34, z0), (x1-.1, .34, z0), (x1-.1, .34, z1-.1), (x0+.1, .34, z1-.1)], PLASTER, (.14, .13, .14))
    z = z1-.02; row = 0
    while z > z0+.05:
        h = min(R.uniform(.42, .66)*L3(1, 1.4, 2.2), z-z0); h = z-z0 if z-z0-h < .24 else h; x = x0-R.uniform(0, .3)
        while x < x1-.1:
            w = R.uniform(.68, 1.45)*(1 if row else 1.25)*L3(1, 1.3, 2.); w = min(w, x1-x+.15); w = x1-x+.1 if x1-x-w < .3 else w
            with tint(mb, R.choice(MILL_STONE)), put(mb, x+w/2, .16+R.uniform(-.09, .06)-(0 if row else .06), z-h/2, R.uniform(-7, 7), R.uniform(-4, 4), R.uniform(-4, 4)):
                chunk(mb, R, (0, 0, 0), (w*1.05, d, h*1.08), rot=False, fine=C.lod == 0 and row == 0)
            if moss and C.lod < 2 and R.random() < (.45 if row < 2 else .14)*moss:
                for i in range(L3(2, 1, 0)): cushion(mb, R, V3(x+w/2+R.uniform(-w, w)*.35, -.04+R.uniform(-.05, .08), z-.06-R.uniform(0, .05)), R.uniform(.09, .20), R.choice(MILL_MOSS))
            x += w
        z -= h; row += 1
def pier(mb, R, x, y, w, d, z0, z1):
    """Pilastro di conci a secco."""
    z = z0
    while z < z1-.05:
        h = min(R.uniform(.38, .52), z1-z); h = z1-z if z1-z-h < .25 else h
        with tint(mb, R.choice(MILL_STONE)), put(mb, x+R.uniform(-.03, .03), y, z+h/2, R.uniform(-5, 5)): chunk(mb, R, (0, 0, 0), (w*R.uniform(.94, 1.08), d*R.uniform(.94, 1.06), h*1.1), rot=False, fine=False)
        z += h
def lash(mb, x, y, z, r, k=3):
    """Giri di corda attorno a un palo, piu' leggeri di wrap (corda liscia)."""
    if C.lod == 2: return
    for i in range(min(k, 2) if not C.lod else 1): cord(mb, [V3(x+math.cos(a)*r, y+math.sin(a)*r, z+(i-(k-1)/2)*.05+.03*a/6.28) for a in (2*math.pi*j/L3(9, 6, 4) for j in range(L3(10, 7, 5)))], .016+.004*(i % 2))
def pulley(mb, R, x, y, z, r=.2, drop=.0, hook=True):
    """Carrucola di legno con staffa di ferro; z e' il gancio in alto."""
    log_iron(mb, R, (x, y, z), (x, y, z-drop-.08)); c = V3(x, y, z-drop-.12-r)
    with put(mb, c.x, c.y, c.z, 0, 90):
        for s_ in (-.05, .05):
            with tint(mb, '#B07A4A'): lathe(mb, [(0, s_-.022, .8), (r, s_-.022, 1), (r, s_+.022, 1), (0, s_+.022, .8)], W_PAINT[0], n=L3(14, 9, 6))
        lathe(mb, [(0, -.1, .7), (.045, -.1, .9), (.045, .1, .9), (0, .1, .7)], IRON, n=L3(8, 6, 4))
    for s_ in (-.095, .095): timber(mb, R, c+V3(0, s_, -.04), c+V3(0, s_, r+.08), .06, .02, '#6A625E', (1, 0, 0), .004)
    cord(mb, [c+V3(-r, 0, 0), c+V3(-r, 0, -.55), c+V3(-r*.9, 0, -1.05)], .022); cord(mb, [c+V3(r, 0, 0), c+V3(r*1.05, 0, -.5)], .022)
    if hook: log_iron(mb, R, c+V3(-r*.9, 0, -1.05), c+V3(-r*.9, 0, -1.25)); log_iron(mb, R, c+V3(-r*.9, 0, -1.25), c+V3(-r*.9+.1, 0, -1.2))
def hank(mb, R, x, y, z, r=.2, k=4):
    """Matassa di corda appesa a un cavicchio, piana XZ."""
    m = L3(11, 8, 6)
    for i in range(L3(min(k, 3), 2, 1)):
        rr = r*R.uniform(.82, 1.02); ox = R.uniform(-.03, .03)
        cord(mb, [V3(x+ox+math.sin(a)*rr*.62, y-.012*i, z-rr*1.15+math.cos(a)*rr*1.15) for a in (2*math.pi*j/m for j in range(m+1))], .016)
    lash(mb, x, y, z-.12, .05, 3)
def board_stack(mb, R, x, y, z, L, rows, cols, w=.30, col=MILL_PALE):
    """Catasta di assi segate con i listelli in mezzo."""
    zz = z
    for r_ in range(rows):
        for sx in (-L*.32, L*.32): timber(mb, R, (x+sx, y-cols*w/2-.05, zz+.035), (x+sx, y+cols*w/2+.05, zz+.035), .09, .06, MILL_DARK, (1, 0, 0), .008)
        zz += .065; n = cols-(r_ == rows-1)
        for i in range(n):
            yy = y+(i-(n-1)/2)*w*1.02; dx = R.uniform(-.14, .14); timber(mb, R, (x-L/2+dx, yy, zz+.04), (x+L/2+dx+R.uniform(-.1, .1), yy+R.uniform(-.015, .015), zz+.04), w*.93, .08, R.choice((col, '#D49C5C', '#ECBE7E')), (0, 1, 0), .01)
        zz += .082
def sawdust(mb, R, x, y, rx, ry, h=.05, z=0., chips_=30):
    with put(mb, 0, 0, z+.008): mound(mb, R, x, y, rx, ry, h, '#DDA45C'); chips(mb, R, x, y, max(rx, ry)*1.15, chips_//4, h*.3)
def mill_frame_saw(mb, R):
    """Sega alternativa a telaio: montanti rossi, telaio mobile con la lama larga dentata, biella e tiranti."""
    cx, cy, H = .55, -1.3, 3.1
    for sg in (-1, 1):
        x = cx+sg*1.45
        for dy in (-.17, .17): timber(mb, R, (x, cy+dy, .02), (x, cy+dy, H), .24, .17, MILL_RED)
        for z in (.35, 1.1, 2.45, 2.9): timber(mb, R, (x, cy-.29, z), (x, cy+.29, z), .13, .11, MILL_DARK, (0, 0, 1)); peg(mb, R, (x, cy-.29, z))
        timber(mb, R, (x, cy, 1.0), (x+sg*.75, cy, .06), .14, .14, MILL_RED, (0, 1, 0))                        # puntoni al piede
    for z, t in ((2.66, .30), (3.02, .18), (.16, .22)): timber(mb, R, (cx-1.85, cy, z), (cx+1.85, cy, z), t, .30, MILL_RED, (0, 0, 1))
    for x in (cx-1.72, cx+1.72):
        with tint(mb, '#8A3A26'): log(mb, R, (x, cy-.2, 2.66), (x, cy+.2, 2.66), .085, wob=.08, seg=1)
    y = cy-.02                                                                                              # telaio mobile
    for sg in (-1, 1): timber(mb, R, (cx+sg*1.16, y, 1.05), (cx+sg*1.16, y, 2.5), .15, .12, '#C05A36'); [peg(mb, R, (cx+sg*1.16, y-.06, z), r=.028) for z in (1.25, 2.2)]
    for z in (1.16, 2.28): timber(mb, R, (cx-1.32, y-.02, z), (cx+1.32, y-.02, z), .17, .11, '#C05A36', (0, 0, 1))
    k = L3(30, 14, 6); teeth = []
    for i in range(k): x = cx+1.07-2.14*i/k; teeth += [(x, 1.62), (x-2.14/k*.72, 1.29)]
    with put(mb, 0, y-.10, 0):
        steel(mb, teeth+[(cx-1.07, 1.42), (cx-1.07, 2.02), (cx+1.07, 2.02)], .022, '#D4DCE0', .86)
        steel(mb, [(cx-1.09, 1.94), (cx+1.09, 1.94), (cx+1.09, 2.08), (cx-1.09, 2.08)], .05, '#8A9298', .8)
    for i in range(L3(7, 4, 0)): x = cx-.9+i*.3; log_iron(mb, R, (x, y-.16, 2.01), (x, y-.02, 2.01))
    for x in (cx-.75, cx+.75): log_iron(mb, R, (x, y, 2.38), (x, y, 2.58)); timber(mb, R, (x, y, 2.02), (x, y, 2.36), .07, .03, '#6A625E', (1, 0, 0), .005)
    timber(mb, R, (cx+.75, cy+.2, 1.3), (cx+1.05, cy+.45, .12), .10, .10, MILL_DARK, (0, 1, 0))                # biella verso il volano
    with put(mb, cx+1.1, cy+.52, .46, 0, 90):
        with tint(mb, '#7A5234'): lathe(mb, [(0, -.07, .8), (.42, -.07, 1), (.42, .07, 1), (0, .07, .8)], W_PAINT[0], n=L3(18, 10, 7))
        lathe(mb, [(0, -.11, .7), (.08, -.11, .9), (.08, .11, .9), (0, .11, .7)], IRON, n=8)
def mill_carriage(mb, R):
    """Binari, carrello e tronco in taglio."""
    with put(mb, -1.0, -2.55, 0, 9):
        for x in [-4.6+i*.72 for i in range(13)]: timber(mb, R, (x, -.82, .045), (x+R.uniform(-.03, .03), .82, .045), .19, .09, MILL_DARK, (1, 0, 0), .014)
        for y in (-.62, .62):
            timber(mb, R, (-4.95, y, .16), (4.3, y, .16), .14, .14, '#7E5236', (0, 1, 0))
            with tint(mb, '#7A7672'): plank(mb, R, (-.32, y, .242), (9.2, .055, .022), bev=.004)
        c = -1.25
        for y in (-.62, .62):
            for x in (c-1.0, c+1.0):
                with tint(mb, '#9A6A42'): log(mb, R, (x, y-.09, .42), (x, y+.09, .42), .17, wob=.05, seg=1)
                log_iron(mb, R, (x, y-.13, .42), (x, y+.13, .42))
        for y in (-.44, .44): timber(mb, R, (c-1.55, y, .52), (c+1.55, y, .52), .18, .15, '#8E5C38', (0, 1, 0))
        for x in (c-1.15, c+1.15):
            timber(mb, R, (x, -.72, .66), (x, .72, .66), .22, .15, MILL_RED, (1, 0, 0))
            for sg in (-1, 1): timber(mb, R, (x, sg*.56, .7), (x, sg*.66, 1.05), .13, .12, MILL_DARK, (1, 0, 0))
        bark_log(mb, R, (c-1.75, 0, 1.22), (c+1.85, 0, 1.22), .50, .47, col='#8E5238', seg=L3(12, 4, 2))
        for x in (c-.65, c+.75):                                                                              # corde che legano il tronco al carrello
            m = L3(16, 10, 6)
            for dx in L3((-.035, .035), (0,), (0,)): cord(mb, [V3(x+dx, math.cos(a)*.53, 1.22+math.sin(a)*.53) for a in (math.pi*(-.3+1.6*i/m) for i in range(m+1))], .026)
        sawlogs_ = ((c-2.45, .18), (c-2.75, .15))
        for x, r in sawlogs_: bark_log(mb, R, (x, -.55, r+.1), (x+.1, .3, r+.1), r, seg=2)
        sawdust(mb, R, c+2.6, -.1, 1.3, .9, .14, .0, 60); sawdust(mb, R, c-.2, -.85, 2.3, .55, .06, .0, 40)
def no_tufts(bx):
    """Scatole piatte scritte come rampe senza pendenza: skirt() non ci mette ciuffi d'erba a quota zero, qui il terreno sta piu' in basso."""
    return [(q[0], q[1], q[1][2], q[1][2]) if len(q) == 2 else q for q in bx]
def forest_sawmill(R):
    """Capannone aperto 14 x 9 m: tetto lungo di scandole, sega a telaio col tronco sul carrello, tettoia a sinistra, piloni della ruota, muro a secco fino a -3,5 m."""
    mb = MB(); X, Y = 7.0, 4.5; zE = 3.7
    # ---- fondazione
    with put(mb, 0, -5.3, 0): mill_dry_wall(mb, R, -7.35, 7.35, -3.5, -.10, .55)
    with put(mb, 7.35, 0, 0, 90): mill_dry_wall(mb, R, -5.2, 4.9, -3.5, -.04, .5, .6)
    with put(mb, -7.35, 0, 0, -90): mill_dry_wall(mb, R, -4.9, 5.2, -3.5, -.04, .5, .8)
    with put(mb, 0, 4.95, 0, 180): mill_dry_wall(mb, R, -7.35, 7.35, -3.5, -.04, .5, .4)
    x = -7.45
    while x < 7.3:                                                                                            # lastre di testa sul fronte
        w = R.uniform(.7, 1.35); w = min(w, 7.45-x)
        with tint(mb, R.choice(('#8A8A92', '#98928E', '#7C808C'))), put(mb, x+w/2, -5.0+R.uniform(-.06, .06), -.11, R.uniform(-3, 3)): chunk(mb, R, (0, 0, 0), (w*.98, .86, .23), rot=False, fine=C.lod == 0)
        if R.random() < .45 and C.lod < 2: cushion(mb, R, V3(x+w*.3, -5.38, -.08), R.uniform(.1, .22), R.choice(MILL_MOSS))
        x += w
    for i in range(L3(16, 9, 5)):                                                                             # massi e sporgenze al piede
        x = -7.3+14.6*(i+R.random()*.7)/L3(16, 9, 5); s_ = R.uniform(.6, 1.25); z = -3.5+R.uniform(0, .5)
        with tint(mb, R.choice(MILL_STONE)): chunk(mb, R, (x, -5.55-R.uniform(0, .35), z+s_*.2), (s_*1.3, s_*.9, s_*.85))
        if C.lod < 2: [cushion(mb, R, V3(x+R.gauss(0, .2), -5.65-R.uniform(0, .2), z+s_*.62), R.uniform(.12, .26), R.choice(MILL_MOSS)) for _ in range(3)]
    for x, z in ((-6.6, -2.0), (-2.9, -2.7), (-.6, -.55), (1.9, -1.9), (4.9, -.6), (6.6, -2.4), (-4.1, -.5), (3.3, -3.0)):
        fern(mb, R, x, -5.42, z, R.uniform(.55, .85))
    moss_run(mb, R, lambda t: V3(lerp(-7.3, 7.3, t), -5.36, -.55-1.6*((t*17) % 1)**2), 28, (.1, .24))
    # ---- pavimento
    with tint(mb, '#3A2C24'): quad(mb, [(-7.25, -4.72, -.09), (7.25, -4.72, -.09), (7.25, 4.85, -.09), (-7.25, 4.85, -.09)], DARK, 1.)
    n = L3(44, 26, 14)
    for i in range(n):
        x = -7.22+14.44*(i+.5)/n; cut = R.uniform(-1.8, 2.2)
        for a, b in ((-4.66-R.uniform(0, .08), cut), (cut+.012, 4.86)):
            with tint(mb, R.choice(('#C4935C', '#B48250', '#CFA066', '#A87A4C'))): plank(mb, R, (x, (a+b)/2, -.035), (14.44/n-.012, b-a, .07), long=1, bev=.008)
    # ---- ossatura
    front, back = (-7.0, -4.75, 4.55, 7.0), (-7.0, -3.5, 0, 3.5, 7.0)
    for y, xs in ((-Y, front), (Y, back)):
        for x in xs:
            with tint(mb, '#8C8A8E'): chunk(mb, R, (x, y, .07), (.56, .56, .2), rot=False)
            timber(mb, R, (x, y, .12), (x, y, zE+.02), .30, .30, MILL_WOOD)
            for dz in (.45, zE-.3): lash(mb, x, y, dz, .19, 3) if x in (-4.75, 4.55) and y < 0 else None
            for sg in (-1, 1):
                if -7.1 < x+sg < 7.1: timber(mb, R, (x, y, zE-1.05), (x+sg*.95, y, zE-.08), .15, .16, MILL_DARK, (0, 1, 0)); peg(mb, R, (x+sg*.86, y-.09, zE-.18))
            peg(mb, R, (x, y-.16, zE+.02), r=.045); peg(mb, R, (x, y-.16, zE-1.0))
        timber(mb, R, (-7.75, y, zE+.12), (7.75, y, zE+.12), .30, .28, MILL_WOOD, (0, 0, 1))
    for x in (-7.0, -4.75, -2.3, 0, 2.3, 4.55, 7.0):                                                          # catene, monaci e saette
        timber(mb, R, (x, -Y-.2, zE+.19), (x, Y+.2, zE+.19), .20, .22, MILL_DARK, (1, 0, 0)); peg(mb, R, (x, -Y-.2, zE+.19), r=.045)
        timber(mb, R, (x, 0, zE+.4), (x, 0, 6.28), .18, .18, MILL_WOOD)
        for sg in (-1, 1): timber(mb, R, (x, sg*.1, zE+.6), (x, sg*2.3, zE+1.28), .12, .13, MILL_DARK, (1, 0, 0))
    for x in (-7.0, 7.0):
        for y in (-1.5, 1.5): timber(mb, R, (x, y, .12), (x, y, zE+.3), .24, .24, MILL_WOOD)
        timber(mb, R, (x, -Y, 2.55), (x, Y, 2.55), .16, .20, MILL_DARK, (1, 0, 0)) if x < 0 else None
        for sg in (-1, 1): timber(mb, R, (x, sg*1.5, 2.6), (x, sg*.55, zE+.2), .13, .13, MILL_DARK, (1, 0, 0))
    # ---- tetto
    Rz, yr = 6.62, -.05
    def slope(y0, z0): return lambda u, v: V3(lerp(-7.85, 7.95, u), lerp(y0, yr, v), lerp(z0, Rz, v)-.09*math.sin(math.pi*u)*(.3+.7*v)-.06*math.sin(math.pi*v))
    fr, bk = slope(-5.45, 3.62), slope(5.2, 3.68)
    for f in (fr, bk):
        under_roof(mb, R, f, 15.8, 1.25); shingles(mb, R, f, .37, .43, moss=.8)
        for v in (.36, .70): [timber(mb, R, f(i/6, v)-V3(0, 0, .2), f((i+1)/6, v)-V3(0, 0, .2), .13, .13, MILL_DARK, (0, 0, 1), .015) for i in range(6)]
        for i in range(8): timber(mb, R, f(i/8, 0)+V3(0, 0, -.05), f((i+1)/8, 0)+V3(0, 0, -.05), .07, .17, MILL_DARK, (0, 0, 1), .015)
        for u in (0, 1):                                                                                      # tavole di bordo dei timpani
            for i in range(3): timber(mb, R, f(u, i/3)+V3(0, 0, .02), f(u, (i+1)/3)+V3(0, 0, .02), .15, .28, MILL_WOOD, (1, 0, 0), .025)
    ridge = [V3(x, yr, fr((x+7.85)/15.8, 1).z) for x in (-8.05+i*16.2/8 for i in range(9))]
    for a, b in zip(ridge, ridge[1:]):
        timber(mb, R, a+V3(0, 0, .14), b+V3(0, 0, .14), .34, .15, '#A06A40', (0, 1, 0))
        timber(mb, R, a+V3(0, 0, .28), b+V3(0, 0, .28), .16, .12, '#7A4C30', (0, 1, 0))
    for i in range(17): p = ridge[0].lerp(ridge[-1], (i+.3)/17); p.z = fr((p.x+7.85)/15.8 if abs(p.x) < 7.8 else .5*(p.x > 0)*2, 1).z; timber(mb, R, p+V3(0, -.24, .2), p+V3(0, .24, .42), .09, .09, MILL_WOOD, (1, 0, 0), .012); timber(mb, R, p+V3(0, .24, .2), p+V3(0, -.24, .42), .09, .09, MILL_WOOD, (1, 0, 0), .012)
    for sg in (-1, 1):                                                                                        # timpani di assi
        with put(mb, sg*7.02, 0, 0, 90*sg): wall_boards(mb, R, -4.2, 4.2, 0, zE+.45, lambda x: max(zE+.5, Rz-.28-abs(x)*.56), col=('#A87048', '#8E5C3C', '#B88052', '#7E5034'))
        for y in (-1.6, 1.6): timber(mb, R, (sg*7.06, y, zE+.4), (sg*7.06, y, Rz-.35-1.6*.56), .16, .12, MILL_DARK, (0, 1, 0))
        timber(mb, R, (sg*7.06, -3.6, zE+.45), (sg*7.06, 0, Rz-.75), .12, .18, MILL_DARK, (1, 0, 0)); timber(mb, R, (sg*7.06, 3.6, zE+.45), (sg*7.06, 0, Rz-.75), .12, .18, MILL_DARK, (1, 0, 0))
    # ---- pareti: fondo di assi con un tratto di pietra, fianco destro chiuso dietro la ruota
    wall_boards(mb, R, -6.9, 3.0, Y+.14, -.02, zE-.02, col=('#8A5E42', '#7C543C', '#9A6A48', '#6E4A36'), w=.31, gaps=((-.9, .5, 1.4, 2.45),))
    for x0, x1, z in ((-.95, .55, 1.35), (-.95, .55, 2.5)): timber(mb, R, (x0, Y+.06, z), (x1, Y+.06, z), .12, .14, MILL_DARK, (0, 0, 1))
    for z in (.55, 1.95, 3.2): timber(mb, R, (-7.0, Y+.05, z), (-.95 if z == 1.95 else 3.0, Y+.05, z), .13, .08, MILL_DARK, (0, 0, 1), .012)
    timber(mb, R, (.55, Y+.05, 1.95), (3.0, Y+.05, 1.95), .13, .08, MILL_DARK, (0, 0, 1), .012)
    with put(mb, 0, Y-.02, 0): mill_dry_wall(mb, R, 3.05, 6.9, 0, zE-.05, .42, .15)
    wall_boards(mb, R, 2.95, 6.95, Y+.42, -.02, zE-.02, col=('#8A5E42', '#7C543C', '#6E4A36'), w=.33)
    with put(mb, 7.08, 0, 0, 90): wall_boards(mb, R, -.2, Y, 0, -.02, zE, col=('#8A5E42', '#7C543C', '#9A6A48'), gaps=((1.4, 2.8, 1.3, 2.5),)); [timber(mb, R, (-.2, -.06, z), (Y, -.06, z), .14, .1, MILL_DARK, (0, 0, 1)) for z in (.5, 2.75)]
    with put(mb, -7.08, 0, 0, -90): wall_boards(mb, R, -4.5, -.9, 0, -.02, 1.15); timber(mb, R, (-4.6, -.02, 1.2), (-.8, -.02, 1.2), .2, .14, MILL_DARK, (0, 0, 1))
    mill_frame_saw(mb, R); mill_carriage(mb, R)
    # ---- tenda arancione e banco
    log_iron(mb, R, (-5.6, 1.05, 3.12), (-5.6, 1.05, 4.0)); log_iron(mb, R, (-3.05, 1.05, 3.12), (-3.05, 1.05, 4.0))
    with tint(mb, MILL_DARK): log(mb, R, (-5.75, 1.05, 3.12), (-2.9, 1.05, 3.12), .05, wob=.08, seg=3)
    with put(mb, -4.33, 1.02, 3.11): cloth(mb, R, 2.45, 1.85, '#F0922E', .2)
    for x in (-5.45, -4.33, -3.2): lash(mb, x, 1.05, 3.12, .06, 3)
    with put(mb, -4.35, 3.35, 0):
        for dy in (-.24, 0, .24): timber(mb, R, (-1.25, dy, .9), (1.25, dy, .9), .235, .09, '#B98452', (0, 1, 0))
        for x in (-1.05, 1.05):
            for y in (-.26, .26): timber(mb, R, (x, y, 0), (x, y, .86), .11, .11, MILL_DARK)
        timber(mb, R, (-1.05, .2, .3), (1.05, .2, .3), .09, .09, MILL_DARK, (0, 0, 1))
        chips(mb, R, 0, 0, .25, 8, .945); lantern(mb, R, .8, -.05, 1.36)
        with tint(mb, '#7A7068'): plank(mb, R, (-.6, 0, 1.01), (.34, .2, .13), bev=.02)
        for i in range(5): timber(mb, R, (-.1+i*.14, -.18, .96), (.0+i*.14, .14, .96), .045, .035, '#9A9A9A' if i % 2 else MILL_WOOD, (1, 0, 0), .006)
    with put(mb, -4.3, 3.45, .0): merge(mb, woodpile(R, 2.0, 3), 0, 0, 0)
    # ---- attrezzi appesi alla parete di fondo
    yw = Y-.06
    for x, z, L, a in ((-6.0, 2.6, 1.3, 74), (-2.1, 2.45, 1.5, 4), (-2.05, 2.0, 1.35, -3), (-5.0, 1.8, 1.2, 86), (2.05, 2.75, 1.1, 2)):
        with put(mb, x, yw-.04, z, 0, 0, a):
            saw_blade(mb, L, .15)
            for sg in (-1, 1):
                with tint(mb, '#A87048'): log(mb, R, (sg*(L/2+.03), 0, -.11), (sg*(L/2+.03), 0, .2), .026, wob=.1, seg=1)
    for x, z, a in ((-.2, 3.0, -62), (.3, 3.05, -55), (.8, 2.98, -68)):
        with put(mb, x, yw-.06, z-.5): axe(mb, R, (0, 0, 0), 0, a, .65)
    for i, x in enumerate((-6.55, -1.0, .85, 1.12, -2.9, -1.2)):          # il tratto da 1,3 a 2,8 resta libero per la porta
        z = (2.0, 3.1, 1.55, 1.75, 1.75, 1.9)[i]; log_iron(mb, R, (x, yw, z+.15), (x, yw-.08, z))
        if i % 2: hank(mb, R, x, yw-.1, z, .2, 4)
        else: timber(mb, R, (x, yw-.09, z), (x+.04, yw-.09, z-.75), .06, .04, MILL_WOOD, (1, 0, 0), .006); log_iron(mb, R, (x+.04, yw-.09, z-.75), (x+.16, yw-.09, z-.9)); log_iron(mb, R, (x+.04, yw-.09, z-.75), (x-.08, yw-.09, z-.92))
    for z in (1.55, 2.25):                                                                                    # mensole sul muro di pietra
        timber(mb, R, (3.3, Y-.22, z), (5.9, Y-.22, z), .38, .06, '#A87048', (0, 1, 0), .01)
        for x in (3.5, 5.7): timber(mb, R, (x, Y-.04, z-.3), (x, Y-.36, z-.04), .06, .06, MILL_DARK, (1, 0, 0), .008)
        for x in (3.7, 4.5, 5.3): merge(mb, pot(R, R.uniform(.4, .6)), x+R.uniform(-.1, .1), Y-.22, z+.04)
    for x, y, r, h in ((4.3, 3.55, .34, .85), (5.05, 3.6, .30, .75), (6.45, 3.8, .32, .8), (5.75, -3.95, .34, .86), (6.45, -3.3, .30, .76), (-6.35, 3.8, .3, .7)):
        with put(mb, x, y, 0): barrel(mb, R, r, h)
    for x, y, s_, a in ((3.1, 3.7, .7, 12), (3.2, 3.65, .45, -20), (6.3, 1.6, .6, 6), (6.35, .8, .48, 30)):
        with put(mb, x, y, .72 if (x, y) == (3.2, 3.65) else 0, a): crate(mb, R, s_, s_*.75)
    with put(mb, 4.3, .9, 0, 8):                                                                              # cavalletto da lavoro
        timber(mb, R, (-1.0, 0, .72), (1.0, 0, .72), .22, .16, '#B07A48', (0, 1, 0))
        for x in (-.75, .75):
            for sg in (-1, 1): timber(mb, R, (x, sg*.34, 0), (x, sg*.05, .66), .11, .11, MILL_DARK, (1, 0, 0))
        timber(mb, R, (-1.25, -.02, .85), (1.3, .03, .85), .3, .09, MILL_PALE, (0, 1, 0), .012); merge(mb, basket(R, .22, .2), -.3, -.55, 0)
    # ---- assi segate davanti a destra, attrezzi e corde a terra
    board_stack(mb, R, 3.55, -3.7, 0, 2.6, 4, 3); board_stack(mb, R, 3.3, -2.45, 0, 2.2, 2, 3, .27)
    for i in range(4): timber(mb, R, (6.35, -.5+i*.24, .02), (6.93, -.45+i*.24, 2.3+i*.09), .2, .045, R.choice((MILL_PALE, '#D49C5C', '#ECBE7E')), (0, 1, 0), .008)
    rope_coil(mb, R, 1.55, -4.2, 0, .34, 4); rope_coil(mb, R, -5.5, -3.9, 0, .28, 3); rope_coil(mb, R, 6.3, -1.4, 0, .25, 4)
    with put(mb, .35, -4.3, .05, -18):
        log_iron(mb, R, (-.35, 0, 0), (.3, 0, 0))
        for p in ((.3, 0, 0), (-.35, 0, 0)):
            for s_ in (-1, 1): log_iron(mb, R, p, (p[0]+math.copysign(.1, p[0]), s_*.08, 0))
    with put(mb, 1.5, -3.35, 0, 35): axe(mb, R, (0, 0, .28), 0, -30, .8); bark_log(mb, R, (0, 0, -.05), (0, 0, .28), .25, .23, seg=2)
    with tint(mb, '#A87048'): [log(mb, R, (-.4+i*.02, -4.4+i*.09, .06), (.9, -3.95+i*.16, .06), .032, wob=.1, seg=2) for i in range(2)]
    sawdust(mb, R, .9, -1.9, 2.2, 1.0, .11, 0, 80); sawdust(mb, R, -5.6, -2.3, 1.0, 1.2, .2, 0, 40); sawdust(mb, R, 1.8, .2, 1.5, 1.1, .05, 0, 30); sawdust(mb, R, -1.8, -4.0, 2.0, .6, .03, 0, 40)
    # ---- corde, carrucole e lanterne sul fronte
    pulley(mb, R, .55, -4.62, zE, .24, .28); pulley(mb, R, -3.4, -4.6, zE, .16, .1, False); pulley(mb, R, 5.7, -4.6, zE, .16, .08, False)
    for x in (4.55, 7.0): peg(mb, R, (x, -Y-.15, 2.45), r=.05); hank(mb, R, x, -Y-.22, 2.47, .3, 5)
    for x in (-4.75, -7.0): peg(mb, R, (x, -Y-.15, 2.2), r=.05); hank(mb, R, x, -Y-.21, 2.22, .24, 4)
    for a, b, s_ in (((-4.75, -4.5, 3.6), (-2.3, -4.7, 3.55), .32), ((4.55, -4.5, 3.6), (7.0, -4.5, 3.6), .28), ((-2.3, -4.7, 3.55), (.3, -4.7, 3.55), .22)): cord(mb, sag(a, b, s_), .028); [lash(mb, p[0], p[1], p[2]-.02, .06, 2) for p in (a, b)]
    for x, y, z in ((2.9, -4.55, 3.1), (-5.9, -4.55, 2.95), (-.9, .2, 3.05), (5.2, 2.4, 3.0)):
        log_iron(mb, R, (x, y, z+.16), (x, y, z+.75));
        with put(mb, x, y, z+.16, s=1.45): lantern(mb, R, 0, 0, -.16)
    for x, y in ((-7.0, -4.5), (7.0, -4.5)):
        for dz in (.55, .64): lash(mb, x, y, dz, .2, 3)
    # ---- tettoia laterale a sinistra
    for y in (-.3, 2.15, 4.55):
        timber(mb, R, (-9.75, y, -.1), (-9.75, y, 2.3), .2, .2, MILL_WOOD); pier(mb, R, -9.75, y, .55, .55, -3.5, -.05)
        timber(mb, R, (-9.95, y, 2.34), (-7.0, y, 3.08), .15, .16, MILL_DARK, (0, 1, 0)); timber(mb, R, (-9.75, y, 1.6), (-9.1, y, 2.42), .1, .1, MILL_DARK, (0, 1, 0))
    timber(mb, R, (-9.75, -.75, 2.28), (-9.75, 5.0, 2.28), .2, .18, MILL_WOOD, (0, 0, 1))
    lf = lambda u, v: V3(lerp(-10.35, -7.05, v), lerp(5.05, -.85, u), lerp(2.42, 3.34, v))
    under_roof(mb, R, lf, 5.9, 1.2); shingles(mb, R, lf, .36, .42, moss=2.2)
    for u in (0, 1): timber(mb, R, lf(u, -.02), lf(u, 1), .13, .2, MILL_WOOD, (0, 1, 0), .02)
    timber(mb, R, lf(0, 0), lf(1, 0), .07, .16, MILL_DARK, (0, 0, 1), .015)
    for i in range(L3(14, 9, 5)): y = -.55+5.3*(i+.5)/L3(14, 9, 5); timber(mb, R, (-9.95, y, -.05), (-7.25, y, -.05), 5.3/L3(14, 9, 5)-.02, .08, R.choice(('#8A5E42', '#9A6A48')), (0, 1, 0), .01)
    for y in (-.45, 4.6): timber(mb, R, (-9.95, y, -.18), (-7.2, y, -.18), .2, .18, MILL_DARK, (0, 0, 1))
    with put(mb, -8.7, 3.7, 0): merge(mb, woodpile(R, 1.6, 4), 0, 0, 0)
    with put(mb, -9.2, 1.5, 0, 90): merge(mb, woodpile(R, 1.7, 3), 0, 0, 0)
    with put(mb, -8.0, .35, 0, 24): crate(mb, R, .62, .46)
    bark_log(mb, R, (-9.0, -.05, .0), (-9.0, -.05, .42), .26, .24, seg=2); axe(mb, R, (-9.0, -.05, .42), 30, -14, .8)
    for y in (.5, 1.0, 1.5): herbs(mb, R, -9.6, 2.2, y=y)
    lantern(mb, R, -9.75, -.55, 1.95)
    # ---- telo sul ripiano basso davanti a sinistra
    for x in (-7.0, -5.95, -4.9):
        timber(mb, R, (x, -5.35, -2.34), (x, -6.55, -2.34), .16, .12, MILL_DARK, (1, 0, 0))
        pier(mb, R, x, -6.3, .5, .55, -3.5, -2.42)
    for y in (-5.62, -5.9, -6.18, -6.46): timber(mb, R, (-7.15, y, -2.24), (-4.75, y, -2.24), .26, .07, '#9A6A48', (0, 1, 0), .01)
    with put(mb, -5.95, -5.6, -2.2): merge(mb, woodpile(R, 1.6, 4), 0, 0, 0)
    for x in (-7.0, -4.9): timber(mb, R, (x, -6.5, -2.3), (x, -6.5, -1.15), .11, .11, MILL_WOOD); timber(mb, R, (x, -5.38, -1.1), (x, -5.38, -.5), .11, .11, MILL_WOOD)
    with tint(mb, '#DC8A36'):
        tf = lambda u, v: V3(lerp(-7.25, -4.65, u), lerp(-6.68, -5.34, v), lerp(-1.14, -.56, v)-.11*math.sin(math.pi*u)-.05*math.sin(math.pi*v))
        sheet(mb, tf, L3(10, 6, 3), L3(5, 3, 2), PLASTER, lambda u, v: .85+.15*math.sin(u*9), flip=False); sheet(mb, lambda u, v: tf(u, v)-V3(0, 0, .02), L3(10, 6, 3), L3(5, 3, 2), PLASTER, .66, flip=True)
        sheet(mb, lambda u, v: tf(u, 0)+V3(0, 0, -.17*(1-v)*(.55+.45*abs(math.sin(u*math.pi*6)))), L3(24, 12, 4), 1, PLASTER, .9)
    cord(mb, sag((-7.25, -6.68, -1.13), (-4.65, -6.68, -1.13), .11), .022)
    # ---- piloni e cuscinetti della ruota
    wx, wy, wz = WHEEL_AT
    for y, w in ((wy-1.02, .8), (wy+1.05, 1.0)):
        pier(mb, R, wx, y, w, .56, -3.5, wz-.36)
        timber(mb, R, (wx-w/2-.08, y, wz-.27), (wx+w/2+.08, y, wz-.27), .56, .18, MILL_WOOD, (0, 1, 0))
        for sg in (-1, 1): timber(mb, R, (wx+sg*.3, y, wz-.2), (wx+sg*.3, y, wz+.26), .18, .42, MILL_RED, (1, 0, 0)); peg(mb, R, (wx+sg*.3, y-.23, wz+.1))
        timber(mb, R, (wx-.44, y, wz+.30), (wx+.44, y, wz+.30), .46, .10, '#6A625E', (0, 1, 0), .012)
        for i in range(L3(6, 3, 0)): cushion(mb, R, V3(wx+R.uniform(-.45, .45), y-.3, wz-.45-R.uniform(0, 1.6)), R.uniform(.1, .2), R.choice(MILL_MOSS))
    for z in (-.55, -2.2): timber(mb, R, (7.3, wy-1.02, z), (wx, wy-1.02, z), .2, .2, MILL_DARK, (0, 0, 1)); timber(mb, R, (7.3, wy+1.05, z), (wx, wy+1.05, z), .2, .2, MILL_DARK, (0, 0, 1))
    with tint(mb, MILL_WOOD): log(mb, R, (wx, wy+1.05, wz), (5.9, wy+1.05, wz), .11, wob=.05)                  # rimando verso la sega
    # ---- falda bassa dietro la ruota
    rf = lambda u, v: V3(lerp(11.0, 7.25, v), lerp(-.55, 5.0, u), lerp(2.95, 4.1, v))
    under_roof(mb, R, rf, 5.5, 1.25); shingles(mb, R, rf, .36, .42, moss=1.8)
    for u in (0, 1): timber(mb, R, rf(u, -.02), rf(u, 1), .13, .2, MILL_WOOD, (0, 1, 0), .02)
    timber(mb, R, rf(0, 0), rf(1, 0), .07, .16, MILL_DARK, (0, 0, 1), .015)
    for y in (-.3, 2.2, 4.6):
        timber(mb, R, (10.65, y, -.2), (10.65, y, 2.9), .22, .22, MILL_WOOD); pier(mb, R, 10.65, y, .6, .6, -3.5, -.1)
        timber(mb, R, (10.65, y, 2.15), (9.9, y, 3.1), .11, .11, MILL_DARK, (0, 1, 0))
    timber(mb, R, (10.65, -.55, 2.86), (10.65, 4.95, 2.86), .2, .2, MILL_WOOD, (0, 0, 1))
    for z in (.9, -.05): timber(mb, R, (10.65, -.3, z), (10.65, 4.6, z), .12, .14, MILL_DARK, (0, 0, 1))
    for x, y, s_ in ((-7.5, -5.3, .7), (7.6, -5.25, .65), (-10.3, 4.9, .7), (-7.4, -1.0, .45), (7.55, .4, .5), (7.7, 4.9, .6)): fern(mb, R, x, y, -.05 if y > -2 else -.6, s_)
    for x, y in ((-7.3, -4.9), (7.3, -4.9), (6.8, -5.05), (-6.1, -5.1)):
        for _ in range(L3(12, 4, 2)): blade(mb, R, (x+R.gauss(0, .12), y+R.gauss(0, .1), -.02), R.uniform(.1, .3), .025*L3(1, 1.8, 2.8), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .8)
    # ---- porta della sala delle ruote, col bussolotto di assi che la copre sul retro
    dx, yb = MILL_DOOR, 6.0
    with put(mb, dx, Y-.10, 0): door(mb, R, 1.04, 1.95, arch=False, col=MILL_RED, stones=False, step=False)
    lt = lambda y: lerp(3.12, 2.60, (y-4.66)/(yb-4.66))
    wall_boards(mb, R, dx-.98, dx+.98, yb, -.14, lt(yb), col=('#8A5E42', '#7C543C', '#9A6A48', '#6E4A36'), w=.28)
    for sg in (-1, 1):
        with put(mb, dx+sg*.98, 0, 0, 90): wall_boards(mb, R, 4.66, yb, 0, -.14, lt, col=('#8A5E42', '#7C543C', '#9A6A48'), w=.28)
        timber(mb, R, (dx+sg*.98, yb, -3.5), (dx+sg*.98, yb, 2.62), .17, .17, MILL_WOOD); timber(mb, R, (dx+sg*.98, 4.75, .02), (dx+sg*.98, yb, .02), .13, .16, MILL_DARK, (1, 0, 0))
        timber(mb, R, (dx+sg*.98, yb, -1.15), (dx+sg*.98, 5.05, -.22), .12, .12, MILL_DARK, (1, 0, 0))
    timber(mb, R, (dx-1.1, yb, -.20), (dx+1.1, yb, -.20), .18, .18, MILL_DARK, (0, 0, 1)); timber(mb, R, (dx-1.05, yb+.05, 1.3), (dx+1.05, yb+.05, 1.3), .12, .08, MILL_DARK, (0, 0, 1), .012)
    for i in range(5): timber(mb, R, (dx-1.0, 4.9+i*.25, -.07), (dx+1.0, 4.9+i*.25, -.07), .24, .06, '#8A5E42', (0, 1, 0), .01)
    af = lambda u, v: V3(lerp(dx+1.25, dx-1.25, u), lerp(yb+.30, 4.66, v), lerp(2.55, 3.20, v))
    under_roof(mb, R, af, 2.5, 1.2); shingles(mb, R, af, .34, .38, moss=2.)
    F = .07
    bx = [((dx-1.08, 4.75, -3.5), (dx+1.08, yb+.1, 2.6)), ((-7.3, -5.3, -3.5), (7.3, 4.9, 0.)), ((-9.95, -.6, -.3), (-7.3, 4.8, 0.)),
          ((-7.0, 4.5, F), (7.1, 4.75, zE)), ((6.98, -.2, F), (7.2, 4.5, zE)), ((-7.2, -4.5, F), (-6.98, -.9, 1.2))]
    bx += [((x-.17, y-.17, F), (x+.17, y+.17, zE)) for y, xs in ((-Y, front), (Y, back)) for x in xs]+[((x-.14, y-.14, F), (x+.14, y+.14, zE)) for x in (-7, 7) for y in (-1.5, 1.5)]
    bx += [((-1.1, -1.4, F), (-.75, -.7, 3.6)), ((1.85, -1.4, F), (2.2, -.7, 3.6)), ((-.75, -1.2, 1.2), (1.85, -.9, 3.3))]
    bx += [((-4.3, -3.35, F), (-.2, -1.8, 1.7)), ((-5.6, 3.1, F), (-3.1, 3.9, .95)), ((2.2, -4.2, F), (4.95, -3.2, .6)), ((2.1, -2.85, F), (4.5, -2.05, .3)),
           ((3.2, .55, F), (5.4, 1.25, .9)), ((3.9, 3.2, F), (5.4, 3.95, .85)), ((5.4, -4.3, F), (6.8, -2.95, .85)), ((-9.7, 3.0, F), (-7.7, 3.75, 1.0)), ((-9.95, -.45, F), (-9.55, 4.7, 1.0))]
    bx += [((-7.85, -5.45, 3.6), (7.95, yr, 4.0), 3.66, Rz+.05), ((-7.85, yr, 3.6), (7.95, 5.2, 4.0), Rz+.05, 3.72),
           ((wx-2.75, wy-.62, -1.2), (wx+2.75, wy+.62, wz+2.0)), ((wx-.5, wy-1.32, -3.5), (wx+.5, wy-.74, wz+.3)), ((10.5, -.45, F), (10.8, 4.75, 2.9))]
    return mb, no_tufts(bx)
def forest_waterwheel(R):
    """Ruota a cassette di 5,5 m: due corone, 24 pale a cassetta, razze con controventi rossi. Origine sul mozzo, asse lungo Y; girando col fronte a -Y va in senso orario."""
    mb = MB(); r, w = 2.75, .52; n = L3(24, 24, 12); P = lambda rr, a, y=0: V3(math.cos(a)*rr, y, math.sin(a)*rr)
    for y in (-w, w):
        sg = 1 if y > 0 else -1
        for i in range(n):
            a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; m = (a+b)/2; rot = Matrix.Rotation(-m+math.pi/2, 4, 'Y')
            for rr, wd, th, col, dy in ((2.47, .50, .13, R.choice(('#7E5034', '#8A5A3A', '#724830')), 0), (2.71, .11, .055, MILL_RED, .085), (2.24, .09, .04, MILL_DARK, .075)):
                with tint(mb, col): plank(mb, R, P(rr, m, y+sg*dy), (2*math.tan(math.pi/n)*rr+.008, th, wd), rot, bev=.014)
            log_iron(mb, R, P(2.52, a, y+sg*.05), P(2.52, a, y+sg*.12))
            if C.lod == 0: timber(mb, R, P(2.27, a, y+sg*.076), P(2.66, a, y+sg*.076), .11, .03, '#6A625E', P(1, a+math.pi/2), .006)
        for i in range(8):
            a = 2*math.pi*(i+.5)/8; side = P(1, a+math.pi/2)
            timber(mb, R, P(.3, a, y*.88), P(2.34, a, y*.88), .20, .13, '#8A5A3A', side)
            timber(mb, R, P(1.9, a, y*.88+sg*.08), P(2.62, a, y*.88+sg*.08), .25, .05, MILL_RED, side, .012)
            peg(mb, R, P(2.1, a, y*.88+sg*.11), (0, sg, 0), .05); peg(mb, R, P(2.48, a, y*.88+sg*.11), (0, sg, 0), .05)
            a2 = a+2*math.pi/8; timber(mb, R, P(1.38, a, y*.88), P(1.38, a2, y*.88), .13, .10, MILL_RED, P(1, (a+a2)/2))
            timber(mb, R, P(.7, a, y*.86), P(1.36, a+.38, y*.86), .09, .08, MILL_DARK, P(1, a+math.pi/2), .012)
    k = L3(24, 24, 12)
    for i in range(k):
        a = 2*math.pi*i/k; m = a+math.pi/k
        with tint(mb, R.choice(('#6E4A32', '#7C5438', '#63442E'))):
            plank(mb, R, P(2.21, m), (2*math.tan(math.pi/k)*2.21+.006, 2*w-.06, .06), Matrix.Rotation(-m+math.pi/2, 4, 'Y'), bev=.008)
        p0, p1 = P(2.22, a), P(2.73, a+.20)                                                                   # fondo della cassetta, inclinato contro il verso di rotazione
        with tint(mb, R.choice(('#8E603E', '#9A6A44', '#7E5436'))): lay(mb, R, p0, p1, 2*w-.02, .065, V3(0, 1, 0), bev=.01)
    with tint(mb, '#7A4C30'): log(mb, R, (0, -.80, 0), (0, .80, 0), .36, .36, wob=.05, seg=2)
    with tint(mb, MILL_DARK): log(mb, R, (0, -1.3, 0), (0, 1.3, 0), .19, .19, wob=.04, seg=2)
    for y in (-.74, -.36, .36, .74):
        with put(mb, 0, y, 0, 0, 90): lathe(mb, [(.37, -.05, .7), (.40, -.04, 1), (.40, .04, 1), (.37, .05, .7)], IRON, n=L3(20, 12, 8))
    for sg in (-1, 1):
        with put(mb, 0, sg*.83, 0, 0, 90):
            with tint(mb, MILL_RED): lathe(mb, [(0, -.05, .7), (.29, -.05, .9), (.29, .05, 1), (0, .05, .8)], W_PAINT[0], n=8)
        for i in range(8): peg(mb, R, P(.21, i*.785, sg*.88), (0, sg, 0), .035)
    if C.lod < 2: [cushion(mb, R, P(2.77, a, R.choice((-w, w))), R.uniform(.06, .11), R.choice(MILL_MOSS)) for a in (3.6, 3.9, 4.3, 4.55, 4.9, 5.3, 2.9)]
    blade(mb, R, (0, 0, 0), .08, .02, .2, 0, 0); return mb, []
def water_sheet(mb, f, nu, nv, sd, foam=0., flip=False, double=False):
    """Acqua ferma nella forma: tinta nei colori dei vertici, con filetti e schiuma."""
    def c(u, v):
        q = max(0, n3((u*14, v*3.1, sd), 1.)*1.9+n3((u*31, v*7, sd+4), 1.)*.8-.28)+foam*(max(0, u-.6)*1.6); q = min(1, q)
        return tuple(lerp(a, b, q) for a, b in zip((.20, .46, .50), (.95, 1.0, 1.0)))
    o = getattr(mb, 't', None); mb.t = None; sheet(mb, f, nu, nv, PLASTER, c, lambda u, v: (tri_wave(u*4), .2+.5*v), flip=flip)
    if double: sheet(mb, lambda u, v: f(u, v)-V3(.015, 0, .012), nu, nv, PLASTER, c, lambda u, v: (tri_wave(u*4), .2+.5*v), flip=not flip)
    mb.t = o
def forest_log_flume(R):
    """Canale di assi su cavalletti, 8 m: la bocca (x = 0, fondo a z = 3) versa sulla ruota, a monte (x = 8) e' a z = 3,5."""
    mb = MB(); L, z0, z1, hw = 8.0, 3.0, 3.5, .46; zb = lambda x: lerp(z0, z1, x/L)
    for k in range(L3(4, 4, 2)):
        a, b = L*k/L3(4, 4, 2), L*(k+1)/L3(4, 4, 2)
        for y in (-.30, 0, .30): timber(mb, R, (a, y, zb(a)-.04), (b, y, zb(b)-.04), .295, .08, R.choice(('#8E603E', '#7E5436', '#9A6A44')), (0, 1, 0), .01)
        for sg in (-1, 1):
            for j, col in enumerate((('#8A5A3A', '#7A5034'), ('#9A6A44', '#86583A'))):
                y = sg*(hw+.02); dz = .07+j*.215; timber(mb, R, (a, y, zb(a)+dz), (b, y, zb(b)+dz), .07, .205, R.choice(col), (0, 1, 0), .012)
    for sg in (-1, 1): timber(mb, R, (-.05, sg*(hw+.02), zb(0)+.43), (L+.05, sg*(hw+.02), zb(L)+.43), .13, .07, MILL_DARK, (0, 1, 0), .012)
    for i in range(7):                                                                                        # telai a U che stringono le sponde
        x = .08+i*(L-.16)/6; z = zb(x)
        for sg in (-1, 1): timber(mb, R, (x, sg*(hw+.11), z-.22), (x, sg*(hw+.11), z+.52), .11, .11, MILL_DARK); [peg(mb, R, (x, sg*(hw+.17), z+dz), (0, sg, 0)) for dz in (.07, .29)]
        timber(mb, R, (x, -hw-.22, z-.17), (x, hw+.22, z-.17), .14, .15, MILL_DARK, (1, 0, 0))
    for sg in (-1, 1): timber(mb, R, (-.02, sg*.40, zb(0)-.16), (L, sg*.40, zb(L)-.16), .16, .18, MILL_WOOD, (0, 1, 0))
    for x in (.95, 3.15, 5.35, 7.6):                                                                          # cavalletti
        z = zb(x)-.3
        for sg in (-1, 1):
            timber(mb, R, (x, sg*1.05, -3.5), (x, sg*.52, z+.12), .2, .2, MILL_WOOD, (1, 0, 0))
            with tint(mb, R.choice(MILL_STONE)): chunk(mb, R, (x, sg*1.08, -3.4), (.7, .7, .45))
            if C.lod < 2: cushion(mb, R, V3(x-.1, sg*1.1, -3.2), .2, R.choice(MILL_MOSS))
        timber(mb, R, (x, -.75, z), (x, .75, z), .18, .18, MILL_DARK, (1, 0, 0))
        ys = lambda zz: 1.05-.53*(zz+3.5)/(z+3.62)
        for za, zc in ((-2.6, -.3), (-.1, z-.25)):
            timber(mb, R, (x-.06, -ys(za), za), (x-.06, ys(zc), zc), .12, .09, MILL_DARK, (1, 0, 0)); timber(mb, R, (x+.06, ys(za), za), (x+.06, -ys(zc), zc), .12, .09, MILL_DARK, (1, 0, 0))
        timber(mb, R, (x, -ys(-.2)-.12, -.2), (x, ys(-.2)+.12, -.2), .13, .13, MILL_WOOD, (1, 0, 0))
        lash(mb, x, -ys(z-.3), z-.3, .15, 3)
    for y in (-1.0, 1.0): timber(mb, R, (.95, y*.93, -1.4), (3.15, y*.93, -1.4), .12, .12, MILL_DARK, (0, 0, 1)); timber(mb, R, (5.35, y*.93, -1.4), (7.6, y*.93, -1.4), .12, .12, MILL_DARK, (0, 0, 1))
    xs = [1.6, 3.2, 4.8, 6.4, 7.95]                                                                           # staccionata sopra la sponda davanti
    for x in xs: timber(mb, R, (x, -hw-.22, zb(x)-.1), (x, -hw-.22, zb(x)+1.15), .13, .13, MILL_WOOD)
    for a, b in zip(xs, xs[1:]): timber(mb, R, (a-.1, -hw-.22, zb(a)+1.02), (b+.1, -hw-.22, zb(b)+1.02), .09, .12, '#9A6A44', (0, 1, 0), .012)
    water_sheet(mb, lambda u, v: V3(L*(1-u), lerp(-hw+.02, hw-.02, v), zb(L*(1-u))+.21+.022*n3((u*22, v*4, 3), 1.)), L3(48, 24, 8), L3(6, 4, 2), 2., foam=.5)
    def fall(u, v):                                                                                           # la lama d'acqua che cade nelle cassette
        y = lerp(-hw+.06, hw-.06, v)*(1+.18*u); return V3(-.62*u+.03*n3((v*9, u*3, 1), 1.), y, z0+.21-1.45*u*u-.06*u+.04*n3((v*7, u*5, 6), 1.))
    water_sheet(mb, fall, L3(14, 8, 4), L3(8, 5, 2), 7., foam=.9, flip=True, double=True)
    o = getattr(mb, 't', None); mb.t = None
    for i in range(L3(46, 14, 0)):                                                                            # spruzzi
        u = R.uniform(.55, 1.15); p = fall(min(1, u), R.random())+V3(R.gauss(0, .08), R.gauss(0, .06), R.gauss(0, .1)-.6*max(0, u-1)); s_ = R.uniform(.015, .05)
        mb.add([p+V3(s_, 0, 0), p+V3(0, s_*.8, 0), p+V3(-s_*.5, -s_*.5, 0), p+V3(0, 0, s_*1.6)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], [uv(PLASTER, .5, .5)]*4, [(.92, .98, 1.)]*4, smooth=False)
    mb.t = o
    for i in range(L3(16, 8, 0)): x = R.uniform(0, L); cushion(mb, R, V3(x, R.choice((-1, 1))*(hw+.07), zb(x)-.02), R.uniform(.06, .13), R.choice(MILL_MOSS))
    for x, y in ((1.2, -1.3), (5.0, 1.3), (7.3, -1.25)): fern(mb, R, x, y, -3.3, .7)
    blade(mb, R, (1.0, -1.0, -3.5), .2, .03, .4, 0, 1)
    bx = [((0, -hw-.15, z0-.35), (L, hw+.15, z0), z0+.42, z1+.42, 'x')]+[((x-.15, sg*.8-.3, -3.5), (x+.15, sg*.8+.3, zb(x)-.3)) for x in (.95, 3.15, 5.35, 7.6) for sg in (-1, 1)]
    return mb, no_tufts(bx)
def forest_log_chute(R):
    """Scivolo alto dei tronchi: culla di travi che sale verso -X (basso in x = 0 a quota 4,2; alto in x = -11 a quota 9), due tronchi, capra a A, albero con carrucola e funi."""
    mb = MB(); L, z0, z1 = 11.0, 4.2, 9.0; z = lambda x: lerp(z0, z1, -x/L)
    for sg in (-1, 1):
        timber(mb, R, (.35, sg*.98, z(.35)-.55), (-L-.2, sg*.98, z(-L-.2)-.55), .26, .28, MILL_WOOD, (0, 1, 0))
        timber(mb, R, (.3, sg*1.08, z(.3)-.05), (-L-.15, sg*1.08, z(-L-.15)-.05), .14, .2, '#8E603E', (0, 1, 0))
    for i in range(11):
        x = .15-i*1.11; timber(mb, R, (x, -1.25, z(x)-.62), (x, 1.25, z(x)-.62), .2, .18, MILL_DARK, (1, 0, 0))
        for sg in (-1, 1): timber(mb, R, (x, sg*1.1, z(x)-.6), (x, sg*1.2, z(x)+.22), .13, .13, MILL_WOOD, (1, 0, 0)); peg(mb, R, (x, sg*1.27, z(x)-.05), (0, sg, 0), .05)
    for x0, x1, y in ((.75, -7.8, -.47), (-2.6, -11.5, .48)):
        bark_log(mb, R, (x0, y, z(x0)-.06), (x1, y, z(x1)-.06), .47, .43, col='#96583A', stubs=2, seg=L3(22, 7, 3))
        for t in (.22, .74):                                                                                  # legature
            x = lerp(x0, x1, t); m = L3(16, 10, 6); c = V3(x, y, z(x)-.06); up = V3(math.sin(math.atan2(z1-z0, L)), 0, math.cos(math.atan2(z1-z0, L)))
            for d in L3((-.04, .04), (0,), (0,)): cord(mb, [c+V3(d, 0, 0)+V3(0, 1, 0)*math.cos(a)*.50+up*math.sin(a)*.50 for a in (2*math.pi*i/m for i in range(m+1))], .03)
    for x, sp, t in ((-6.2, 1.9, .24), (-10.3, 1.7, .2), (-1.6, 1.35, .17)):                                  # capre
        zt = z(x)-.72
        for sg in (-1, 1): timber(mb, R, (x, sg*sp, -2.5), (x, sg*.72, zt+.2), t, t, MILL_WOOD, (1, 0, 0))
        yy = lambda zz, sp=sp, zt=zt: lerp(sp, .72, (zz+2.5)/(zt+2.7))
        levels_ = [-1.6+i*(zt+1.6-.4)/3 for i in range(4)]
        for zz in levels_[1:]: timber(mb, R, (x, -yy(zz)-.15, zz), (x, yy(zz)+.15, zz), .14, .15, MILL_DARK, (1, 0, 0)); [peg(mb, R, (x-.09, sg*yy(zz), zz), (-1, 0, 0), .045) for sg in (-1, 1)]
        for za, zc in zip(levels_, levels_[1:]): timber(mb, R, (x-.09, -yy(za), za), (x-.09, yy(zc), zc), .1, .08, MILL_DARK, (1, 0, 0)); timber(mb, R, (x+.09, yy(za), za), (x+.09, -yy(zc), zc), .1, .08, MILL_DARK, (1, 0, 0))
        for sg in (-1, 1):
            with tint(mb, R.choice(MILL_STONE)): chunk(mb, R, (x, sg*(sp-.03), -2.45), (.8, .8, .55))
            lash(mb, x, sg*yy(zt), zt, .17, 4)
            if C.lod < 2: fern(mb, R, x+.35, sg*(sp+.2), -2.4, .7); cushion(mb, R, V3(x, sg*sp, -2.15), .26, R.choice(MILL_MOSS))
    zt = z(-6.2)
    for sg in (-1, 1): timber(mb, R, (-6.2, sg*1.45, zt-1.5), (-6.2, sg*.16, zt+3.3), .17, .17, MILL_WOOD, (1, 0, 0))   # albero di carico
    timber(mb, R, (-6.2, -.6, zt+2.45), (-6.2, .6, zt+2.45), .13, .15, MILL_DARK, (1, 0, 0)); timber(mb, R, (-6.2, -.35, zt+3.15), (-6.2, .35, zt+3.15), .18, .18, MILL_DARK, (1, 0, 0))
    lash(mb, -6.2, 0, zt+3.2, .22, 5); pulley(mb, R, -6.2, -.42, zt+3.05, .24, .05, False)
    top = V3(-6.2, -.45, zt+2.75)
    for x, y in ((-1.3, -.47), (-4.6, -.47)): cord(mb, sag(top, (x, y, z(x)+.43), .12), .035)
    for x, y in ((.2, -1.3), (-11.0, 1.3)): cord(mb, sag((-6.2, y*.12, zt+3.3), (x, y*.85, z(x)-.3), .2), .028)
    for sg in (-1, 1): cord(mb, sag((-6.2, sg*.2, zt+3.25), (-3.6, sg*3.0, -.4), .25), .028); log(mb, R, (-3.65, sg*3.0, -3.0), (-3.55, sg*3.02, -.3), .13, wob=.15, seg=2)
    hank(mb, R, -1.6, -1.15, z(-1.6)-.55, .26, 4)
    for x, sg in ((-2, 1), (-4.5, -1), (-8, 1), (-9.5, -1), (-.3, -1)):
        for i in range(L3(5, 3, 0)): cushion(mb, R, V3(x+R.uniform(-.4, .4), sg*1.1, z(x)+.04-.02), R.uniform(.09, .17), R.choice(MILL_MOSS))
    blade(mb, R, (-6.2, -1.9, -2.5), .25, .03, .4, 0, 1)
    # lastra inclinata sottile: sotto lo scivolo si passa (un cuneo pieno sarebbe un muro invisibile)
    deck = [(x, y, z(x)+.5-d) for x in (-L, 0) for y in (-1.2, 1.2) for d in (.55, 0)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    bx = [('mesh', deck, faces)]+[((x-.15, sg*(sp*.7)-.3, -2.5), (x+.15, sg*(sp*.7)+.3, z(x)-.7)) for x, sp in ((-6.2, 1.9), (-10.3, 1.7), (-1.6, 1.35)) for sg in (-1, 1)]
    return mb, no_tufts(bx)
def forest_mill_walkway(R):
    """Passerella bassa di assi, modulo da 6 m lungo X largo 1,7 m, piano a z = 0; pali fino a -3."""
    mb = MB(); L, hw = 6.0, .85; n = L3(19, 14, 8)
    for i in range(n):
        x = -L/2+L*(i+.5)/n; q = R.uniform(-.09, .09)
        timber(mb, R, (x+R.uniform(-.012, .012), -hw+q, -.045+R.uniform(-.012, 0)), (x+R.uniform(-.02, .02), hw+q, -.045+R.uniform(-.012, 0)), L/n-.028, .09, R.choice(('#A87A4C', '#8E643E', '#B4885A', '#7E5636')), (1, 0, 0), .014)
    for y in (-.62, .62): timber(mb, R, (-L/2, y, -.2), (L/2, y, -.2), .2, .2, MILL_DARK, (0, 1, 0))
    for x in (-1.5, 1.5):
        timber(mb, R, (x, -hw-.3, -.38), (x, hw+.3, -.38), .2, .18, MILL_WOOD, (1, 0, 0))
        for sg in (-1, 1):
            with tint(mb, '#7A5034'): log(mb, R, (x+R.uniform(-.05, .05), sg*(hw+.16), -3.0), (x, sg*(hw+.12), .28+R.uniform(0, .12)), .15, .12, wob=.14)
            lash(mb, x, sg*(hw+.13), -.3, .165, 4)
            if C.lod < 2: [cushion(mb, R, V3(x+R.gauss(0, .08), sg*(hw+.16), z), R.uniform(.09, .17), R.choice(MILL_MOSS)) for z in (-1.9, -2.3)]
        timber(mb, R, (x, -hw-.1, -2.0), (x, hw+.1, -.55), .11, .1, MILL_DARK, (1, 0, 0))
    for sg in (-1, 1): timber(mb, R, (-1.5, sg*(hw+.05), -1.5), (1.5, sg*(hw+.05), -.42), .11, .09, MILL_DARK, (0, 1, 0))
    moss_run(mb, R, lambda t: V3(lerp(-L/2+.1, L/2-.1, t), (1 if int(t*13) % 2 else -1)*(hw-.02), -.02), 16, (.05, .11))
    for x, y in ((-2.2, -1.2), (.4, 1.25), (2.3, -1.15)): fern(mb, R, x, y, -.9, .55)
    blade(mb, R, (0, hw, -.1), .15, .02, .4, 0, 1)
    return mb, no_tufts([((-L/2, -hw-.05, -.3), (L/2, hw+.05, 0.))]+[((x-.14, sg*(hw+.13)-.14, -3.0), (x+.14, sg*(hw+.13)+.14, -.3)) for x in (-1.5, 1.5) for sg in (-1, 1)])
def _seeded(fn, seed): return lambda R: fn(random.Random(seed))                                               # seme proprio: non dipende dal posto nell'elenco del kit
SAWMILL = {k: _seeded(fn, 4100+i*13) for i, (k, fn) in enumerate((("forest_sawmill", forest_sawmill), ("forest_waterwheel", forest_waterwheel), ("forest_log_flume", forest_log_flume), ("forest_log_chute", forest_log_chute), ("forest_mill_walkway", forest_mill_walkway)))}
