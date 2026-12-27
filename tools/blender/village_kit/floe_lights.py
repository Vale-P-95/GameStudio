# ---------- The Floe: luci e fuochi (tavola concept 182): braciere su quattro tronchi, lucerna di pietra, lanterna di ghiaccio, lanterna di pelle, nicchia di ghiaccio con la candela
FL_DRIFT, STONE_B, ROPE_T = ('#7E7262', '#6E6254', '#8E8270'), ('#3E4A64', '#4A5672', '#36425A'), '#8A6A44'
def fl_block(mb, R, c, w, d, h, k):
    """Blocco di ghiaccio chiuso: due mezzi blocchi schiena contro schiena."""
    for sg in (-1, 1): ice_block(mb, R, Vector(c)+Vector((0, sg*d*.25, 0)), Vector((sg, 0, 0))*-1, Vector((0, sg, 0)), Vector((0, 0, 1)), w, d*.5, h, k)
def fl_candle(mb, R, x, y, z, r, h):
    with tint(mb, '#E8D8B0'): lathe(mb, [(0, 0, .7), (r*1.05, .005, .9), (r, h*.6, 1.0), (r*1.06, h*.92, 1.2), (r*.8, h, 1.0), (0, h*.93, .9)], PLASTER, (x, y, z), n=L3(12, 9, 6))
    for k in range(L3(6, 3, 0)):
        a = R.uniform(0, 6.28); cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+h*.95)), Vector((x+math.cos(a)*r*1.12, y+math.sin(a)*r*1.12, z+h*R.uniform(.35, .7)))], r*.14, '#EADCB8')
    cord(mb, [Vector((x, y, z+h*.93)), Vector((x+.004, y, z+h+r*.35))], r*.07, '#2A2018'); fl_flame(mb, R, x, y, z+h+r*.25, r*2.6)
def snow_pads(mb, R, x, y, r, k=6, s=.10):
    for i in range(k):
        a = 6.2832*(i+R.uniform(-.3, .3))/k
        with tint(mb, '#E8EEF4'): fl_cushion(mb, R, (x+math.cos(a)*r, y+math.sin(a)*r, .015), s*R.uniform(1.2, 2.2), s*R.uniform(.9, 1.5), s*.55, '#E8EEF4', 0, R.uniform(0, 180))
def shards(mb, R, x, y, r, k=7, h=.3):
    for i in range(k):
        a = 6.2832*(i+R.uniform(-.3, .3))/k; rr = r*R.uniform(.9, 1.15); hh = h*R.uniform(.35, 1.)
        ice_block(mb, R, Vector((x+math.cos(a)*rr, y+math.sin(a)*rr, hh*.42)), Vector((-math.sin(a), math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0)), Vector((math.cos(a)*.22, math.sin(a)*.22, 1)).normalized(), hh*.42, hh*.42, hh, .9)
def frame_square(mb, R, x, y, z, s, r=.05):
    """Basamento di quattro tronchi incrociati e legati."""
    for i in range(4):
        a = math.pi*.5*i; d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); c = Vector((x, y, z+(.0 if i % 2 else r*1.4)))+d*s
        woody(mb, R, [c-n*(s+r*2.4), c+n*R.uniform(-.01, .01), c+n*(s+r*2.4)], r, r*.92, FL_DRIFT[i % 3], n=9, groove=.16, tip=False)
        fl_lash(mb, (x+d.x*s+n.x*s, y+d.y*s+n.y*s, z+r*.7), (0, 0, 1), r*1.55, 4, r*.26)
def floe_great_brazier(R):
    """Braciere alto 2 m: conca di pietra blu cerchiata d'osso su quattro tronchi incrociati, fuoco vivo."""
    mb = MB()
    for i in range(4):
        a = .785+1.5708*i; d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((-d.y, d.x, 0))*.05
        woody(mb, R, [d*.86+p+Vector((0, 0, -.04)), d*.40+p+Vector((0, 0, .46)), p+Vector((0, 0, .80)), -d*.40+p+Vector((0, 0, 1.18)), -d*.68+p+Vector((0, 0, 1.52))], .105, .072, FL_DRIFT[i % 3], n=11, groove=.22, tip=False)
        painted(mb, M_BONE, lambda: bone(mb, R, [d*.52+Vector((0, 0, .30)), d*.66+Vector((0, 0, .44)), d*.73+Vector((0, 0, .60))], (.05, .032, .05), TUSK, seg=3))
    for z in (.72, .80, .88): fl_lash(mb, (0, 0, z), (0, 0, 1), .185, 6, .026)
    for k in range(2): cord(mb, [Vector((math.cos(a)*.20, math.sin(a)*.20, .68+.24*((a/3.14+k) % 1))) for a in (6.2832*i/16 for i in range(17))], .022, ROPE_T)
    N = L3(14, 11, 8)
    for i in range(N):
        a = 6.2832*(i+.5)/N; d = Vector((math.cos(a), math.sin(a), 0))
        for z, r, h in ((1.20, .42, .16), (1.36, .55, .17), (1.53, .63, .16)):
            stone_(mb, R, (d.x*r, d.y*r, z), (6.3*r/N*1.04, .19, h), math.degrees(a)+90, R.choice(STONE_B))
        if i % 3 == 0:
            painted(mb, M_BONE, lambda: bone(mb, R, [d*.56+Vector((0, 0, 1.22)), d*.72+Vector((0, 0, 1.45)), d*.75+Vector((0, 0, 1.66))], (.085, .065, .09), TUSK, seg=4, flat=.6))
    for z, r in ((1.30, .60), (1.45, .73)): cord(mb, [Vector((math.cos(a)*r, math.sin(a)*r, z+.012*math.sin(a*9))) for a in (6.2832*i/L3(36, 22, 12) for i in range(L3(37, 23, 13)))], .026, ROPE_T)
    with tint(mb, '#241A16'): lathe(mb, [(0, 1.14, .5), (.34, 1.16, .5), (.48, 1.36, .6), (.52, 1.50, .8), (.30, 1.53, 1.0), (0, 1.54, .9)], PLASTER, n=L3(18, 12, 8))
    for i in range(L3(16, 10, 6)):
        a, rr = R.uniform(0, 6.28), R.uniform(0, .40); stone_(mb, R, (math.cos(a)*rr, math.sin(a)*rr, 1.55), (.12, .10, .07), R.uniform(0, 180), R.choice(('#C8501C', '#3A241C', '#E0782A')))
    for i in range(6):
        a = 6.2832*i/6+.3; d = Vector((math.cos(a), math.sin(a), 0)); woody(mb, R, [d*.72+Vector((0, 0, 1.80)), d*.36+Vector((0, 0, 1.66)), d*.04+Vector((0, 0, 1.62))], .066, .052, '#6E4A30' if i % 2 else '#4A3226', n=9, groove=.2, tip=False)
    cord(mb, [Vector((-.66, -.30, 1.34)), Vector((-.68, -.31, .92))], .014, ROPE_T); painted(mb, M_BONE, lambda: bone(mb, R, [(-.68, -.31, .92), (-.68, -.31, .76), (-.68, -.31, .62)], (.045, .024, .045), TUSK, seg=3))
    for p in ((.60, -.38, 1.34), (.0, -.20, .70)):
        cord(mb, [Vector(p), Vector(p)-Vector((0, 0, .12))], .012, ROPE_T)
        for i in range(L3(60, 24, 0)):
            t = R.random(); q = Vector(p)-Vector((0, 0, .12+.36*t)); a = R.uniform(0, 6.28); lam(mb, q, Vector((math.cos(a)*.3, math.sin(a)*.3, -1)), .09*(1-t*.4), .022, hx('#B8B4B0'), R.uniform(.85, 1.15))
    for x, y in ((.62, .62), (-.62, .62), (.62, -.62), (-.62, -.62)): shards(mb, R, x, y, .16, 5, .42); snow_pads(mb, R, x, y, .16, 4, .12)
    return mb, [((-.75, -.75, 0), (.75, .75, 1.7), 'rot', 0)]
def floe_oil_lamp(R):
    """Lucerna di pietra blu su due legnetti, con lo stoppino nell'olio."""
    mb = MB()
    for y in (-.16, .16): woody(mb, R, [(-.46, y, .045), (0, y+.02, .05), (.46, y, .045)], .048, .044, FL_DRIFT[0], n=9, groove=.16, tip=False)
    with tint(mb, STONE_B[0]): lathe(mb, [(0, .07, .7), (.28, .08, .9), (.40, .17, 1.1), (.38, .27, 1.3), (.27, .29, 1.0), (.22, .23, .6), (0, .22, .5)], S_PAINT[0], n=L3(13, 10, 7))
    with tint(mb, '#2A1E12'): lathe(mb, [(0, .245, 1.0), (.215, .244, .7)], PLASTER, n=L3(16, 10, 7))
    with tint(mb, STONE_B[1]): lathe(mb, [(0, .24, .8), (.055, .245, 1.0), (.045, .30, 1.2), (0, .295, .7)], PLASTER, n=L3(10, 8, 6))
    cord(mb, [Vector((0, 0, .29)), Vector((.004, 0, .33))], .007, '#2A2018'); fl_flame(mb, R, 0, 0, .32, .16)
    for a, w in ((-1.9, .22), (.35, .16)): stone_(mb, R, (math.cos(a)*.36, math.sin(a)*.36, .20), (w, .14, .18), math.degrees(a)+90, '#C8B89A'); painted(mb, M_BONE, lambda: bone(mb, R, [(math.cos(a-.35)*.42, math.sin(a-.35)*.42, .16), (math.cos(a)*.45, math.sin(a)*.45, .19), (math.cos(a+.35)*.42, math.sin(a+.35)*.42, .15)], (.034, .02, .034), TUSK, seg=3))
    woody(mb, R, [(.30, .10, .22), (.56, .14, .24)], .05, .045, FL_DRIFT[1], n=9, tip=False); fl_lash(mb, (.44, .12, .23), (1, 0, 0), .062, 3, .012)
    shards(mb, R, 0, 0, .44, 7, .14); snow_pads(mb, R, 0, 0, .40, 4, .09)
    return mb, [((-.45, -.42, 0), (.55, .42, .3), 'rot', 0)]
def floe_ice_lantern(R):
    """Lanterna: nicchia a sei lastre di ghiaccio attorno a una candela, basamento e cappello di tronchi, anello d'osso."""
    mb = MB(); frame_square(mb, R, 0, 0, .05, .30, .052)
    for i in range(6):
        a = -math.pi/2+1.0472*i; d = Vector((math.cos(a), math.sin(a), 0))
        if i == 0: ice_block(mb, R, d*.27+Vector((0, 0, .22)), Vector((-d.y, d.x, 0)), d, Vector((0, 0, 1)), .30, .06, .16, .9); ice_block(mb, R, d*.27+Vector((0, 0, .86)), Vector((-d.y, d.x, 0)), d, Vector((0, 0, 1)), .30, .06, .14, .9); continue
        ice_block(mb, R, d*.27+Vector((0, 0, .54)), Vector((-d.y, d.x, 0)), d, Vector((0, 0, 1)), .32, .09, .78+.04*(i % 2), .92)
    with tint(mb, '#9AC8E4'): lathe(mb, [(0, .12, .8), (.27, .13, 1.2)], PLASTER, n=6); lathe(mb, [(.29, .90, 1.0), (.22, .98, 1.3), (0, 1.0, 1.1)], PLASTER, n=6)
    fl_candle(mb, R, 0, -.02, .14, .09, .28)
    for i in range(L3(18, 8, 0)):
        a = 6.2832*i/18; lam(mb, Vector((math.cos(a)*.33, math.sin(a)*.33, .93)), Vector((0, 0, -1)), R.uniform(.07, .18), .025, hx('#D8ECF8'), 1.15)
    frame_square(mb, R, 0, 0, 1.01, .18, .040)
    for sg in (-1, 1): cord(mb, [Vector((sg*.14, 0, 1.08)), Vector((sg*.06, 0, 1.28))], .020, ROPE_T)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.14, 0, 1.30), (0, 0, 1.29), (.14, 0, 1.30)], (.050, .026, .050), TUSK, seg=3))
    snow_pads(mb, R, 0, 0, .46, 6, .10); shards(mb, R, 0, 0, .44, 5, .16)
    return mb, [((-.45, -.45, 0), (.45, .45, 1.2), 'rot', 0)]
def floe_hide_lantern(R):
    """Lanterna di pelle cucita su quattro pali, collo di pelliccia e candela dietro lo spacco."""
    mb = MB(); frame_square(mb, R, 0, 0, .045, .33, .050)
    A = [-2.356+1.5708*i for i in range(4)]
    def at(a, v): r = lerp(.42, .24, v); return Vector((math.cos(a)*r, math.sin(a)*r, .12+.86*v))
    for i, a in enumerate(A):
        b = a+1.5708
        def face(u, v, a=a, b=b): p = at(a, v).lerp(at(b, v), u); return p*1.0+Vector((0, 0, 0))+Vector((p.x, p.y, 0))*.10*math.sin(math.pi*u)
        front = abs(math.sin((a+b)/2)+1) < .2
        for u0, u1 in (((0, .5), (.5, 1)) if front else ((0, 1),)):
            def f(u, v, u0=u0, u1=u1):
                if front: gap = .22*(1-v/.66) if v < .66 else 0; u1_, u0_ = (u1-gap if u0 == 0 else u1), (u0+gap if u0 > 0 else u0)
                else: u0_, u1_ = u0, u1
                return face(lerp(u0_, u1_, u), v)
            with tint(mb, '#C08A52' if front else '#9A6E46'): sheet(mb, f, L3(5, 3, 2), L3(8, 5, 3), PLASTER, lambda u, v: 1.25-.45*v+.14*n3((u*9, v*9, i), 1.))
            with tint(mb, '#E0A058'): sheet(mb, lambda u, v: f(1-u, v)*.985+Vector((0, 0, .004)), L3(4, 3, 2), L3(5, 4, 2), PLASTER, lambda u, v: 1.5-.6*v)
        woody(mb, R, [at(a, -.14)*1.06, at(a, .55)*1.05, at(a, 1.08)*1.04], .044, .036, FL_DRIFT[i % 3], n=9, groove=.16, tip=False)
        painted(mb, M_BONE, lambda: ball(mb, R, at(a, 1.08)*1.04+Vector((0, 0, .02)), .048, TUSK, n=8))
        for k in range(L3(9, 0, 0)): p = at(a+.20, .08+.10*k)*1.04; cord(mb, [p+Vector((-.014, -.006, .008)), p+Vector((.014, .006, -.008))], .0055, '#4A3424')
    fl_candle(mb, R, 0, -.03, .12, .075, .20)
    cord(mb, [Vector((math.cos(a)*.27, math.sin(a)*.27, 1.0)) for a in (6.2832*i/16 for i in range(17))], .042, '#5A3A26')
    fur_ring(mb, R, (0, 0, .99), .27, 90, .13, '#BCB6AE')
    for sg in (-1, 1): woody(mb, R, [(sg*.20, 0, 1.0), (sg*.10, 0, 1.20), (sg*.02, 0, 1.40)], .026, .022, FL_DRIFT[1], n=8, tip=False)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.14, 0, 1.42), (0, 0, 1.41), (.14, 0, 1.42)], (.050, .026, .050), TUSK, seg=3)); fl_lash(mb, (0, 0, 1.40), (1, 0, 0), .040, 4, .010)
    snow_pads(mb, R, 0, 0, .50, 5, .09)
    return mb, [((-.45, -.45, 0), (.45, .45, 1.3), 'rot', 0)]
def floe_ice_niche(R):
    """Nicchia scavata nel ghiaccio, 1,7 m, con una grossa candela su tronchetti e pelliccia."""
    mb = MB()
    for row, (z, hw, dp, h) in enumerate(((.20, .72, .50, .42), (.56, .76, .48, .40), (.92, .70, .44, .40), (1.26, .58, .38, .36))):
        for sg in (-1, 1):
            for k, yy in enumerate((-.14, .26)):
                fl_block(mb, R, (sg*(hw-.14-k*.04), yy, z), .34+R.uniform(-.04, .05), dp*.86, h, .86)
        for x in (-.26, .05, .30): fl_block(mb, R, (x, .44, z), .40, .24, h, .9)
    for x, y, w, z in ((-.30, .02, .52, 1.50), (.24, .08, .56, 1.54), (0, .30, .60, 1.46), (-.02, -.06, .40, 1.62)):
        fl_block(mb, R, (x, y, z), w, .52, .30, .72)
        fl_cushion(mb, R, (x, y-.02, z+.17), w*.95, .50, .16, '#EEF2F8')
    with tint(mb, '#C8B89C'): sheet(mb, lambda u, v: Vector((lerp(.42, -.42, u)*(1-.35*v*v), .30-.08*math.sin(math.pi*u), lerp(.02, 1.20, v))), L3(10, 7, 4), L3(8, 5, 3), PLASTER, lambda u, v: 1.45-.75*v)
    for k in range(3):
        z = .06+.085*k
        for s_ in (-1, 1):
            if k % 2: woody(mb, R, [(s_*.22, -.40, z), (s_*.23, .12, z)], .048, .044, FL_DRIFT[k], n=9, groove=.18, tip=False)
            else: woody(mb, R, [(-.40, -.14+s_*.20, z), (.40, -.14+s_*.20, z)], .048, .044, FL_DRIFT[(k+1) % 3], n=9, groove=.18, tip=False)
    pelt(mb, R, lambda u, v: Vector((lerp(-.25, .25, u)*(.5+.5*v), -.38-.06*(1-v), lerp(.04, .29, v))), '#C8C0B4', k=5, h=.09)
    fl_candle(mb, R, 0, -.12, .29, .16, .36)
    shards(mb, R, 0, 0, .86, 11, .34); snow_pads(mb, R, 0, -.05, .80, 7, .14)
    return mb, [((-.85, -.3, 0), (.85, .6, 1.6), 'rot', 0)]
FLOE_LIGHTS = {n_: no_skirt(f_) for n_, f_ in (("floe_great_brazier", floe_great_brazier), ("floe_oil_lamp", floe_oil_lamp), ("floe_ice_lantern", floe_ice_lantern), ("floe_hide_lantern", floe_hide_lantern), ("floe_ice_niche", floe_ice_niche))}
