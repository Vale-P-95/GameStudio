# ---------- The Floe: cibo, banchi e cucina (tavola concept 178): banco sotto il telo blu, telaio dei pesci, paiolo sul lume di pietra, bacche nel ghiaccio, dispensa di pietre
BLUE, BERRY, BROTH, IRON_K, SLATE_C = ('#35507A', '#2E4670', '#3F5C88'), ('#2E2A5C', '#4A2A5A', '#382C66'), '#8A6A3A', '#262C3A', ('#6E7A90', '#5C667C', '#808A9C')
def knob(mb, R, a, b, r=.075):
    """Trave d'osso con i due capi a nodo."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized()
    painted(mb, M_BONE, lambda: bone(mb, R, [a-d*.12, a+d*.08, a.lerp(b, .5), b-d*.08, b+d*.12], (r*1.7, r, r*.85, r, r*1.7), TUSK, seg=4))
def berries(mb, R, x, y, z, r, k, s=.036, rise=.10):
    for i in range(L3(k, k//2, max(3, k//6))):
        a = R.uniform(0, 6.28); q = R.random()**.5; p = (x+math.cos(a)*q*r, y+math.sin(a)*q*r, z+(1-q*q)*rise*R.uniform(.4, 1.))
        ball(mb, R, p, s*L3(1, 1.3, 2.2), R.choice(BERRY), n=L3(6, 5, 4)) if C.lod < 2 else stone_(mb, R, p, (s*2, s*2, s*1.6), 0, R.choice(BERRY))
def bowl(mb, R, x, y, z, r, col='#6A4C32', fill=None):
    with tint(mb, col): lathe(mb, [(r*.55, 0, .7), (r*.95, r*.32, 1), (r, r*.55, 1), (r*.86, r*.55, .75), (r*.6, r*.34, .5), (0, r*.28, .45)], PLASTER, (x, y, z), n=L3(14, 9, 6))
    if fill:
        with tint(mb, fill): lathe(mb, [(r*.84, 0, 1), (0, .01, 1.1)], PLASTER, (x, y, z+r*.47), n=L3(14, 9, 6))
def dried_fish(mb, R, x, y, z, L, col, yaw=0):
    """Pesce intero appeso per la coda: corpo affusolato, pancia chiara, coda a forcella."""
    with put(mb, x, y, z-L, yaw):
        with tint(mb, col): lathe(mb, [(0, 0, .75), (.035, L*.06, .9), (.072, L*.25, 1.1), (.085, L*.45, 1.05), (.055, L*.70, .9), (.018, L*.86, .7)], PLASTER, n=L3(9, 6, 4))
        with tint(mb, '#5A6E88'):
            for sg in (-1, 1):
                if C.lod == 0: ball(mb, R, (0, sg*.055, L*.17), .017, '#1E2230', n=5); mb.add([(0, sg*.06, L*.45), (0, sg*.13, L*.55), (0, sg*.05, L*.64)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .3, .3)]*3, [.8]*3, smooth=False)
                mb.add([(0, 0, L*.85), (sg*.075, 0, L*1.02), (sg*.02, 0, L*.93)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .3, .3)]*3, [.9]*3, smooth=False)
def cube_ice(mb, R, x, y, z, s, rz=0, fruit=0):
    """Cubo di ghiaccio, con le bacche che traspaiono in cima."""
    for sg in (-1, 1): d = polar(1, rz+90, 0)*sg; ice_block(mb, R, Vector((x, y, z+s/2))+d*s*.25, polar(1, rz, 0)*sg, d, Vector((0, 0, 1)), s, s*.5, s, .95)
    if fruit: berries(mb, R, x, y, z+s-.015, s*.34, fruit, .032, .05)
def floe_stall(R):
    """Banco del cibo, 3,2 x 2 m: telaio di pali e ossa legati di blu, telo cucito con pelliccia, piano con pesce, pane, bacche e zuppa, cassette, ceste e sgabello."""
    mb = MB(); W, D = 1.45, .72
    for x in (-W, W):
        for y, h in ((-D, 2.05), (D, 2.55)):
            woody(mb, R, [(x, y, -.15), (x+R.uniform(-.05, .05), y, h*.5), (x, y, h)], .095, .075, '#8A6A46', n=10, groove=.22, tip=False); fl_lash(mb, (x, y, h-.04), (0, 0, 1), .11, 4, .028, '#24365E')
            if y < 0: fl_lash(mb, (x, y, .95), (0, 0, 1), .11, 4, .028, '#24365E')
    knob(mb, R, (-W-.22, -D, 2.05), (W+.22, -D, 2.05)); knob(mb, R, (-W-.22, D, 2.55), (W+.22, D, 2.55))
    for x in (-W, W): knob(mb, R, (x, -D-.2, 1.99), (x, D+.2, 2.53), .06)
    roof = lambda u, v: Vector((lerp(-W-.12, W+.12, u), lerp(-D-.22, D+.20, v), (lerp(2.04, 2.62, min(1, v*1.45)) if v < .69 else lerp(2.62, 2.50, (v-.69)/.31))+.11-.07*math.sin(math.pi*u)*math.sin(math.pi*v*.8)))
    with tint(mb, BLUE[0]): sheet(mb, roof, L3(16, 8, 4), L3(10, 6, 3), PLASTER, lambda u, v: .86+.22*n3((u*6, v*6, 4.), 1.)); sheet(mb, lambda u, v: roof(u, v)-Vector((0, 0, .03)), L3(16, 8, 4), L3(10, 6, 3), PLASTER, .55, flip=True)
    fringe(mb, R, lambda t: (roof(t, 0), Vector((0, -1, 0))), 10, .30, .20, BLUE)
    if C.lod == 0:
        for i in range(16): v = i/16; p = roof(.55, v); q = roof(.55, v+.045); cord(mb, [p+Vector((-.035, 0, .012)), q+Vector((.035, 0, .012))], .009, '#C8A870')
    pelt(mb, R, lambda u, v: roof(.72+.34*u, .10+.62*v)+Vector((.02*u, 0, .035)), '#D6CAB0', k=9, h=.22)
    for x in (-.97, -.32, .33, .98):
        with tint(mb, R.choice(('#8E6A44', '#7E5C3A', '#9A7650'))): plank(mb, R, (x, -.30, .86), (.64, .92, .09), long=1)
    for x in (-1.3, -.45, .45, 1.3):
        with tint(mb, '#5E4630'): plank(mb, R, (x, -.70, .41), (.14, .07, .84), long=2); plank(mb, R, (x, .08, .41), (.14, .07, .84), long=2)
    pelt(mb, R, lambda u, v: Vector((lerp(-.75, .05, u), -.76-.035*max(0, .45-v)/.45, .925-max(0, .45-v)*.9)), '#C9B694', k=8, h=.18)
    with tint(mb, '#6A4C32'): plank(mb, R, (-.55, -.42, .93), (.62, .44, .05), long=0)
   
    for i in range(6):
        with put(mb, -.78+.095*i, -.60, .99, R.uniform(-8, 8), -90): dried_fish(mb, R, 0, 0, .20, .38, R.choice(('#9FB2C4', '#8CA0B4', '#B4C2CE')))
    for i in range(3): stone_(mb, R, (-.22+.17*i, -.34+.03*i, .98), (.20, .17, .11), R.uniform(0, 180), '#D8B87C')
    bowl(mb, R, -1.15, -.55, .91, .22, '#7A5A3A'); berries(mb, R, -1.15, -.55, 1.00, .17, 34)
    bowl(mb, R, .50, -.42, .91, .25, IRON_K, BROTH)
    for i in range(4): stone_(mb, R, (.98, -.40, .945+.062*i), (.34-.02*i, .32-.02*i, .065), R.uniform(0, 180), '#C89C62')
    for i, (x, y) in enumerate(((1.22, -.62), (1.33, -.50), (1.16, -.46))): cube_ice(mb, R, x, y, .91, .10, R.uniform(0, 90))
    with tint(mb, '#8A6A46'):
        for x, y, s_ in ((.95, -.82, .52), (-.05, -.98, .46)):
            with put(mb, x, y, 0, R.uniform(-9, 9)): crate(mb, R, s_, .40)
    berries(mb, R, .95, -.82, .25, .20, 40)
    pelt(mb, R, lambda u, v: Vector((lerp(-.30, .20, u), lerp(-1.23, -.73, v), .43-.9*max(0, abs(u-.5)-.34)-.9*max(0, abs(v-.5)-.34))), '#D0C0A0', k=6, h=.10)
    for x, y, r_ in ((-.85, -1.15, .24), (.40, -.45, .22)):
        with tint(mb, '#7A5A34'): lathe(mb, [(r_*.8, 0, .7), (r_, r_*.5, 1), (r_*.92, r_*1.1, .9), (r_*.78, r_*1.05, .5)], PLASTER, (x, y, 0), n=L3(14, 9, 6))
        for k_ in (.35, .7): cord(mb, [Vector((x+math.cos(6.2832*i/12)*r_*1.0, y+math.sin(6.2832*i/12)*r_*1.0, r_*k_*1.3)) for i in range(13)], .016, '#5A4228')
        berries(mb, R, x, y, r_*1.0, r_*.75, 30)
    for y in (-1.02, -.70):
        for x in (-1.72, -1.40): woody(mb, R, [(x, y, -.05), (x+.02, y, .46)], .045, .035, '#7A5C3C', n=7, tip=False)
    with tint(mb, '#8A6A46'): plank(mb, R, (-1.56, -.86, .49), (.46, .46, .08), long=0)
    pelt(mb, R, lambda u, v: Vector((lerp(-1.82, -1.30, u), lerp(-1.11, -.61, v), .545-.7*max(0, abs(u-.5)-.36))), '#CDBB98', k=6, h=.10)
    for k_, (x, kind) in enumerate(((-1.20, 'fish'), (-.78, 'bag'), (-.36, 'herb'), (1.05, 'lamp'))):
        top = Vector((x, -D-.02, 2.02)); low = top-Vector((0, 0, .22+.05*(k_ % 2))); cord(mb, [top, low], .012, '#4A3424')
        if kind == 'fish':
            for i in range(4): dried_fish(mb, R, x-.09+.06*i, -D-.02, low.z+.02, .46-.03*i, R.choice(('#8CA0B4', '#7A8EA4')), 90)
        elif kind == 'bag':
            with tint(mb, '#4A5262'): lathe(mb, [(0, -.34, .7), (.13, -.30, .9), (.16, -.18, 1), (.08, -.05, .8), (.02, 0, .7)], PLASTER, tuple(low), n=L3(10, 7, 5))
        elif kind == 'herb':
            for i in range(L3(18, 9, 4)): cord(mb, [low, low+Vector((R.uniform(-.09, .09), R.uniform(-.05, .05), -R.uniform(.24, .42)))], .013, R.choice(('#4F8A4A', '#3E7248', '#6AA054')))
        else:
            with tint(mb, '#B08A3A'): lathe(mb, [(.02, -.20, .9), (.11, -.16, 1), (.09, -.08, 1), (.03, -.04, .8), (.015, 0, .8)], PLASTER, tuple(low), n=L3(10, 7, 5))
    woody(mb, R, [(1.72, -.75, .0), (1.68, -.45, .55), (1.55, -.2, 1.05)], .14, .12, '#8A6A46', n=12, tip=False); fl_lash(mb, (1.69, -.55, .40), (-.06, .3, 1), .15, 4, .03)
    for x, y, h in ((-1.85, .25, .75), (-1.75, -.35, .45), (1.9, .35, .6), (1.85, -.95, .35)): ice_spike(mb, R, (x, y, -.08), h, h*.3, (R.uniform(-.25, .25), R.uniform(-.2, .2)), zr=(-.3, h*1.2))
    debris(mb, R, 1.7, 1.0, 4, 0, -.2); ice_floor(mb, R, 2.05, 1.45, 16, 0, -.25, (.4, .7))
    return mb, [((-1.55, -.8, 0), (1.55, .2, .95), 'rot', 0), ((-1.55, .62, 0), (-1.35, .82, 2.5), 'rot', 0), ((1.35, .62, 0), (1.55, .82, 2.5), 'rot', 0)]
def floe_fish_frame(R):
    """Telaio di zanne legate, 3 m, con sette pesci appesi per la coda."""
    mb = MB()
    for x, sg in ((-1.35, -1), (1.35, 1)):
        for dy, k in ((-.55, 1.), (.55, .97)):
            painted(mb, M_BONE, lambda: bone(mb, R, [(x+sg*.24, dy, -.1), (x+sg*.10, dy*.62, 1.0), (x-sg*.03, dy*.16, 1.95*k), (x-sg*.16, -dy*.20, 2.40*k)], (.11, .07, .06, .095), TUSK, seg=5))
        fl_lash(mb, (x-sg*.02, 0, 2.02), (1, 0, 0), .11, 6, .028); fl_lash(mb, (x+sg*.17, -.44, .48), (0, 0, 1), .10, 5, .028); fl_lash(mb, (x+sg*.17, .44, .48), (0, 0, 1), .10, 5, .028)
    knob(mb, R, (-1.62, 0, 2.02), (1.62, 0, 2.02), .05)
    for y in (-.45, .45): knob(mb, R, (-1.6, y, .48), (1.6, y, .48), .045)
    for i in range(7):
        x = -.90+.30*i; cord(mb, [Vector((x, 0, 2.02)), Vector((x, -.02, 1.90))], .012, '#4A3424')
        dried_fish(mb, R, x, -.02, 1.93, R.uniform(.82, .94), R.choice(('#9FB4C8', '#8AA0B8', '#B8C4CE', '#B0967A' if i == 3 else '#94A8BC')), R.uniform(-18, 18))
    pelt(mb, R, lambda u, v: Vector((lerp(.20, 1.0, u), lerp(-.55, .55, v), .56+.02*math.sin(math.pi*v)-max(0, .2-v)*1.3-max(0, v-.8)*1.3)), '#B8A888', k=8, h=.2)
    for x in (-1.5, 1.5): ice_floor(mb, R, .35, .65, 7, x, 0, (.2, .42))
    return mb, [((-1.7, -.55, 0), (-1.3, .55, 2.2), 'rot', 0), ((1.3, -.55, 0), (1.7, .55, 2.2), 'rot', 0)]
def cauldron(mb, R, z, r=.40):
    """Paiolo di ferro pieno di zuppa, con il manico ad arco e il mestolo."""
    with tint(mb, IRON_K): lathe(mb, [(0, 0, .7), (r*.62, r*.06, .8), (r, r*.45, 1.), (r*.96, r*.95, 1.05), (r*.80, r*1.18, .9), (r*.90, r*1.28, 1.2), (r*.80, r*1.32, .8), (r*.74, r*1.16, .5)], PLASTER, (0, 0, z), n=L3(20, 12, 8))
    with tint(mb, BROTH): lathe(mb, [(r*.77, 0, 1.), (r*.3, .012, 1.15), (0, .016, .9)], PLASTER, (0, 0, z+r*1.14), n=L3(20, 12, 8))
    for i in range(L3(16, 8, 0)): a = R.uniform(0, 6.28); q = R.random()**.5*r*.65; stone_(mb, R, (math.cos(a)*q, math.sin(a)*q, z+r*1.165), (.06, .05, .025), R.uniform(0, 180), R.choice(('#D8C090', '#6A9A4A', '#B88A5A')))
    woody(mb, R, [(r*.18, 0, z+r*.95), (r*.62, -.02, z+r*1.45), (r*1.02, -.05, z+r*1.80)], .032, .028, '#8A6A46', n=7, tip=False)
def floe_cook_tripod(R):
    """Paiolo appeso fra due cavalletti di legno sopra un lume di pietra acceso, 2,2 m."""
    mb = MB()
    for sg in (-1, 1):
        for dy in (-.34, .34): woody(mb, R, [(sg*1.05, dy, -.1), (sg*.80, dy*.45, 1.15), (sg*.58, -dy*.18, 2.18)], .085, .060, '#8A6A46' if dy < 0 else '#6E5236', n=10, groove=.26, tip=False)
        fl_lash(mb, (sg*.62, 0, 2.02), (1, 0, 0), .10, 5, .028)
    knob(mb, R, (-.86, 0, 2.03), (.86, 0, 2.03), .055); fl_lash(mb, (0, 0, 2.03), (1, 0, 0), .09, 5, .026)
    for i in range(7): z = 1.98-.062*i; cord(mb, [Vector((math.cos(6.2832*j/8)*.040*(i % 2 == 0), math.cos(6.2832*j/8)*.040*(i % 2 == 1), z-math.sin(6.2832*j/8)*.042)) for j in range(9)], .012, IRON_K)
    cord(mb, [Vector((math.cos(a)*.36, 0, 1.22+math.sin(a)*.36)) for a in (math.pi*i/L3(12, 8, 5) for i in range(L3(13, 9, 6)))], .022, IRON_K)
    cauldron(mb, R, .72, .38)
    for row, (rr, n, z) in enumerate(((.62, 11, .08), (.46, 8, .21))):
        for j in range(n): a = 6.2832*(j+.5*row)/n; stone_(mb, R, (math.cos(a)*rr, math.sin(a)*rr, z), (.32, .23, .15), math.degrees(a)+90, R.choice(SLATE_C))
    with tint(mb, '#7C746C'): lathe(mb, [(.20, .24, .7), (.40, .34, 1.), (.38, .40, 1.1), (.28, .36, .8), (0, .34, .7)], PLASTER, n=L3(16, 10, 7))
    with tint(mb, '#C89A4A'): lathe(mb, [(.27, .375, 1.2), (0, .39, 1.5)], PLASTER, n=L3(16, 10, 7))
    o = getattr(mb, 't', None); mb.t = None
    for a in (0, 1.57): d = Vector((math.cos(a), math.sin(a), 0)); vs = [d*.035+Vector((0, 0, .39)), d*.05+Vector((0, 0, .47)), Vector((0, 0, .62)), -d*.05+Vector((0, 0, .47)), -d*.035+Vector((0, 0, .39))]; mb.add(vs, [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*5, [(1.5, .9, .35), (1.7, 1.2, .5), (1.8, 1.6, .9), (1.7, 1.2, .5), (1.5, .9, .35)], mat=2, smooth=False)
    mb.t = o
    for a, b in (((-.75, -.5, .05), (-.25, -.62, .07)), ((.3, -.66, .06), (.8, -.42, .05))): woody(mb, R, [a, b], .06, .05, '#6E5236', n=8, tip=False)
    pelt(mb, R, lambda u, v: Vector((lerp(.80, 1.28, u)-.16*v, lerp(-.52, -.20, u)+.12*v, lerp(.02, .66, v))), '#B8A888', k=7, h=.16)
    ice_floor(mb, R, 1.05, .8, 12, 0, 0, (.25, .5))
    return mb, [((-1.1, -.45, 0), (-.7, .45, 2.0), 'rot', 0), ((.7, -.45, 0), (1.1, .45, 2.0), 'rot', 0), ((-.65, -.65, 0), (.65, .65, .75), 'rot', 0)]
def floe_cauldron(R):
    """Paiolo grande su tre piedi d'osso, coperchio appoggiato e mestolo."""
    mb = MB(); cauldron(mb, R, .30, .56)
    for a in (-1.9, .25, 2.35): painted(mb, M_BONE, lambda: bone(mb, R, [(math.cos(a)*.62, math.sin(a)*.62, -.06), (math.cos(a)*.50, math.sin(a)*.50, .24), (math.cos(a)*.34, math.sin(a)*.34, .46)], (.11, .065, .08), TUSK, seg=4))
    for sg in (-1, 1): knob(mb, R, (sg*.55, -.14, .90), (sg*.55, .14, .90), .045)
    cord(mb, [Vector((math.cos(a)*.58, -.55*math.sin(a), .90-.34*math.sin(a))) for a in (math.pi*i/L3(12, 8, 5) for i in range(L3(13, 9, 6)))], .024, IRON_K)
    with put(mb, -.55, .12, 1.14, 0, 0, 24), tint(mb, IRON_K): lathe(mb, [(.42, 0, .8), (.36, .08, 1.), (.10, .13, 1.1), (.05, .14, .8), (.075, .21, 1), (0, .22, .9)], PLASTER, n=L3(18, 11, 8))
    pelt(mb, R, lambda u, v: (lambda a, rr: Vector((math.cos(a)*rr, math.sin(a)*rr, .30+.52*v)))(lerp(-2.5, -1.2, u), .50+.10*math.sin(math.pi*min(1, v*.9+.1))), '#C9B694', k=8, h=.2)
    woody(mb, R, [(-.80, -.28, .95), (-.74, -.36, .55), (-.72, -.40, .25)], .030, .026, '#8A6A46', n=7, tip=False); bowl(mb, R, -.72, -.42, .12, .14, '#7A5A3A')
    for i in range(4): woody(mb, R, [(.45, -.72+.07*i, .07+.04*(i % 2)), (.95, -.60+.07*i, .08+.04*(i % 2))], .045, .040, '#8A6A46', n=8, tip=False)
    fl_lash(mb, (.70, -.55, .10), (1, .24, 0), .14, 4, .024)
    for i in range(9): a = 6.2832*i/9; h = R.uniform(.14, .34); ice_spike(mb, R, (math.cos(a)*.82, math.sin(a)*.76, -.06), h, h*.4, (math.cos(a)*.3, math.sin(a)*.3), zr=(-.2, h*1.2))
    ice_floor(mb, R, .75, .68, 11, 0, 0, (.22, .42))
    return mb, [((-.6, -.6, 0), (.6, .6, 1.1), 'rot', 0)]
def floe_berry_ice(R):
    """Blocchi di ghiaccio con le bacche dentro, una ciotola colma e un sacchetto."""
    mb = MB()
    cube_ice(mb, R, -.18, .18, 0, .52, 12, 40); cube_ice(mb, R, -.10, .15, .50, .46, -18, 55); cube_ice(mb, R, .48, -.02, 0, .40, 30, 36)
    bowl(mb, R, -.30, -.45, 0, .30); berries(mb, R, -.30, -.45, .14, .23, 60, .042, .16)
    for i in range(L3(20, 10, 3)): ball(mb, R, (R.uniform(-.05, .55), R.uniform(-.70, -.42), .035), .040, R.choice(BERRY), n=L3(6, 5, 4))
    sack(mb, R, -.72, -.08, .75, '#B8A47E')
    ice_floor(mb, R, .80, .66, 10, 0, -.1, (.2, .38))
    return mb, [((-.45, -.1, 0), (.7, .45, .95), 'rot', 0)]
def floe_larder(R):
    """Dispensa di lastre di pietra a cupola, 2,2 m, con due ripiani: forme di pane, pesci secchi e bacche."""
    mb = MB(); front = lambda a: abs(math.atan2(math.sin(a+1.5708), math.cos(a+1.5708)))
    for i in range(9):
        z = .11+.20*i; rr = 1.28*math.cos(min(1.25, i/9*1.25))**.62; n = max(5, int(2*math.pi*rr/.50))
        for j in range(n):
            a = 6.2832*(j+.5*(i % 2)+R.uniform(-.1, .1))/n
            if front(a) < .78 and .2 < z < 1.45: continue
            stone_(mb, R, (math.cos(a)*rr, math.sin(a)*rr, z), (R.uniform(.46, .58), .34, .23), math.degrees(a)+90+R.uniform(-8, 8), R.choice(SLATE_C))
    stone_(mb, R, (0, .05, 1.93), (.95, .85, .22), 10, SLATE_C[2])
    with tint(mb, '#2A303E'): sheet(mb, lambda u, v: (lambda a: Vector((math.cos(a)*.95*math.cos(v*1.2)**.6, math.sin(a)*.95*math.cos(v*1.2)**.6, v*1.75)))(lerp(-.75, 3.9, u)), L3(16, 10, 6), L3(8, 5, 3), PLASTER, .55)
    for z in (.62, 1.10):
        with tint(mb, '#7E5C3A'): plank(mb, R, (0, -.80, z), (1.45 if z < 1 else 1.2, .60, .07), long=0)
    for x, y, z, k in ((-.42, -.90, .66, 3), (.02, -.95, 1.14, 4), (-.35, -.82, 1.14, 2)):
        for i in range(k): stone_(mb, R, (x+R.uniform(-.02, .02), y+R.uniform(-.02, .02), z+.045+.085*i), (.30, .28, .10), R.uniform(0, 180), '#DCC490')
    bowl(mb, R, .48, -.92, .655, .22); berries(mb, R, .48, -.92, .745, .17, 34)
    for i in range(5):
        with put(mb, -.02+.075*i, -.86, .70, R.uniform(60, 110), -90): dried_fish(mb, R, 0, 0, .18, .34, R.choice(('#9FB4C8', '#C0A878', '#8AA0B8')))
    with tint(mb, '#6E5236'):
        with put(mb, .22, -1.02, 0, 4): crate(mb, R, .46, .38)
    heap(mb, R, .22, -1.02, .24, .36, .36, '#8E9AA8', 12, .07)
    pelt(mb, R, lambda u, v: Vector((lerp(-.70, -.15, u), -1.08-.05*max(0, v-.6), .66-max(0, .55-v)*.75)), '#C9B694', k=7, h=.16)
    pelt(mb, R, lambda u, v: (lambda a, rr: Vector((math.cos(a)*rr, math.sin(a)*rr, 1.92-.42*v*v)))(lerp(-2.35, -.60, u), .30+.72*v), '#D2C6AE', k=10, h=.18)
    for i, (x, y) in enumerate(((1.20, -.60), (1.36, -.30))): knob(mb, R, (x, y, -.02), (x-.22, y+.10, .80), .045)
    fl_lash(mb, (1.16, -.48, .42), (-.25, .1, 1), .10, 4, .024)
    woody(mb, R, [(-1.32, -.78, .06), (-1.12, -.86, .62)], .028, .024, '#8A6A46', n=7, tip=False); bowl(mb, R, -1.34, -.77, 0, .13)
    for i in range(14): a = R.uniform(0, 6.28); s_ = R.uniform(.18, .34); stone_(mb, R, (math.cos(a)*R.uniform(1.35, 1.7), math.sin(a)*R.uniform(1.25, 1.6), .03), (s_*1.3, s_, .09), R.uniform(0, 180), R.choice(SLATE_C))
    ice_floor(mb, R, 1.45, 1.38, 12, 0, 0, (.3, .55))
    return mb, [(*q, 'rot', 0) for q in (((-1.25, -.5, 0), (1.25, 1.25, 1.3)), ((-.75, -1.15, 0), (.75, -.5, 1.2)), ((-.8, -.5, 1.3), (.8, .8, 2.0)))]
FLOE_KITCHEN = {n_: no_skirt(f_) for n_, f_ in (("floe_stall", floe_stall), ("floe_fish_frame", floe_fish_frame), ("floe_cook_tripod", floe_cook_tripod), ("floe_cauldron", floe_cauldron), ("floe_berry_ice", floe_berry_ice), ("floe_larder", floe_larder))}
