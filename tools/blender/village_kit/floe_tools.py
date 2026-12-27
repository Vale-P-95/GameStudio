# ---------- The Floe: attrezzi di mestiere (tavola concept 179): rastrelliera di arpioni, sega da ghiaccio, coltelli, ascia e punteruoli, trivella a elica
ICE_BLADE, FT_NAVY, TAN, FL_TEAL = ('#7FC4E6', '#A8DCF2', '#5AA6D2'), '#24365E', '#B08A50', '#3FA878'
def blade_flat(mb, R, pts, t=.035, col=None, slot=None):
    """Lama piatta: contorno pts nel piano XZ, spessore t con lo spigolo smussato verso il filo."""
    n = len(pts); c = Vector((sum(p[0] for p in pts)/n, 0, sum(p[1] for p in pts)/n)); o = getattr(mb, 't', None); mb.t = None
    def go():
        for sg in (-1, 1):
            O = [Vector((x, 0, z)) for x, z in pts]; I = [c.lerp(v, .78)+Vector((0, sg*t, 0)) for v in O]; mid = c+Vector((0, sg*t*1.25, 0))
            for i in range(n):
                j = (i+1) % n; k = R.uniform(.82, 1.18); base = hx(col or R.choice(ICE_BLADE))
                for f, q in (((O[i], O[j], I[j], I[i]), 1.18), ((I[i], I[j], mid), .92)):
                    f = list(f); normal = (f[1]-f[0]).cross(f[2]-f[0]); f = f if normal.y*sg > 0 else f[::-1]
                    mb.add(f, [tuple(range(len(f)))], [uv(PLASTER, .2+.1*v, .3+.1*v) for v in range(len(f))], [tuple(a*k*q for a in base)]*len(f), mat=M_ICE if slot is None else slot, smooth=False)
    go(); mb.t = o
def grip(mb, R, a, b, r=.04):
    """Impugnatura fasciata di cuoio blu con due giri chiari."""
    a, b = Vector(a), Vector(b); d = b-a
    woody(mb, R, [a, a+d*.5, b], r, r*.92, '#8A6A46', n=9, groove=.08, tip=False)
    fl_lash(mb, a+d*.5, d, r*1.08, 9, r*.20, FT_NAVY); fl_lash(mb, a+d*.5, d, r*1.22, 2, r*.16, TAN)
def fl_tuft(mb, R, p, d, s=.14):
    """Ciuffo di pelo in punta al manico."""
    p, d = Vector(p), Vector(d).normalized()
    for i in range(L3(26, 10, 4)):
        e = d+Vector((R.gauss(0, .45), R.gauss(0, .45), R.gauss(0, .45))); col = R.choice(('#D8D2C2', '#C4BBA8', '#E8E4D8'))
        with tint(mb, col): limb(mb, R, [p, p+d*s*.4+e*s*.25, p+e.normalized()*s*R.uniform(.7, 1.1)], lambda t: s*.11*(1-t)+.004, col, n=5, groove=.15, twist=0)
def head(mb, R, z, kind):
    """Testa di arpione sopra z: punta di ghiaccio, d'osso con anima di ghiaccio o d'osso a barbe."""
    if kind == 'ice':
        blade_flat(mb, R, [(-.075, z), (-.15, z+.10), (-.09, z+.14), (0, z+.56), (.09, z+.14), (.15, z+.10), (.075, z)], .035)
    else:
        blade_flat(mb, R, [(-.045, z), (-.075, z+.09), (-.19, z+.04), (-.10, z+.22), (-.09, z+.34), (0, z+.60), (.09, z+.34), (.10, z+.22), (.19, z+.04), (.075, z+.09), (.045, z)], .03, '#E6DCC4', M_BONE)
        if kind == 'core': blade_flat(mb, R, [(-.03, z+.13), (-.035, z+.30), (0, z+.44), (.035, z+.30), (.03, z+.13)], .042)
def floe_spear_rack(R):
    """Rastrelliera di tronchi, 2,4 m, con quattro arpioni, pelle appesa, sacchetto, corda e ghiacci ai piedi."""
    mb = MB()
    for x in (-1.15, 1.15):
        for sg in (-1, 1): woody(mb, R, [(x+sg*.03, sg*.48, -.08), (x, sg*.14, .62), (x, -sg*.20, 1.28)], .12, .095, '#8A6A46' if sg < 0 else '#6E5236', n=11, groove=.24, tip=False)
        fl_lash(mb, (x, 0, .97), (1, 0, 0), .15, 5, .03, FT_NAVY); fl_lash(mb, (x, 0, .97), (0, 0, 1), .15, 3, .026, TAN)
    for z, y in ((1.04, -.05), (.42, -.22)):
        woody(mb, R, [(-1.42, y, z), (0, y, z-.01), (1.42, y, z+.02)], .085 if z > 1 else .065, .08 if z > 1 else .06, '#8A6A46', n=10, groove=.2, frost=.25, tip=False)
    for i, (x, kind, cord_) in enumerate(((-.72, 'core', TAN), (-.24, 'ice', TAN), (.24, 'core', FL_TEAL), (.70, 'bone', FT_NAVY))):
        a = Vector((x+.20, -.52, .0)); b = Vector((x-.04, -.05, 1.60+.06*(i % 2)))
        woody(mb, R, [a, a.lerp(b, .5)+Vector((R.uniform(-.02, .02), 0, 0)), b], .040, .032, R.choice(('#8A6A46', '#A8906A', '#C8B898')), n=9, groove=.10, tip=False)
        fl_lash(mb, (a.x*.35+b.x*.65, a.y*.35+b.y*.65, 1.07), b-a, .055, 4, .014, TAN); fl_lash(mb, b-(b-a).normalized()*.06, b-a, .045, 6, .012, cord_)
        with put(mb, b.x, b.y, 0): head(mb, R, b.z-.02, kind)
        if i < 2: fur_charm(mb, R, (b.x+.02, b.y-.06, b.z-.18), .45)
        if kind == 'core' and cord_ == FL_TEAL: cord(mb, sag((b.x, b.y-.06, b.z-.05), (b.x+.05, b.y-.12, b.z-.55), .04), .012, FL_TEAL)
    pelt(mb, R, lambda u, v: Vector((-1.15+(u-.5)*.55*(1-.35*(1-v)), -.34+.10*v, .20+.72*v-.05*math.sin(math.pi*u))), '#D2C6AE', k=9, h=.16)
    sack(mb, R, -.92, -.48, .55, '#B8A47E')
    for k_ in range(3): cord(mb, [Vector((-1.62+math.cos(a)*(.20-.04*k_), -.42+math.sin(a)*(.14-.03*k_), .02+.02*k_)) for a in (6.2832*i/14 for i in range(15))], .022, TAN)
    for x, y, h in ((1.45, -.35, .34), (1.30, -.50, .20), (1.55, -.12, .24), (-.72, -.62, .30)): ice_spike(mb, R, (x, y, -.06), h, h*.42, (R.uniform(-.2, .2), R.uniform(-.2, .2)), zr=(-.2, h*1.2))
    with put(mb, .62, -.72, .03, 25, -90): head(mb, R, -.3, 'bone')
    return mb, [((-1.3, -.55, 0), (1.3, .5, 1.3), 'rot', 0)]
def floe_ice_saw(R):
    """Sega da ghiaccio appoggiata a due blocchi: lama di ghiaccio dentata di 1,6 m, dorso d'osso, impugnatura fasciata."""
    mb = MB()
    for x, rz in ((-.15, 8), (.85, -12)): 
        for sg in (-1, 1): d = polar(1, rz+90, 0)*sg; ice_block(mb, R, Vector((x, .05, .17))+d*.105, polar(1, rz, 0)*sg, d, Vector((0, 0, 1)), .52, .21, .34)
    pts = [(-.45, .62)]+[(-.45+i*.11, .34+(.095 if i % 2 else 0)) for i in range(1, 14)]+[(1.24, .44), (1.02, .60), (.3, .66)]
    with put(mb, 0, -.02, 0): blade_flat(mb, R, pts, .03)

    with tint(mb, '#A8855E'): plank(mb, R, (-.52, -.02, .52), (.24, .085, .34), long=0)
    knob(mb, R, (-.42, -.075, .66), (.05, -.075, .68), .028); knob(mb, R, (-.50, -.075, .40), (-.50, -.075, .66), .026)
    grip(mb, R, (-.62, -.02, .54), (-1.02, -.02, .50), .06); woody(mb, R, [(-1.02, -.02, .50), (-1.18, -.02, .44), (-1.26, -.02, .36)], .065, .05, '#8A6A46', n=9, tip=False); fl_tuft(mb, R, (-1.26, -.02, .36), (-.7, 0, -.7), .22)
    for x, y in ((-1.0, .15), (1.25, -.2)): snow_heap(mb, R, x, y, .35, .25, .09, R.uniform(0, 180))
    ice_floor(mb, R, 1.1, .6, 11, 0, 0, (.2, .4))
    return mb, [((-.5, -.2, 0), (1.15, .3, .66), 'rot', 0)]
def floe_tool_hide(R):
    """Pelle stesa con gli attrezzi: coltello d'osso, ascia di ghiaccio e due punteruoli."""
    mb = MB()
    pelt(mb, R, lambda u, v: Vector(((u-.5)*1.7, (v-.5)*1.0, .035+.012*math.sin(u*9)*math.sin(v*7))), '#A8855E', k=14, h=.05)
    with put(mb, -.35, .22, .075, 8, -90): blade_flat(mb, R, [(0, -.07), (.10, -.09), (.46, -.02), (.52, .05), (.34, .09), (.02, .07)], .018, '#E6DCC4', M_BONE)
    knob(mb, R, (-.66, .18, .10), (-.34, .22, .10), .035); fl_lash(mb, (-.46, .205, .10), (1, .12, 0), .048, 7, .009, FT_NAVY); fl_tuft(mb, R, (-.72, .172, .09), (-1, -.1, 0), .14)
    with put(mb, .40, -.15, .085, -14, -90): blade_flat(mb, R, [(-.05, -.07), (.16, -.15), (.22, -.04), (.20, .12), (.10, .13), (-.05, .06)], .025)
    grip(mb, R, (.02, -.06, .09), (.36, -.14, .09), .038); fl_tuft(mb, R, (.0, -.055, .09), (-1, .25, 0), .13); knob(mb, R, (.34, -.02, .11), (.40, -.24, .11), .028)
    for y, x in ((-.28, -.45), (-.40, -.20)):
        grip(mb, R, (x-.18, y+.05, .08), (x+.04, y, .08), .030); fl_tuft(mb, R, (x-.20, y+.055, .08), (-1, .2, 0), .09)
        cord(mb, [Vector((x+.04, y, .08)), Vector((x+.20, y-.035, .065))], .016, '#3A4250'); cord(mb, [Vector((x+.20, y-.035, .065)), Vector((x+.30, y-.058, .05))], .007, '#3A4250')
    for x, y in ((.85, .35), (-.82, -.38)): ice_spike(mb, R, (x, y, -.04), .16, .07, (R.uniform(-.2, .2), R.uniform(-.2, .2)), zr=(-.1, .2))
    return mb, []
def floe_ice_auger(R):
    """Trivella da ghiaccio piantata: asta di legno, traversa a T fasciata e quattro spire di ghiaccio."""
    mb = MB()
    woody(mb, R, [(0, 0, .02), (0, 0, .55), (0, 0, 1.22)], .05, .05, '#8A6A46', n=9, groove=.10, tip=False)
    for k_ in range(4):
        z = .12+.15*k_; o = getattr(mb, 't', None); mb.t = None; m = L3(18, 11, 7); r = .19-.008*k_
        vs = [Vector((math.cos(a)*q, math.sin(a)*q, z+.12*a/6.2832+dz)) for a in (6.2832*i/m for i in range(m+1)) for q, dz in ((.045, .035), (r, 0), (.045, -.02))]
        base = hx(ICE_BLADE[k_ % 3])
        for i in range(m):
            for j, q in ((0, 1.15), (1, .8), (2, .7)):
                a, b = i*3+j, i*3+(j+1) % 3; mb.add([vs[a], vs[b], vs[b+3], vs[a+3]], [(0, 1, 2, 3)], [uv(PLASTER, .3+.1*v, .4) for v in range(4)], [tuple(c*q for c in base)]*4, mat=M_ICE, smooth=False)
        mb.t = o
    for z, rr in ((.80, .085), (1.02, .07)):
        with tint(mb, '#A88A60'): lathe(mb, [(0, 0, .8), (rr, .01, 1), (rr, .09, 1), (0, .10, 1.1)], PLASTER, (0, 0, z), n=L3(12, 9, 6))
    woody(mb, R, [(-.34, 0, 1.24), (0, 0, 1.25), (.34, 0, 1.23)], .062, .058, '#8A6A46', n=10, tip=False); fl_lash(mb, (0, 0, 1.24), (1, 0, 0), .075, 5, .016, TAN)
    fur_charm(mb, R, (.10, -.08, 1.19), .42); fl_tuft(mb, R, (0, 0, 1.19), (0, -1, -.2), .11); cord(mb, sag((.03, -.09, 1.18), (.09, -.12, .86), .03), .010, FL_TEAL)
    for i in range(L3(10, 6, 3)): a = R.uniform(0, 6.28); q = R.uniform(.2, .45); h = R.uniform(.06, .18); ice_spike(mb, R, (math.cos(a)*q, math.sin(a)*q, -.04), h, h*.55, (R.uniform(-.6, .6), R.uniform(-.6, .6)), zr=(-.1, h*1.2))
    ice_floor(mb, R, .42, .42, 8, 0, 0, (.16, .3))
    return mb, [((-.2, -.2, 0), (.2, .2, 1.3), 'rot', 0)]
FLOE_TOOLS = {n_: no_skirt(f_) for n_, f_ in (("floe_spear_rack", floe_spear_rack), ("floe_ice_saw", floe_ice_saw), ("floe_tool_hide", floe_tool_hide), ("floe_ice_auger", floe_ice_auger))}
