# ---------- The Floe: insegne, campane e confini (tavola concept 183): albero delle campane, tre tumuli segnavia, palo a forca, arco di zanna, cerchio dei venti, bandiera rossa
FL_NAVY, PALEW, ORANGE = '#1C2A52', ('#D8C8A8', '#CDBC9C', '#C4B08C'), '#C8502C'
def base_ice(mb, R, r, h=.14):
    """Zolla di lastre di ghiaccio con schegge e neve ai bordi."""
    n = max(5, int(r*11))
    for i in range(n):
        a = 6.2832*(i+R.uniform(-.2, .2))/n; rr = r*.66
        fl_block(mb, R, (math.cos(a)*rr, math.sin(a)*rr, h*.45), r*.62*R.uniform(.85, 1.15), r*.58*R.uniform(.85, 1.15), h*R.uniform(.8, 1.15), .9)
    fl_block(mb, R, (0, 0, h*.55), r*.9, r*.9, h, .95)
    shards(mb, R, 0, 0, r*.82, max(4, int(r*7)), r*.55); snow_pads(mb, R, 0, 0, r*.62, max(3, int(r*5)), r*.14)
def bell(mb, R, p, s, drop=.12, glow=False):
    """Campana di bronzo (o d'aurora) appesa a una corda."""
    p = Vector(p); top = p-Vector((0, 0, drop)); cord(mb, [p, top], .014, FL_NAVY)
    col = '#8A8470' if not glow else '#5A6A66'
    with tint(mb, col): lathe(mb, [(0, -s*1.02, .5), (s*.80, -s*1.06, .7), (s*.86, -s*.92, 1.2), (s*.68, -s*.72, 1.0), (s*.60, -s*.22, 1.05), (s*.34, -s*.02, 1.15), (0, 0, .9)], PLASTER, tuple(top), n=L3(18, 11, 7))
    if glow:
        with tint(mb, '#7FE0A8'): lathe(mb, [(s*.715, -s*.62, 1.3), (s*.66, -s*.38, 1.7)], PLASTER, tuple(top), n=L3(18, 11, 7))
    cord(mb, [top+Vector((0, 0, -s*.3)), top+Vector((0, 0, -s*1.18))], s*.07, '#3A342C')
    painted(mb, M_BONE, lambda: ball(mb, R, top+Vector((0, 0, -s*1.2)), s*.16, TUSK, n=8))
def chime(mb, R, p, n, l, sp=.09):
    """Ossa forate appese in fila."""
    p = Vector(p)
    for i in range(n):
        o = p+Vector(((i-(n-1)/2)*sp, R.uniform(-.02, .02), 0)); z = o.z-R.uniform(.06, .16); ll = l*R.uniform(.75, 1.1)
        cord(mb, [o, Vector((o.x, o.y, z))], .008, FL_NAVY)
        painted(mb, M_BONE, lambda: bone(mb, R, [(o.x, o.y, z), (o.x+R.uniform(-.01, .01), o.y, z-ll*.5), (o.x, o.y, z-ll)], (.036, .022, .036), TUSK, seg=4))
def fl_tassel(mb, R, p, l, col=FL_NAVY):
    p = Vector(p); cord(mb, [p, p-Vector((0, 0, l*.5))], .009, FL_NAVY)
    painted(mb, M_BONE, lambda: ball(mb, R, p-Vector((0, 0, l*.5)), l*.08, TUSK, n=8))
    if C.lod == 0:
        for i in range(110):
            t = R.random(); a = R.uniform(0, 6.28); rr = l*.10*(1-t*.5); q = p-Vector((0, 0, l*(.55+.3*t)))+Vector((math.cos(a)*rr, math.sin(a)*rr, 0))
            lam(mb, q, Vector((math.cos(a)*.35, math.sin(a)*.35, -1)), l*.20*(1-t*.3), l*.035, hx(col), R.uniform(.85, 1.3))
def fl_branch(mb, R, pts, r0, r1, col=None):
    woody(mb, R, pts, r0, r1, col or R.choice(PALEW), n=L3(11, 8, 6), groove=.16, tip=False)
def fl_stack(mb, R, z, specs):
    """Sassi piatti impilati: (larghezza, altezza) dal basso."""
    for w, h in specs:
        stone_(mb, R, (R.uniform(-.03, .03), R.uniform(-.03, .03), z+h*.5), (w, w*R.uniform(.72, .9), h), R.uniform(0, 180), R.choice(('#8A94A4', '#7C8898', '#98A0AC', '#6E7A8C'))); z += h*.90
    return z
def bind(mb, r, z0, z1, turns=3, col=FL_NAVY):
    for k in range(turns): cord(mb, [Vector((math.cos(a)*r, math.sin(a)*r, lerp(z0, z1, (.5+.5*math.sin(a+k*2.1))))) for a in (6.2832*i/20 for i in range(21))], .020, col)
def floe_bell_tree(R):
    """Albero delle campane, 3,4 m: tumulo di lastre su zolla di ghiaccio, tronco storto sbiancato con braccio, campana d'aurora e ossa."""
    mb = MB(); base_ice(mb, R, .95, .26)
    z = fl_stack(mb, R, .22, ((1.18, .26), (1.0, .22), (.92, .20), (.74, .20), (.66, .18)))
    bind(mb, .50, .34, .78); fl_tassel(mb, R, (-.20, -.50, .80), .46)
    trunk = [(0, 0, z-.25), (.10, 0, z+.35), (-.14, 0, z+1.0), (-.10, 0, z+1.55), (.06, 0, z+2.05), (.02, 0, z+2.28)]; fl_branch(mb, R, trunk, .14, .09)
    fl_branch(mb, R, [(-.02, 0, z+1.86), (.45, -.02, z+2.10), (1.0, -.03, z+2.30)], .085, .06)
    fl_branch(mb, R, [(-.12, 0, z+1.02), (-.46, 0, z+1.20), (-.66, 0, z+1.38)], .065, .045)
    for x, zz, L_ in ((-.30, z-.05, .30), (.36, z+.02, .34)): fl_branch(mb, R, [(x*.4, .05, z-.3), (x, .08, zz), (x*1.55, .10, zz+L_*.6)], .055, .034)
    for p, ax in (((-.12, 0, z+1.04), (0, 0, 1)), ((.04, 0, z+1.90), (0, 0, 1)), ((.48, -.02, z+2.11), (1, 0, .4))): fl_lash(mb, p, ax, .155 if p[0] < .3 else .10, 7, .020)
    bell(mb, R, (.46, -.03, z+2.05), .19, .10, glow=True); chime(mb, R, (.82, -.04, z+2.18), 3, .42, .10)
    cord(mb, [Vector((.95, -.04, z+2.22)), Vector((.95, -.04, z+1.30))], .010, FL_NAVY); painted(mb, M_BONE, lambda: (ball(mb, R, (.95, -.04, z+1.24), .075, TUSK, n=9), ball(mb, R, (.95, -.04, z+1.13), .055, TUSK, n=8)))
    cord(mb, sag((-.62, 0, z+1.34), (-.12, -.12, z+1.02), .22), .016, FL_NAVY); fl_tassel(mb, R, (-.62, -.03, z+1.32), .52)
    ice_block(mb, R, Vector((-.20, -.02, z+1.88)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((-.5, 0, 1)).normalized(), .12, .08, .42, 1.0)
    return mb, [((-.9, -.9, 0), (.9, .9, 1.5), 'rot', 0)]
def cairn_(R, top):
    mb = MB(); base_ice(mb, R, .62, .18)
    wide = ((.90, .20), (.74, .18), (.64, .16), (.52, .15), (.42, .14))
    z = fl_stack(mb, R, .15, wide if top == 'crystal' else wide[:3])
    for sg in (-1, 1): fl_branch(mb, R, [(sg*.20, .03, .40), (sg*.52, .02, .44), (sg*.68, .02, .58)], .040, .026)
    if top == 'crystal':
        stone_(mb, R, (0, 0, z+.10), (.24, .22, .50), 20, '#98A0AC'); ice_block(mb, R, Vector((0, 0, z+.50)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((.15, 0, 1)).normalized(), .14, .12, .42, 1.0)
        fl_branch(mb, R, [(-.10, 0, z+.34), (.22, 0, z+.42), (.52, 0, z+.50)], .045, .030); fl_lash(mb, (0, 0, z+.28), (0, 0, 1), .14, 5, .020); bell(mb, R, (.40, -.02, z+.34), .11, .10)
    elif top == 'menhir':
        fl_block(mb, R, (.10, 0, z+.36), .26, .20, .80, .9); stone_(mb, R, (.12, 0, z+.62), (.28, .22, .62), 14, '#A8B0BC')
        fl_branch(mb, R, [(.05, .10, z-.1), (-.30, .02, z+.35), (-.55, 0, z+.62), (-.74, 0, z+.82)], .058, .030); fl_branch(mb, R, [(-.45, 0, z+.52), (-.72, 0, z+.50)], .032, .022)
        fl_lash(mb, (-.36, .0, z+.40), (-1, 0, 1), .06, 4, .014); bell(mb, R, (-.46, -.03, z+.46), .13, .10); bind(mb, .36, .30, z-.05, 2)
    else:
        for sg, hh in ((-1, .70), (1, .88)):
            fl_branch(mb, R, [(0, 0, z-.1), (sg*.22, 0, z+.26), (sg*.48, 0, z+.42), (sg*.56, 0, z+hh)], .062, .022, '#C8B48C')
            fl_branch(mb, R, [(sg*.26, 0, z+.29), (sg*.26, 0, z+hh*.72)], .036, .016, '#C8B48C'); fl_branch(mb, R, [(sg*.50, 0, z+.48), (sg*.72, 0, z+.66)], .030, .014, '#C8B48C')
        bind(mb, .42, .26, z, 3); fl_tassel(mb, R, (.28, -.40, z-.05), .34)
        painted(mb, M_BONE, lambda: bone(mb, R, [(-.02, -.40, z-.08), (-.02, -.42, z-.18), (-.02, -.40, z-.28)], (.02, .07, .02), TUSK, seg=4, flat=.3))
    return mb, [((-.62, -.62, 0), (.62, .62, .9), 'rot', 0)]
def floe_waymark_crystal(R):
    """Tumulo segnavia con cristallo di ghiaccio in cima e campanella."""
    return cairn_(R, 'crystal')
def floe_waymark_menhir(R):
    """Tumulo segnavia con una pietra aguzza e il ramo con la campana."""
    return cairn_(R, 'menhir')
def floe_waymark_antler(R):
    """Tumulo basso con un palco di legno sbiancato e il fiocco blu."""
    return cairn_(R, 'antler')
def floe_bell_post(R):
    """Palo a forca, 2,6 m, con campana d'aurora e ossa sonanti."""
    mb = MB(); base_ice(mb, R, .55, .16)
    fl_branch(mb, R, [(.02, 0, .05), (-.10, 0, .70), (-.16, 0, 1.40), (-.02, 0, 2.05), (.04, 0, 2.30)], .105, .065)
    fl_branch(mb, R, [(-.12, 0, 1.92), (.28, 0, 2.14), (.70, 0, 2.26)], .065, .045); fl_branch(mb, R, [(-.12, 0, .90), (-.36, 0, 1.06)], .045, .030)
    for p, ax in (((.0, 0, .34), (0, 0, 1)), ((-.155, 0, 1.30), (0, 0, 1)), ((-.05, 0, 1.96), (0, 0, 1)), ((.40, 0, 2.18), (1, 0, .3))): fl_lash(mb, p, ax, .10, 6, .017)
    bell(mb, R, (.24, -.02, 2.10), .14, .09, glow=True); chime(mb, R, (.56, -.02, 2.20), 3, .34, .085); fl_tassel(mb, R, (.66, -.02, 1.70), .30)
    return mb, [((-.3, -.3, 0), (.3, .3, 1.6), 'rot', 0)]
def floe_tusk_chime(R):
    """Zanna ricurva e forca di legno unite da corde, con campanella e perla blu."""
    mb = MB(); base_ice(mb, R, .60, .15)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.18, 0, .05), (-.42, 0, .55), (-.48, 0, 1.20), (-.38, 0, 1.75), (-.16, 0, 2.12), (.06, 0, 2.20)], (.10, .095, .085, .062, .036, .008), TUSK, seg=4))
    fl_branch(mb, R, [(.20, 0, .05), (.42, 0, .80), (.52, 0, 1.45), (.50, 0, 1.70)], .075, .050); fl_branch(mb, R, [(-.40, 0, .55), (-.62, 0, .74)], .040, .028)
    for p, ax in (((-.47, 0, 1.30), (0, 0, 1)), ((.50, 0, 1.45), (0, 0, 1)), ((-.28, 0, .28), (-.4, 0, 1))): fl_lash(mb, p, ax, .092, 6, .017)
    for s_ in (.22, .34): cord(mb, sag((-.46, -.02, 1.38), (.51, -.02, 1.50), s_), .016, FL_NAVY)
    bell(mb, R, (.05, -.02, 1.16), .11, .10); cord(mb, [Vector((.56, -.02, 1.44)), Vector((.58, -.02, .72))], .010, FL_NAVY)
    with tint(mb, '#3A78C0'): lathe(mb, [(0, -.07, .8), (.052, -.035, 1.2), (.052, .035, 1.5), (0, .07, 1.1)], PLASTER, (.57, -.02, 1.05), n=L3(12, 8, 6))
    woody(mb, R, [(.49, -.02, .80), (.68, -.02, .80)], .026, .022, '#8A6A44', n=8, tip=False)
    return mb, [((-.5, -.25, 0), (.55, .25, 1.6), 'rot', 0)]
def floe_wind_hoop(R):
    """Cerchio dei venti, 2,2 m: due rami piegati ad arco con traversa, ossa sonanti, campane e tavoletta incisa."""
    mb = MB(); base_ice(mb, R, .66, .16)
    for sg in (-1, 1):
        fl_branch(mb, R, [(sg*.36, 0, .06), (sg*.62, 0, .66), (sg*.62, 0, 1.30), (sg*.40, 0, 1.82), (sg*.02, 0, 2.10), (-sg*.26, sg*.05, 2.26)], .068, .034)
        fl_lash(mb, (sg*.55, 0, 1.45), (0, 0, 1), .075, 6, .015); fl_lash(mb, (sg*.40, 0, .14), (0, 0, 1), .085, 4, .015)
    fl_branch(mb, R, [(-.70, -.03, 1.43), (0, -.04, 1.45), (.72, -.03, 1.44)], .040, .036)
    fl_lash(mb, (0, 0, 2.09), (0, 0, 1), .085, 6, .016); cord(mb, [Vector((0, -.04, 2.04)), Vector((0, -.05, 1.46))], .012, FL_NAVY)
    painted(mb, M_BONE, lambda: bone(mb, R, [(0, -.08, 1.56), (0, -.09, 1.38), (0, -.08, 1.22)], (.040, .028, .040), TUSK, seg=3))
    chime(mb, R, (-.24, -.06, 1.42), 3, .44, .13); bell(mb, R, (.24, -.05, 1.42), .11, .16, glow=True); bell(mb, R, (.24, -.05, 1.00), .08, .06, glow=True)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.50, -.08, 1.40), (.52, -.09, 1.20), (.54, -.08, 1.00)], (.085, .075, .085), TUSK, seg=5, flat=.25))
    if C.lod == 0:
        for k in range(4): cord(mb, [Vector((.47, -.106, 1.30-.07*k)), Vector((.57, -.106, 1.29-.07*k))], .008, '#6A5A48')
    return mb, [((-.7, -.25, 0), (.7, .25, 1.6), 'rot', 0)]
def floe_flag_marker(R):
    """Asta di ghiaccio e osso con bandiera rossa a due punte e campanella: segna i confini."""
    mb = MB(); base_ice(mb, R, .58, .15)
    ice_block(mb, R, Vector((0, 0, .78)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((-.04, 0, 1)).normalized(), .15, .13, 1.45, 1.0); ice_block(mb, R, Vector((0, .02, .78)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((-.04, 0, 1)).normalized(), .15, .10, 1.45, 1.0)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.03, 0, 1.45), (-.08, 0, 2.05), (-.12, 0, 2.62)], (.075, .042, .070), TUSK, seg=4))
    for zz, hw in ((2.42, .24), (1.82, .20)): painted(mb, M_BONE, lambda: bone(mb, R, [(-.11-hw, 0, zz), (-.09, -.02, zz), (-.11+hw, 0, zz)], (.052, .028, .052), TUSK, seg=3))
    for p in ((-.11, 0, 2.42), (-.09, 0, 1.82), (-.04, 0, 1.52)): fl_lash(mb, p, (0, 0, 1), .070, 5, .015)
    def flag(u, v):
        x = lerp(-.07, 1.05, u); notch = max(0, u-.72)/.28*(1-abs(v-.5)*2)*.26; x -= notch
        hh = lerp(.62, .40, u); zc = lerp(2.12, 2.02, u)+.05*math.sin(u*7.5)
        return Vector((x, .085*math.sin(u*9)*u, zc+(v-.5)*hh))
    pelt(mb, R, flag, ORANGE, k=7, h=.02)
    bell(mb, R, (-.29, -.02, 1.80), .10, .14); fl_tassel(mb, R, (.13, -.02, 1.78), .24)
    return mb, [((-.3, -.3, 0), (.3, .3, 1.6), 'rot', 0)]
FLOE_SIGNS = {n_: no_skirt(f_) for n_, f_ in (("floe_bell_tree", floe_bell_tree), ("floe_waymark_crystal", floe_waymark_crystal), ("floe_waymark_menhir", floe_waymark_menhir), ("floe_waymark_antler", floe_waymark_antler), ("floe_bell_post", floe_bell_post), ("floe_tusk_chime", floe_tusk_chime), ("floe_wind_hoop", floe_wind_hoop), ("floe_flag_marker", floe_flag_marker))}
