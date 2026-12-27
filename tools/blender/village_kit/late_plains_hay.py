# ---------- Pianure: pagliaio, balle e covone che staccano dal campo. Paglia piu' chiara e fredda dell'erba, piede in ombra
# (colori dei vertici, nessuna texture), corona di fili sciolti alla base. Prende il posto delle versioni di hollow_plains_house_kit.py e farm.py.
# Installa: python3 tools/blender/hollow_plains_hay_install.py
_PH_PALE = ('#DCC07C', '#CBAA62', '#E6D29C', '#BA9850')
_PH_DARK = ('#7A5636', '#66462E', '#8C6840')


def _ph_foot(mb, R, ring, k, out=.55):
    """Fili sciolti al piede. `ring(a)` = punto del bordo all'angolo a: quelli contro il pezzo sono scuri (ombra di contatto), quelli fuori chiari e radi."""
    for i in range(L3(k, k//3, k//9)):
        a = 2.39996*i+R.uniform(-.2, .2); q = R.random()**1.6; near = i % 5 < 2; b = Vector(ring(a)); o_ = Vector((math.cos(a), math.sin(a), 0))
        p = b+o_*(R.uniform(-.06, .05) if near else out*q)+Vector((0, 0, R.uniform(.010, .035)))
        t = a+(R.gauss(0, .9) if near else R.gauss(1.57, 1.0)); d = Vector((math.cos(t), math.sin(t), R.uniform(-.12, .10)))
        L = R.uniform(.12, .22)*L3(1, 1.2, 1.7) if near else R.uniform(.14, .34)*L3(1, 1.2, 1.5)
        lam(mb, p-d*L*.4, d, L, L3(.012 if near else .008, .022, .05), hx(R.choice(_PH_DARK if near else _PH_PALE)), .62 if near else R.uniform(.85, 1.1))


def _ph_grains(mb, R, ring, k, out=.5):
    """Chicchi caduti: rombi gonfi di pochi millimetri, a gruppetti."""
    if C.lod: return
    for i in range(k):
        a = R.choice((.6, 2.7, 4.6))+R.gauss(0, .22); p = Vector(ring(a))+Vector((math.cos(a), math.sin(a), 0))*R.uniform(.12, out)+Vector((0, 0, .016))
        t = R.uniform(0, 6.28); lam(mb, p, Vector((math.cos(t), math.sin(t), .3)), R.uniform(.028, .045), .008, hx('#D9A64E'), 1.05)


_PH_STACK = [(1.12, -.06, .30), (1.31, .16, .50), (1.39, .48, .86), (1.37, .92, 1.), (1.18, 1.42, 1.), (.80, 1.94, 1.), (.36, 2.34, 1.), (.0, 2.50, 1.)]


def _ph_at(z):
    return next((lerp(a[0], b[0], (z-a[1])/max(1e-4, b[1]-a[1])) for a, b in zip(_PH_STACK, _PH_STACK[1:]) if a[1] <= z <= b[1]), 0.)


def _ph_haystack(R):
    """Pagliaio a cupola pettinato verso il basso, palo al centro, piede scuro e paglia sciolta attorno."""
    mb = MB(); sd = R.randint(0, 99)
    with tint(mb, '#FFF8E4'): lathe(mb, _PH_STACK, THATCH, n=L3(24, 12, 7), wob=.13, seed=sd, rep=6)
    log(mb, R, (0, 0, 2.2), (.05, .02, 2.95), .055, .045, wob=.2)
    for hem, top, k in ((.10, .84, L3(110, 26, 0)), (.84, 1.84, L3(92, 24, 0)), (1.84, 2.42, L3(38, 8, 0))):     # paglia pettinata: fitta all'orlo di ogni giro
        for i in range(k):
            t = R.random(); z = lerp(hem+.10, top, t*t if i % 3 == 0 else t); a = R.uniform(0, 6.28); r = _ph_at(z)+.045; o_ = Vector((math.cos(a), math.sin(a), 0))
            slope = (_ph_at(max(0, z-.25))-_ph_at(z))/.25+.16; side = Vector((-o_.y, o_.x, 0))*R.gauss(0, .16)
            lam(mb, o_*r+Vector((0, 0, z)), o_*slope+side-Vector((0, 0, 1)), R.uniform(.26, .56), L3(.017, .036, .05), hx(R.choice(_PH_PALE)), (.62 if z < .30 else 1.)*R.uniform(.80, 1.08), up=o_)
    ring = lambda a: (1.24*math.cos(a), 1.24*math.sin(a), 0)
    _ph_foot(mb, R, ring, 100, .60); _ph_grains(mb, R, ring, 14); tufts(mb, R, [(1.42, .5)], .6)
    return mb, [((-1.1, -1.1, 0), (1.1, 1.1, 1.5)), ((-.6, -.6, 1.5), (.6, .6, 2.3))]


def _ph_shade(mb, b0, h, low=.44):
    """Scurisce i vertici vicino a terra: l'ombra di contatto sta nel pezzo, non in una texture."""
    for i in range(b0, len(mb.v)):
        q = lerp(low, 1., min(1., max(0., mb.v[i].z/h))**.8); mb.c[i] = tuple(x*q for x in mb.c[i][:3]) if isinstance(mb.c[i], (tuple, list)) else mb.c[i]*q


def _ph_bale(kind):
    w, d = ((.59, .39), (.57, .37))[kind == 'b']
    def ring(a):
        c, s_ = math.cos(a), math.sin(a); k = 1/max(abs(c)/w, abs(s_)/d); return (c*k, s_*k, 0)
    def go(R):
        """Balla legata coi due giri di spago, paglia chiara e fredda, piede in ombra. b = seduta di sbieco, con un angolo sfatto."""
        global L3
        mb = MB(); b0 = len(mb.v); old = L3
        L3 = lambda x, y, z: {230: old(210, 40, 0)}.get(x, old(x, y, z))                                   # meno steli sulle facce: vanno al piede
        try:
            if kind == 'a': bale_block(mb, R, 1.18, .78, .68, '#FFF6DC')
            else:
                with put(mb, 0, 0, .0, 4, 0, -1.5): bale_block(mb, R, 1.14, .74, .64, '#FFF9E8')
                straw_mound(mb, R, .46, -.42, .36, .15)
        finally: L3 = old
        _ph_shade(mb, b0, .30); _ph_foot(mb, R, ring, 84, .42); _ph_grains(mb, R, ring, 12, .4); tufts(mb, R, [(.70, .30)], .5)
        return mb, [((-.59, -.39, 0), (.59, .39, .68), 'rot', 0)]
    return go


def _ph_sheaf(R):
    """Covone in piedi, stretto a meta' dalla legatura: gambi tagliati pari in basso, spighe che si aprono in alto."""
    mb = MB(); b0 = 0
    with tint(mb, '#FFF8E4'): lathe(mb, [(.33, -.03, .40), (.27, .28, .80), (.165, .58, .72), (.235, .86, 1.), (.0, .92, .9)], THATCH, n=L3(14, 9, 6), wob=.12, seed=R.randint(0, 99), rep=2)
    lathe(mb, [(.176, .54, .6), (.205, .58, 1), (.176, .62, .6)], WICK, n=L3(14, 9, 6), rep=2)
    for i in range(L3(70, 16, 6)):                                                                        # gambi del piede
        a = 2.39996*i; o_ = Vector((math.cos(a), math.sin(a), 0)); lam(mb, o_*.17+Vector((0, 0, .54)), o_*.32-Vector((0, 0, 1))+Vector((-o_.y, o_.x, 0))*R.gauss(0, .06), R.uniform(.44, .50), L3(.010, .020, .045), hx(R.choice(_PH_PALE)), R.uniform(.66, .95), up=o_)
    for i in range(L3(76, 18, 7)):                                                                        # spighe
        a = 2.39996*i; q = math.sqrt((i+.5)/L3(76, 18, 7)); o_ = Vector((math.cos(a), math.sin(a), 0)); lam(mb, o_*.20*q+Vector((0, 0, .78)), o_*.62*q+Vector((0, 0, 1)), R.uniform(.26, .42), L3(.014, .028, .055), hx(R.choice(('#E6BE62', '#F0D487', '#D8A94E'))), R.uniform(.85, 1.05), up=o_)
    ring = lambda a: (.31*math.cos(a), .31*math.sin(a), 0)
    _ph_foot(mb, R, ring, 56, .34); _ph_grains(mb, R, ring, 14, .36); tufts(mb, R, [(.42, .2)], .5)
    return mb, [((-.24, -.24, 0), (.24, .24, 1.1))]


SEPOLTI = tuple(SEPOLTI)+("haystack", "sheaf")                                                             # chiusi: la fodera dei rovesci qui non si vede
LATE.update({"haystack": _ph_haystack, "hay_bale_a": _ph_bale('a'), "hay_bale_b": _ph_bale('b'), "sheaf": _ph_sheaf})
