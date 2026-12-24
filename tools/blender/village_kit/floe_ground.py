# ---------- The Floe: cose del terreno e dei sentieri (tavola concept 177): schegge di ghiaccio, ciottoli brinati, fasci di legna e d'ossa, pelli rappezzate, staccionata con pelliccia, erba bianca
PEBBLE = ('#3A4258', '#4A546C', '#2E3446', '#5E6478')
def fl_chunk(mb, R, x, y, s):
    """Masso di ghiaccio sfaccettato con due punte e il cappello di neve."""
    ice_spike(mb, R, (x, y, -.08), s*1.5, s*.75, (R.uniform(-.2, .2), R.uniform(-.2, .2)), n=6, zr=(-.3, s*1.8))
    for sg in (-1, 1): ice_spike(mb, R, (x+sg*s*.6, y+R.uniform(-.3, .3)*s, -.08), s*R.uniform(.6, 1.0), s*.45, (sg*.35, R.uniform(-.2, .2)), n=5, zr=(-.3, s*1.2))
def floe_ice_chunks(R):
    """Blocchi di ghiaccio spaccati, 1,6 m, con schegge attorno."""
    mb = MB(); fl_chunk(mb, R, 0, 0, .55); fl_chunk(mb, R, .75, -.25, .32); fl_chunk(mb, R, -.65, -.35, .22)
    for i in range(L3(14, 7, 3)): a = R.uniform(0, 6.28); q = R.uniform(.7, 1.3); h = R.uniform(.06, .2); ice_spike(mb, R, (math.cos(a)*q, math.sin(a)*q*.8, -.03), h, h*.6, (R.uniform(-.8, .8), R.uniform(-.8, .8)), n=5, zr=(-.1, h))
    for i in range(L3(6, 3, 2)): a = R.uniform(0, 6.28); snow_heap(mb, R, math.cos(a)*.7, math.sin(a)*.55, R.uniform(.25, .5), R.uniform(.18, .32), R.uniform(.05, .12), R.uniform(0, 180))
    return mb, [((-.7, -.55, 0), (.7, .55, .9), 'rot', 0)]
def floe_pebbles(R):
    """Lingua di ciottoli scuri e levigati, 3 m, con la brina sopra qualcuno."""
    mb = MB()
    for i in range(L3(150, 60, 14)):
        a = R.uniform(0, 6.28); q = R.random()**.6; s_ = R.uniform(.08, .2)*(1.35-q*.6)*L3(1, 1.4, 2.6)
        x, y = math.cos(a)*q*1.55, math.sin(a)*q*1.05
        stone_(mb, R, (x, y, s_*.12), (s_*1.3, s_, s_*.55), R.uniform(0, 180), R.choice(PEBBLE))
        if R.random() < .16 and C.lod == 0: snow_heap(mb, R, x, y, s_*.42, s_*.34, s_*.16, R.uniform(0, 180), s_*.34)
    for i in range(L3(9, 5, 2)): a = R.uniform(0, 6.28); snow_heap(mb, R, math.cos(a)*1.5, math.sin(a)*1.05, R.uniform(.25, .55), R.uniform(.18, .35), R.uniform(.04, .10), R.uniform(0, 180))
    return mb, []
def floe_log_bundle(R):
    """Fascio di legna spaccata legato con due giri di cuoio, con due bastoni incrociati accanto."""
    mb = MB()
    for i, (y, z) in enumerate(((-.2, .12), (0, .13), (.2, .12), (-.1, .30), (.1, .31), (0, .46))):
        d = R.uniform(-.08, .08); woody(mb, R, [(-.85+d, y, z), (d, y+R.uniform(-.03, .03), z+R.uniform(-.02, .03)), (.85+d, y, z)], .11, .09, DEAD if i % 2 else DEAD_D, n=10, groove=.24, frost=.15 if i < 3 else .6, tip=False)
    for x in (-.42, .45): fl_lash(mb, (x, 0, .24), (1, 0, 0), .34, 4, .03)
    for a, b in (((-.7, -1.0, .05), (.35, -.6, .16)), ((-.55, -.55, .05), (.2, -1.1, .14))): woody(mb, R, [a, b], .065, .04, DEAD_D, n=8, frost=.3, tip=False)
    for x, y in ((-.9, .3), (.95, .1), (.2, .45)): snow_heap(mb, R, x, y, .3, .2, .09, R.uniform(0, 180))
    return mb, [((-.9, -.32, 0), (.9, .32, .55), 'rot', 0)]
def floe_bone_bundle(R):
    """Ossa lunghe legate e sparse sulla neve."""
    mb = MB()
    def one(a, b, r): a, b = Vector(a), Vector(b); d = (b-a).normalized(); painted(mb, M_BONE, lambda: bone(mb, R, [a, a+d*.1, a.lerp(b, .5), b-d*.1, b], (r*1.7, r*.9, r*.75, r*.9, r*1.7), TUSK, seg=3))
    for y, z in ((-.07, .06), (.05, .07), (0, .15)): one((-.42, y, z), (.42, y+R.uniform(-.04, .04), z), .045)
    fl_lash(mb, (0, 0, .09), (1, 0, 0), .14, 4, .022)
    one((-.7, -.55, .05), (-.05, -.35, .07), .04); one((.3, -.6, .05), (.85, -.3, .06), .05); one((.55, -.15, .12), (.7, -.72, .05), .032)
    for x, y in ((-.5, .2), (.6, .2)): snow_heap(mb, R, x, y, .28, .2, .07, R.uniform(0, 180))
    return mb, []
def floe_pelts(R):
    """Due pelli rappezzate e una pelliccia chiara buttate sulla neve."""
    mb = MB()
    for x, y, z, w, d, col, rz in ((-.35, .05, .05, 1.0, .8, '#A8855E', 14), (.45, -.15, .09, 1.05, .85, '#5A4030', -22), (.05, .12, .15, .95, .75, '#D8CCB4', 5)):
        c, s_ = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        pelt(mb, R, lambda u, v: Vector((x+c*(u-.5)*w-s_*(v-.5)*d, y+s_*(u-.5)*w+c*(v-.5)*d, z+.07*math.sin(math.pi*u)*math.sin(math.pi*v)-.04*(abs(u-.5)+abs(v-.5)))), col, k=9, h=.04)
        if C.lod == 0:
            for i in range(12): u = i/11; p = Vector((x+c*(u-.5)*w*.8+s_*d*.3, y+s_*(u-.5)*w*.8-c*d*.3, z+.075)); cord(mb, [p+Vector((-.02, -.025, 0)), p+Vector((.02, .025, 0))], .008, '#CDB48A')
    return mb, []
def floe_pelt_rail(R):
    """Traversa su due cavalletti a X con una pelliccia stesa sopra, 2,4 m."""
    mb = MB()
    for x in (-1.05, 1.05):
        for sg in (-1, 1): woody(mb, R, [(x, sg*.42, -.1), (x, 0, .72), (x, -sg*.25, 1.14)], .085, .055, DEAD if sg < 0 else DEAD_D, n=10, frost=.3, tip=False)
        fl_lash(mb, (x, 0, .73), (1, 0, 0), .11, 5, .028); fl_lash(mb, (x, 0, .73), (0, 0, 1), .11, 3, .024)
    woody(mb, R, [(-1.4, 0, .80), (0, 0, .78), (1.4, 0, .82)], .09, .08, DEAD, n=10, frost=.35, tip=False)
    prof = ((-.52, .22), (-.40, .55), (-.18, .86), (0, .91), (.18, .86), (.38, .56), (.48, .30))
    def over(u, v):
        k = v*(len(prof)-1); a = min(int(k), len(prof)-2); y, z = (lerp(prof[a][i], prof[a+1][i], k-a) for i in (0, 1))
        return Vector((lerp(-.55, .55, u)*(1+.12*abs(v-.5)), y, z+.015*math.sin(u*9)))
    pelt(mb, R, over, '#8A765C', k=14, h=.26)
    pelt(mb, R, lambda u, v: over(.18+u*.64, .25+v*.45)+Vector((0, 0, .035)), '#D2C6AE', k=10, h=.14)
    for x, y in ((-1.1, .2), (1.15, -.15), (0, .3)): snow_heap(mb, R, x, y, .45, .28, .12, R.uniform(0, 180))
    painted(mb, M_BONE, lambda: bone(mb, R, [(-1.75, -.4, .08), (-1.45, -.32, .09), (-1.15, -.38, .07)], (.07, .038, .065), TUSK, seg=3))
    return mb, [((-1.3, -.45, 0), (1.3, .45, 1.0), 'rot', 0)]
def floe_white_grass(R):
    """Ciuffo d'erba secca bianca di brina."""
    mb = MB()
    for i in range(L3(90, 40, 12)):
        a = R.uniform(0, 6.28); q = R.random()**.7*.16
        blade(mb, R, (math.cos(a)*q, math.sin(a)*q, -.02), R.uniform(.28, .62), L3(.012, .02, .05), R.uniform(.25, .95), a+R.uniform(-.5, .5), 2, R.uniform(1.35, 1.7))
    snow_heap(mb, R, 0, 0, .28, .24, .07, R.uniform(0, 180))
    return mb, []
FLOE_GROUND = {n_: no_skirt(f_) for n_, f_ in (("floe_ice_chunks", floe_ice_chunks), ("floe_pebbles", floe_pebbles), ("floe_log_bundle", floe_log_bundle), ("floe_bone_bundle", floe_bone_bundle), ("floe_pelts", floe_pelts), ("floe_pelt_rail", floe_pelt_rail), ("floe_white_grass", floe_white_grass))}
