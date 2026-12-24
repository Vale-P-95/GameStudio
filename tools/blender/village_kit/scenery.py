"""Paesaggio di Stillmere dalle tavole 82-87: rocce, ceppi, fiori, rovine e sentieri della palude. Quota 0 = suolo o pelo dell'acqua."""

GNEISS = ('#6E716C', '#62665F', '#777873')
MOSSY = '#8A9474'


def tilt3(x, y, z): return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")


def rock(mb, R, x, y, z, sx, sy, sz, mossy=3):
    """Masso scolpito con zolle di muschio sul tetto."""
    with tint(mb, R.choice(GNEISS)): boulder(mb, R, (x, y, z), (sx, sy, sz), rough=.20)
    for i in range(L3(mossy*3, mossy*2, 2)):
        u, v = (R.uniform(-.28, .28), R.uniform(-.28, .28)) if i else (0, 0)
        moss(mb, R, (x+u*sx, y+v*sy, z+sz*(.94-.55*(u*u+v*v))), min(sx, sy)*R.uniform(.16, .28), R.choice(SMUSCHIO), .36, .10)


def ring_reeds(mb, R, rx, ry, k, h=1.0, x=0, y=0):
    """Canne tutt'attorno a un pezzo, a gruppi."""
    pts = []
    for _ in range(k):
        a = R.uniform(0, 6.28); q = R.uniform(.9, 1.25); pts.append((x+rx*q*math.cos(a), y+ry*q*math.sin(a)))
    reeds(mb, R, pts, h)


def lashed_post(mb, R, x, y, z0, z1, r=.09, lean=.04):
    with tint(mb, BOAT2): log(mb, R, (x+R.gauss(0, lean), y, z0), (x, y, z1), r*1.1, r*.9, wob=.18)
    wrap(mb, x, y, z1-.22, r*1.15, 3)


def marsh_crag(R):
    """Grande masso muschiato a gradoni, con la croce di travi legata sul fianco (tav. 82)."""
    mb = MB()
    rock(mb, R, -.25, .05, -.45, 2.4, 2.0, 2.7, 5)
    rock(mb, R, .95, .25, -.40, 1.6, 1.5, 1.8, 3)
    rock(mb, R, -1.45, -.15, -.35, 1.2, 1.3, 1.15, 2)
    rock(mb, R, .65, -.75, -.30, 1.1, .9, .85, 2)
    rock(mb, R, 1.75, -.20, -.35, .8, .8, .65, 1)
    with tint(mb, BOAT2):
        log(mb, R, (.18, -1.06, .25), (.34, -.92, 1.95), .085, .07, wob=.12)
        log(mb, R, (-.35, -1.10, 1.30), (.98, -.98, 1.42), .075, .065, wob=.10)
        plank(mb, R, (.62, -1.02, .70), (.80, .07, .17), tilt3(0, .12, .06))
    wrap(mb, .29, -.97, 1.36, .12, 4); wrap(mb, .21, -1.04, .55, .11, 3)
    for x, y, z in ((-.9, -.6, 1.55), (.2, .1, 2.12), (1.3, .2, 1.28)): tufts_at(mb, R, x-.2, x+.2, y-.2, y+.2, z, 3)
    ring_reeds(mb, R, 1.9, 1.3, 16, 1.15)
    return mb, [((-1.45, -.95, -.4), (.95, 1.0, 2.1)), ((.55, -.55, -.4), (1.85, 1.05, 1.3)), ((-2.0, -.75, -.4), (-1.0, .5, .75))]


def marsh_step_slabs(R):
    """Lastre di pietra per il guado, cinque in curva lungo Y, piano a 0,18 m (tav. 82)."""
    mb = MB(); boxes = []
    for i in range(5):
        y = -1.8+i*.9; x = .28*math.sin(i*.9); w, d, rz = R.uniform(.82, 1.02), R.uniform(.60, .72), R.uniform(-12, 12)
        worn(mb, R, (x, y, .18), (w, d, .55), rz, (R.uniform(-2, 2), R.uniform(-2, 2)), col=R.choice(GNEISS))
        for _ in range(L3(3, 2, 1)): moss(mb, R, (x+R.choice((-1, 1))*w*R.uniform(.30, .44), y+R.uniform(-.25, .25), .17), R.uniform(.07, .12), R.choice(SMUSCHIO), .30, .08)
        boxes.append(((x-w/2+.04, y-d/2, -.3), (x+w/2-.04, y+d/2, .18)))
    ring_reeds(mb, R, .85, 2.1, 7, .85)
    return mb, boxes


def marsh_peat_bank(R):
    """Fronte di torba tagliata a gradini, con radici e zolla erbosa in cima (tav. 82)."""
    mb = MB(); boxes = []
    for i, (h, y0) in enumerate(((.38, -1.0), (.76, -.62), (1.14, -.24), (1.62, .14))):
        x = -1.3
        while x < 1.28:
            w = min(R.uniform(.42, .80), 1.32-x)
            worn(mb, R, (x+w/2, y0+.30+R.uniform(-.03, .03), h+R.uniform(-.02, .02)), (w+.02, .62, h+.35), R.uniform(-3, 3), rough=.05, col=R.choice(('#4E3A2C', '#5A4332', '#432F24', '#604835')))
            x += w
        boxes.append(((-1.3, y0, -.3), (1.3, y0+.6 if h < 1.6 else 1.0, h)))
    worn(mb, R, (0, .72, 1.62), (2.6, .62, 1.95), rough=.05, col='#4E3A2C')
    for x in (-.95, -.15, .55, 1.05):
        P_ = [(x, .30, 1.66), (x+R.uniform(-.12, .12), .10, 1.45), (x+R.uniform(-.2, .2), -.27, 1.12), (x+R.uniform(-.25, .25), -.66, .74), (x+R.uniform(-.3, .3), -1.05, .30), (x+R.uniform(-.35, .35), -1.2, -.05)]
        limb(mb, R, P_, lambda t: lerp(.065, .016, t), '#8A6E50', 6, .18, .16, 1.1, x*3)
    for _ in range(L3(14, 9, 4)): moss(mb, R, (R.uniform(-1.2, 1.2), R.uniform(.05, .95), 1.62), R.uniform(.14, .28), R.choice(SMUSCHIO), .36, .14)
    tufts_at(mb, R, -1.25, 1.25, .05, 1.0, 1.66, 26)
    ring_reeds(mb, R, 1.6, 1.25, 9, .95)
    return mb, boxes


def marsh_menhir(R):
    """Pietra eretta inclinata, con la fascia di corda e il muschio (tav. 82)."""
    mb = MB()
    with put(mb, 0, 0, -.45, 0, -4, 13):
        with tint(mb, '#6B6F6C'): boulder(mb, R, (0, 0, 0), (1.05, .62, 2.95), rough=.14)
        for z, r in ((1.05, 1.0), (1.16, .99)):
            cord(mb, [Vector((math.cos(a)*.55*r, math.sin(a)*.34*r, z+.03*math.sin(a*2))) for a in (6.2832*j/L3(24, 12, 7) for j in range(L3(25, 13, 8)))], .032)
        for k in range(4): moss(mb, R, (-.2+k*.13, R.uniform(-.1, .1), 2.74-abs(k-1.5)*.09), .24, R.choice(SMUSCHIO), .5, .2)
        for _ in range(L3(5, 3, 1)): a = R.uniform(0, 6.28); moss(mb, R, (.44*math.cos(a), .25*math.sin(a), R.uniform(.5, 2.2)), R.uniform(.07, .13), R.choice(SMUSCHIO), .4)
    rock(mb, R, -.55, -.25, -.2, .55, .5, .45, 1); rock(mb, R, .62, .22, -.2, .45, .4, .35, 1)
    ring_reeds(mb, R, .85, .65, 11, 1.1)
    return mb, [((-.45, -.35, -.3), (.75, .35, 2.2))]


def marsh_stump_hollow(R):
    """Ceppo cavo e spaccato con radici a fior d'acqua e muschio sull'orlo (tav. 83)."""
    mb = MB(); n = 13
    for i in range(n):
        a = 6.2832*i/n; h = R.uniform(.75, 1.35) if i not in (8, 9) else R.uniform(.22, .38); r = .56
        limb(mb, R, [(r*1.22*math.cos(a), r*1.22*math.sin(a), -.35), (r*math.cos(a), r*math.sin(a), h*.35), (r*.92*math.cos(a+.03), r*.92*math.sin(a+.03), h)], lambda t: lerp(.20, .10, t), '#A78C68', 8, .20, .20, .5, i)
        if R.random() < .55: moss(mb, R, (r*.9*math.cos(a), r*.9*math.sin(a), h+.02), R.uniform(.09, .15), R.choice(SMUSCHIO), .42, .12)
    with tint(mb, '#6A543A'): log(mb, R, (0, 0, -.4), (0, 0, .18), .52, .50, wob=.05)
    for i in range(7):
        a = 6.2832*i/7+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); l = R.uniform(1.1, 1.75)
        limb(mb, R, [d*.5+Vector((0, 0, .42)), d*.85+Vector((0, 0, .14)), d*l+Vector((0, 0, -.02)), d*(l+.3)+Vector((0, 0, -.35))], lambda t: lerp(.17, .04, t), '#93795A', 7, .16, .18, .7, i*2.1)
        if i % 2 == 0: moss(mb, R, d*.82+Vector((0, 0, .26)), R.uniform(.12, .2), R.choice(SMUSCHIO))
    ring_reeds(mb, R, 1.25, 1.25, 10, .9)
    return mb, [((-.65, -.65, -.3), (.65, .65, 1.0))]


def marsh_log_bridge(R):
    """Tronco caduto spianato e tavolato per il passaggio, 4,6 m lungo Y, piano a 0,55 m (tav. 83)."""
    mb = MB()
    bark_log(mb, R, (0, -2.5, .10), (0, 2.5, .14), .43, .36, top=.55, col='#56462F', stubs=0)
    y = -1.9
    while y < 1.9:
        plank(mb, R, (R.uniform(-.02, .02), y+.19, .50), (1.02, .34, .08), tilt3(0, R.uniform(-.015, .015), R.uniform(-.05, .05))); y += .40
    for i in range(6):
        y = R.uniform(-2.2, 2.2); s_ = R.choice((-1, 1)); limb(mb, R, [(s_*.28, y, .10), (s_*.62, y+R.uniform(-.2, .2), .02), (s_*.85, y+R.uniform(-.35, .35), -.40)], lambda t: lerp(.09, .025, t), '#4E402E', 6, .2, .16, .6, i)
    for y in (-2.0, -.7, .8, 2.1):
        for s_ in (-1, 1): moss(mb, R, (s_*.36, y+R.uniform(-.3, .3), .30), R.uniform(.14, .24), R.choice(SMUSCHIO), .40, .18)
    for y in (-1.35, 1.35): cord(mb, [Vector((.47*math.cos(a), y, .12+.47*math.sin(a))) for a in (6.2832*j/L3(20, 10, 6) for j in range(L3(21, 11, 7)))], .033)
    ring_reeds(mb, R, .95, 2.3, 9, .9)
    return mb, [((-.52, -2.45, -.3), (.52, 2.45, .55))]


def marsh_snag(R):
    """Albero morto sbiancato, rami contorti e barbe di lichene (tav. 83)."""
    mb = MB(); BONE = '#B9AF9C'
    Q = limb(mb, R, [(0, 0, -.6), (.14, .02, .7), (-.18, -.05, 1.8), (.10, .08, 2.9), (.34, .02, 3.8), (.16, -.04, 4.6)], lambda t: lerp(.34, .07, t**.8), BONE, 13, .18, .24, 1.7, 7)
    for i in range(7):
        a = 6.2832*i/7+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); limb(mb, R, [d*.12+Vector((0, 0, .45)), d*.48+Vector((0, 0, .10)), d*R.uniform(.75, 1.1)+Vector((0, 0, -.25))], lambda t: lerp(.14, .03, t), '#8E8474', 7, .18, .2, .8, i)
    tips = []
    for q in range(6):
        p = Q[round(lerp(.32, .94, q/5)*(len(Q)-1))]; a = q*2.3+R.uniform(-.4, .4); d = Vector((math.cos(a), math.sin(a), R.uniform(.25, .75))).normalized(); l = R.uniform(1.0, 1.9)*(1.15-.08*q); s_ = Vector((-d.y, d.x, 0))*R.uniform(-.4, .4)
        B_ = limb(mb, R, [p, p+d*l*.35+s_+Vector((0, 0, -.05)), p+d*l*.68-s_*.6, p+d*l+Vector((0, 0, R.uniform(-.1, .35)))], lambda t: lerp(.11, .012, t**.8), BONE, 7, .18, .2, 1.2, q*1.9); tips.append(B_)
        for w in range(L3(3, 2, 1)):
            p2 = B_[round(R.uniform(.35, .85)*(len(B_)-1))]; d2 = Vector((R.gauss(0, 1), R.gauss(0, 1), R.uniform(.1, 1.1))).normalized(); l2 = R.uniform(.35, .8)
            limb(mb, R, [p2, p2+d2*l2*.5+Vector((R.gauss(0, .08), R.gauss(0, .08), 0)), p2+d2*l2], lambda t: lerp(.035, .006, t), BONE, 5, .2, .1, .5, w)
    if C.lod < 2:
        for B_ in tips:
            for t in (.45, .7, .92):
                p = B_[round(t*(len(B_)-1))]
                for _ in range(L3(11, 5, 0)): lam(mb, p+Vector((R.gauss(0, .06), R.gauss(0, .06), -.02)), Vector((R.gauss(0, .10), R.gauss(0, .10), -1)), R.uniform(.22, .65), .014, hx('#8E9A78'), R.uniform(.65, 1.0))
    ring_reeds(mb, R, .9, .9, 10, .95)
    return mb, [((-.35, -.35, -.3), (.45, .35, 3.0))]


def marsh_loosestrife(R):
    """Cespo di salcerella: spighe viola sopra le foglie a lancia (tav. 84)."""
    mb = MB(); leaf = [hx(c) for c in ('#6C8246', '#7F9150', '#566E3C')]; flower = [hx(c) for c in ('#9A4FA8', '#B265BC', '#833C94')]
    for k in range(L3(17, 12, 7)):
        a = 6.28*k/17*2.4; q = .42*math.sqrt(R.random()); p = Vector((q*math.cos(a), q*math.sin(a), -.08)); h = R.uniform(.75, 1.35); lean = Vector((p.x*.55+R.gauss(0, .06), p.y*.55+R.gauss(0, .06), 1)).normalized()
        top = p+lean*h; cord(mb, [p, p.lerp(top, .5), top], .010, '#5C6B38')
        for i in range(L3(10, 5, 2)):
            t = R.uniform(.12, .62); b = R.uniform(0, 6.28); lam(mb, p.lerp(top, t), Vector((math.cos(b), math.sin(b), .55)), R.uniform(.14, .24)*L3(1, 1.3, 2), .024*L3(1, 1.6, 3), R.choice(leaf))
        for i in range(L3(30, 12, 5)):
            t = R.random(); b = R.uniform(0, 6.28); lam(mb, p.lerp(top, .64+.40*t), Vector((math.cos(b), math.sin(b), .35)), lerp(.085, .03, t)*L3(1, 1.4, 2), lerp(.030, .012, t)*L3(1, 1.6, 3), R.choice(flower), 1.1)
    for _ in range(L3(12, 7, 3)):
        a, q = R.uniform(0, 6.28), R.uniform(.1, .55); tufts(mb, R, [(q*math.cos(a), q*math.sin(a))], 1.1)
    with tint(mb, '#3E3428'): boulder(mb, R, (0, 0, -.22), (.95, .9, .26), rough=.25)
    return mb, []


def marsh_fungus_log(R):
    """Tronco marcio coricato, con famiglie di funghi arancio (tav. 84)."""
    mb = MB()
    bark_log(mb, R, (-1.15, .05, .16), (1.15, -.08, .22), .27, .23, col='#5A4734')
    cap = [(.004, .075, 1.15), (.06, .068, 1.1), (.115, .035, 1.0), (.135, .0, .95), (.09, -.012, .6), (.004, -.015, .5)]
    for x0, y0, k in ((-.75, -.18, 6), (.20, -.20, 4), (.72, .02, 5), (-.15, .12, 3)):
        for i in range(k):
            x, y = x0+R.gauss(0, .11), y0+R.gauss(0, .05); z = .40+R.uniform(-.06, .06); s = R.uniform(.55, 1.15)
            cord(mb, [Vector((x, y*.4, .30)), Vector((x, y, z))], .016*s, '#D8C49A')
            with put(mb, x, y, z, 0, R.uniform(-14, 14), R.uniform(-14, 14), s), tint(mb, R.choice(('#D9822E', '#C96A24', '#E59A3C'))):
                lathe(mb, cap, CLEAN, n=L3(12, 8, 5), tint=1.05)
    for x in (-.9, -.3, .45, .95): moss(mb, R, (x, R.uniform(-.1, .14), .43), R.uniform(.09, .17), R.choice(SMUSCHIO), .35, .08)
    ring_reeds(mb, R, 1.35, .55, 6, .6)
    return mb, [((-1.15, -.3, -.2), (1.15, .25, .45))]


def marsh_weir(R):
    """Chiusa di rami intrecciati su pali, 3 m lungo X (tav. 85)."""
    mb = MB()
    xs = [-1.5+i*.375 for i in range(9)]
    for i, x in enumerate(xs): lashed_post(mb, R, x, .06*math.sin(i*1.3), -.9, R.uniform(.62, .95) if i not in (3, 4, 5) else R.uniform(.34, .46), .055, .02)
    for j, z in enumerate((-.10, .03, .15, .27, .38)):
        P_ = [(x+R.uniform(-.03, .03), (.085 if (i+j) % 2 else -.085), z+R.uniform(-.025, .025)) for i, x in enumerate(xs)]
        limb(mb, R, P_, lambda t: .036, R.choice(('#6E5A3E', '#5C4A34', '#7A6645')), 5, .3, .1, .4, j)
    for _ in range(12):
        x = R.uniform(-1.6, 1.6); s_ = R.choice((-1, 1)); limb(mb, R, [(x, s_*.10, R.uniform(-.1, .3)), (x+R.uniform(-.4, .4), s_*R.uniform(.25, .55), R.uniform(-.2, .35))], lambda t: lerp(.028, .008, t), '#5C4A34', 5, .3, .1, .4, x)
    for s_ in (-1, 1): rock(mb, R, s_*1.75, 0, -.35, .9, .8, .75, 2)
    ring_reeds(mb, R, 1.9, .55, 12, 1.0)
    return mb, [((-1.55, -.14, -.4), (1.55, .14, .42))]


def marsh_arch_ruin(R):
    """Arco di pietra in rovina che esce dall'acqua, conci muschiati e cresta sbrecciata (tav. 86). Luce 2,2 m lungo X."""
    mb = MB(); spring, rin, dep = 1.35, 1.10, .72; tone = ('#A2A892', '#939C86', '#ACA993', '#8C978A')
    for s_, tops in ((-1, (3.45, 3.05, 2.35)), (1, (2.75, 2.05, 1.45))):
        for k, top in enumerate(tops):
            x0 = rin+k*.56; z = -.6
            while z < top:
                h = R.uniform(.30, .40); w = .56+R.uniform(-.03, .06)
                if k or z < spring:
                    worn(mb, R, (s_*(x0+w/2+(.28 if (int(z*3) % 2 and k < 2) else 0)*.25), R.uniform(-.03, .03), min(z+h, top+.1)), (w, dep-.04*k+R.uniform(-.05, .05), h-.012), R.uniform(-2.5, 2.5), col=R.choice(tone))
                z += h
    n = 11
    for i in range(n):
        a = math.radians(180*(i+.5)/n); r = rin+.46
        worn(mb, R, (r*math.cos(a), R.uniform(-.02, .02), spring+r*math.sin(a)), (.40, dep+.06, .46), 0, (0, 90-math.degrees(a)), rough=.02, col=R.choice(tone))
    for x, top in ((-1.35, 3.0), (-.80, 3.0), (-.20, 3.05), (.45, 2.98)):
        z = spring+math.sqrt(max(0, (rin+.46)**2-x*x))
        while z < top:
            h = R.uniform(.26, .34); worn(mb, R, (x+R.uniform(-.05, .05), R.uniform(-.03, .03), z+h), (R.uniform(.46, .66), dep-.12, h-.012), R.uniform(-3, 3), col=R.choice(tone)); z += h
    for x, y, z, w in ((-1.7, -.9, .10, .62), (1.55, -.85, .06, .5), (2.45, .5, .14, .55), (-.75, .95, .0, .45)):
        worn(mb, R, (x, y, z+.22), (w, w*.7, .5), R.uniform(0, 90), (R.uniform(-22, 22), R.uniform(-22, 22)), col=R.choice(tone))
    for x, z in ((-2.45, 2.4), (-1.9, 3.08), (-1.4, 3.42), (-.55, 3.1), (.25, 3.02), (1.35, 2.75), (1.95, 2.08), (2.5, 1.47)):
        moss(mb, R, (x, R.uniform(-.2, .2), z), R.uniform(.18, .30), R.choice(SMUSCHIO), .36, .16)
    for x in (-2.3, -1.7, -1.15, -.3, .5, 1.65, 2.25):
        moss(mb, R, (x, -dep/2-.01, R.uniform(.05, .5) if abs(x) > 1.2 else R.uniform(2.55, 2.85)), R.uniform(.14, .24), R.choice(SMUSCHIO), .5, .3)
    tufts_at(mb, R, -2.4, -1.4, -.25, .25, 3.05, 6); tufts_at(mb, R, 1.4, 2.4, -.25, .25, 1.45, 4)
    ring_reeds(mb, R, 2.9, 1.0, 18, 1.2)
    return mb, [((-2.85, -.38, -.6), (-rin, .38, 2.9)), ((rin, -.38, -.6), (2.85, .38, 2.0)), ((-rin, -.38, 2.40), (rin, .38, 3.0))]


def marsh_sunk_roof(R):
    """Tetto di canne di una casa sprofondata, sfondato su una falda, con le travi a vista (tav. 86)."""
    mb = MB(); X, Y, zE, zR = 2.1, 1.55, .10, 1.95
    with put(mb, 0, 0, -.12, 0, 0, 7):
        thatch_gable(mb, R, -X, .35, Y, zE, zR, .12)
        with tint(mb, BOAT2):
            log(mb, R, (.2, 0, zR-.02), (X, 0, zR-.20), .085, .07, wob=.14)
            for x in (.75, 1.35, 1.95):
                for s_ in (-1, 1): log(mb, R, (x, s_*Y, zE-.15), (x+R.uniform(-.08, .08), 0, zR-.12-(x-.2)*.09), .062, .05, wob=.14)
            for k in range(4):
                t = .2+.2*k; log(mb, R, (.3, -Y*(1-t), lerp(zE, zR, t)-.02), (R.uniform(1.2, 2.0), -Y*(1-t), lerp(zE, zR, t)-.08), .032, wob=.16)
            for y, z in ((-Y+.28, .42), (-.45, 1.25), (.45, 1.25), (Y-.28, .42)): log(mb, R, (-X+.02, y, -.5), (-X+.02, y, z), .07, .065, wob=.08)
        with tint(mb, '#A89878'):
            for i in range(7):
                y = -1.02+i*.34; h = (1-abs(y)/Y)*(zR-zE); plank(mb, R, (-X+.06, y, (h+zE-.45)/2), (.07, .32, h+.45), tilt3(0, 0, R.uniform(-.03, .03)))
        with tint(mb, '#241B14'): quad(mb, [(-X+.015, -.24, .30), (-X+.015, .24, .30), (-X+.015, .24, .92), (-X+.015, -.24, .92)], CLEAN)
        with tint(mb, BOAT2):
            for y in (-.28, .28): plank(mb, R, (-X-.0, y, .61), (.07, .09, .72))
            plank(mb, R, (-X-.0, 0, .98), (.08, .68, .09))
    for x, y, z in ((-1.5, -.6, 1.05), (-.6, .7, .95), (-1.2, .05, 1.92)): moss(mb, R, (x, y, z), R.uniform(.20, .30), R.choice(SMUSCHIO), .25, .1)
    ring_reeds(mb, R, 2.35, 1.75, 18, 1.1)
    return mb, [((-X, -Y+.2, -.5), (.4, Y-.2, 1.3))]


def marsh_hull_ribs(R):
    """Scheletro di barca arenata: chiglia, ordinate e resti del fasciame (tav. 86). Lungo X, 4,6 m."""
    mb = MB(); L, W = 2.3, .92; half = lambda x: W*max(0, 1-abs(x/L)**2.2)**.6
    with put(mb, 0, 0, -.12, 0, 13, 3):
        with tint(mb, BOAT2):
            limb(mb, R, [(-L-.15, 0, .72), (-L*.86, 0, .14), (-L*.4, 0, -.02), (L*.4, 0, -.02), (L*.86, 0, .16), (L+.18, 0, .92)], lambda t: .10, '#5A4A38', 7, .3, .08, .2, 2)
        for i in range(11):
            x = -L*.86+i*L*.172; h = half(x)
            for s_ in (-1, 1):
                broke = (i, s_) in ((3, 1), (7, -1), (8, 1))
                P_ = [(x, 0, .02), (x, s_*h*.62, .09), (x, s_*h*.97, .36), (x, s_*h*1.04, .70)]
                limb(mb, R, P_[:3] if broke else P_, lambda t: lerp(.062, .040, t), '#4F4032', 6, .2, .12, .3, i+s_)
        for z, q, sides in ((.71, 1.05, (-1, 1)), (.45, 1.00, (-1,)), (.20, .84, (-1, 1))):
            for s_ in sides:
                a, b = (-L*.98, L*.98) if z > .6 else (-L*.9, R.uniform(.1, 1.5))
                P_ = [(x, s_*half(x)*q, z+.14*abs(x/L)**3+R.uniform(-.015, .015)) for x in (lerp(a, b, k/8) for k in range(9))]
                limb(mb, R, P_, lambda t: .048, '#625040', 5, .3, .08, .2, z*7+s_)
        with tint(mb, BOAT2):
            for x in (-.85, .75): plank(mb, R, (x, 0, .55), (.22, half(x)*1.9, .06), tilt3(.03, 0, R.uniform(-.06, .06)))
        for x, s_ in ((-1.5, 1), (.9, -1)): moss(mb, R, (x, s_*half(x), .72), .13, R.choice(SMUSCHIO), .4, .1)
    ring_reeds(mb, R, 2.55, 1.15, 14, 1.0)
    return mb, [((-L, -W, -.35), (L, W, .55))]


def marsh_old_posts(R):
    """Resti di un pontile: pali spezzati, una traversa di sbieco e la corda che pende (tav. 86)."""
    mb = MB()
    spots = ((-1.5, .0, 1.65), (-.85, .18, 1.25), (.55, -.05, 1.45), (1.05, .15, 1.05), (.15, .55, .55), (-.25, -.5, .40))
    for x, y, h in spots:
        with tint(mb, BOAT2): log(mb, R, (x+R.gauss(0, .08), y, -1.2), (x, y, h), .105, .080, wob=.24, ends=(1, 0))
        for k in range(L3(3, 2, 1)):
            a = R.uniform(0, 6.28); limb(mb, R, [(x+.04*math.cos(a), y+.04*math.sin(a), h-.04), (x+.055*math.cos(a), y+.055*math.sin(a), h+R.uniform(.12, .30))], lambda t: lerp(.040, .004, t), '#7A6854', 5, .2, .2, .2, k)
    with tint(mb, BOAT2):
        log(mb, R, (-1.55, -.06, 1.20), (-.75, .12, .98), .055, wob=.12)
        log(mb, R, (.5, -.14, .95), (1.95, -.20, -.05), .065, wob=.12)
    wrap(mb, -1.5, 0, 1.18, .12, 4); wrap(mb, .55, -.05, .95, .12, 4)
    cord(mb, sag((-1.5, -.06, 1.35), (-.85, .16, 1.1), .42), .022)
    for x, y in ((-1.5, 0), (.55, -.05), (.15, .55)): moss(mb, R, (x, y-.07, .10), .14, R.choice(SMUSCHIO), .5, .2)
    ring_reeds(mb, R, 1.75, .8, 11, 1.0)
    return mb, [((x-.11, y-.11, -.5), (x+.11, y+.11, h)) for x, y, h in spots[:4]]


def marsh_sluice(R):
    """Vecchio portello di chiusa: due montanti, traverse, tavole marce e puntoni (tav. 86)."""
    mb = MB()
    for x in (-.85, .85):
        lashed_post(mb, R, x, 0, -.8, 1.75, .11, .01)
        with tint(mb, BOAT2): log(mb, R, (x, .95, -.3), (x, .05, 1.05), .075, .065, wob=.1)
    with tint(mb, BOAT2):
        for z in (1.58, 1.20): plank(mb, R, (0, -.02, z), (2.0, .13, .15), tilt3(0, R.uniform(-.03, .03), 0))
        x = -.72
        while x < .72:
            h = R.uniform(.55, .95) if abs(x) > .1 else .42
            plank(mb, R, (x+.11, .03, h/2-.20), (.20, .07, h+.40), tilt3(0, R.uniform(-.04, .04), R.uniform(-.03, .03))); x += .23
        plank(mb, R, (.05, -.12, .42), (1.75, .08, .15), tilt3(0, .16, 0))
        for x in (-.3, .3): log(mb, R, (x, -.02, 1.15), (x, -.02, 1.62), .04, wob=.08)
    for x in (-.85, .85): moss(mb, R, (x, -.1, .05), .15, R.choice(SMUSCHIO), .5, .2); moss(mb, R, (x, 0, 1.76), .11, R.choice(SMUSCHIO), .4)
    ring_reeds(mb, R, 1.35, .9, 10, 1.0)
    return mb, [((-.98, -.12, -.5), (.98, .10, .9)), ((-.98, -.12, .9), (-.72, .10, 1.75)), ((.72, -.12, .9), (.98, .10, 1.75))]


def marsh_reed_mat(R):
    """Stuoia di canne intrecciate stesa sul fango, 2,6 x 2 m (tav. 87)."""
    mb = MB()
    with tint(mb, '#3B2F22'): boulder(mb, R, (0, 0, -.16), (3.0, 2.4, .22), rough=.22)
    nx, ny = 15, 11
    for j in range(ny):
        y = -.95+1.9*j/(ny-1)
        P_ = [Vector((-1.3+2.6*i/(nx-1)+(R.uniform(-.06, .06) if i in (0, nx-1) else 0), y+R.uniform(-.015, .015), .055+(.022 if (i+j) % 2 else -.004))) for i in range(nx)]
        cord(mb, P_, .042, R.choice(('#B8975A', '#A8884E', '#C4A566')))
    for i in range(nx):
        x = -1.22+2.44*i/(nx-1)
        cord(mb, [Vector((x+R.uniform(-.015, .015), -1.0+2.0*j/10, .052+(-.004 if (i+j) % 2 else .022))) for j in range(11)], .030, R.choice(('#9C7C44', '#8E7240')))
    for x, y in ((-1.3, -1.0), (1.3, -1.0), (-1.3, 1.0), (1.3, 1.0)): lashed_post(mb, R, x, y, -.3, .28, .05, .01)
    ring_reeds(mb, R, 1.55, 1.25, 7, .7)
    return mb, [((-1.3, -1.0, -.3), (1.3, 1.0, .08))]


def marsh_wattle(R):
    """Argine basso di paletti e vimini, 3 m lungo X (tav. 87)."""
    mb = MB()
    xs = [-1.5+i*.25 for i in range(13)]
    for x in xs: lashed_post(mb, R, x, 0, -.4, R.uniform(.46, .60), .030, .006)
    for j, z in enumerate((.04, .13, .22, .31, .39)):
        limb(mb, R, [(x, (.050 if (i+j) % 2 else -.050), z+R.uniform(-.012, .012)) for i, x in enumerate(xs)], lambda t: .026, R.choice(('#8C7248', '#75603E', '#9A8052')), 5, .25, .08, .3, j)
    with tint(mb, '#3F3224'):
        for x in (-1.0, 0, 1.0): boulder(mb, R, (x, .24, -.2), (1.25, .5, .38), rough=.24)
    tufts_at(mb, R, -1.45, 1.45, .12, .38, .10, 14)
    ring_reeds(mb, R, 1.65, .4, 5, .7)
    return mb, [((-1.53, -.08, -.3), (1.53, .08, .55))]


def marsh_path_litter(R):
    """Materiale lasciato sul sentiero: tronchetti legati, fascine, assi, un rotolo di corda (tav. 87)."""
    mb = MB()
    for y, z in ((0, .10), (.21, .10), (.105, .28)):
        with tint(mb, '#7A6248'): log(mb, R, (-1.25, y, z), (-.45, y+R.uniform(-.04, .04), z), .105, .10, wob=.1)
    cord(mb, [Vector((-.85, .105+.24*math.cos(a), .17+.22*math.sin(a))) for a in (6.2832*j/L3(18, 9, 6) for j in range(L3(19, 10, 7)))], .028)
    for i in range(L3(34, 18, 8)):
        y, z = R.gauss(0, .06), R.uniform(.03, .17); limb(mb, R, [(.05, y-.45, z), (.55+R.uniform(-.1, .1), y-.45+R.uniform(-.05, .05), z+R.uniform(-.02, .02))], lambda t: .014, R.choice(('#B8975A', '#C4A566', '#9C7C44')), 4, .5, .05, .1, i)
    wrap(mb, .30, -.45, .10, .13, 3)
    with tint(mb, '#8A6E50'):
        for i in range(4): plank(mb, R, (.55+R.uniform(-.05, .05), .35+i*.02, .04+i*.065), (1.15, .19, .055), tilt3(0, 0, R.uniform(-.16, .16)))
    for k in range(3):
        cord(mb, [Vector((-.55+(.24-k*.05)*math.cos(a), -.55+(.24-k*.05)*math.sin(a), .035+k*.045)) for a in (6.2832*j/L3(20, 10, 6) for j in range(L3(21, 11, 7)))], .030)
    tufts(mb, R, [(-1.35, -.3), (1.25, -.15), (.1, .7)], 1.0)
    return mb, [((-1.3, -.1, -.1), (-.4, .32, .38))]


SCENERY = {f.__name__: f for f in (marsh_crag, marsh_step_slabs, marsh_peat_bank, marsh_menhir, marsh_stump_hollow, marsh_log_bridge,
                                   marsh_snag, marsh_loosestrife, marsh_fungus_log, marsh_weir, marsh_arch_ruin, marsh_sunk_roof,
                                   marsh_hull_ribs, marsh_old_posts, marsh_sluice, marsh_reed_mat, marsh_wattle, marsh_path_litter)}
