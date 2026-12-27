"""Vita quotidiana nelle stanze (D-055, zero crediti): cerca da solo i ripiani liberi, sotto i mobili e i bordi del pavimento, e ci posa
piccoli oggetti adatti alla stanza. Niente compenetrazioni: ogni posto e' provato con raggi. Eseguito da hollow_plains_interiors.py."""
# ---------- pezzi piccoli
def sheets(mb, R, x, y, z, k=3, col=None):
    """Fogli sparsi e un po' arricciati, con righe scritte."""
    for i in range(k):
        a, b = R.uniform(.13, .17), R.uniform(.18, .23)
        with put(mb, x+R.uniform(-.025, .025), y+R.uniform(-.025, .025), z+.002+.0025*i, R.uniform(-40, 40)):
            with tint(mb, col or R.choice((PAPER, '#DCC79A', '#EFE3C4'))): sheet(mb, lambda u, v: Vector((a*(u-.5), b*(v-.5), .016*abs(2*u-1)**4*abs(2*v-1)**2)), 6, 6, PLASTER, 1., lambda u, v: (.1+.3*u, .1+.3*v))
            if i == k-1: [box(mb, R, (-a*.02, b*(.34-.10*q), .0022), (a*R.uniform(.5, .76), .0035, .0008), '#4A3A30', bev=.0003) for q in range(7)]
def quill(mb, R, x, y, z):
    turn(mb, [(0, 0, .6), (.030, 0, .7), (.034, .018, 1), (.024, .040, .9), (.014, .046, 1), (.017, .056, 1), (.009, .056, .6), (.008, .040, .3), (0, .040, .3)], '#3E4A5E', (x, y, z), PLASTER, 14); a = R.uniform(0, 6.28); P = [(x, y, z+.045), (x+.02*math.cos(a), y+.02*math.sin(a), z+.12), (x+.055*math.cos(a), y+.055*math.sin(a), z+.22)]; tube(mb, P, .002, .001, CREAM, 5, PLASTER, 3)
    with tint(mb, '#F2EAD8'): [mb.add([P[1], tuple(lerp(P[1][i], P[2][i], .5)+s_*q for i, q in enumerate((-.018*math.sin(a), .018*math.cos(a), -.004))), P[2]], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .4, .4)]*3, [.9, 1., 1.], smooth=False) for s_ in (-1, 1)]
def folded(mb, R, x, y, z, w=.28, d=.22, k=3, cols=(LINEN, '#A8453A', '#4E6A8A', '#C9A05A', '#6E8450')):
    """Panni piegati uno sull'altro, con la piega tonda davanti."""
    for i in range(k):
        h = R.uniform(.022, .034); c = R.choice(cols); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
        with put(mb, x+R.uniform(-.01, .01), y+R.uniform(-.01, .01), z, R.uniform(-6, 6)):
            for q in range(2): soft(mb, (0, .004*q, h*q/2), (w-.008*q, d-.012*q, h*.56), c, 7, .02, 24, 6, PLASTER)
        mb.cls = o; z += h
def nails(mb, R, x, y, z, k=11, L=.045):
    for _ in range(k): px, py, a = x+R.gauss(0, .035), y+R.gauss(0, .028), R.uniform(0, 6.28); rod(mb, (px, py, z+.003), (px+L*math.cos(a), py+L*math.sin(a), z+.003), .0024, '#6A6866', .0008, 5); turn(mb, [(0, 0, .8), (.006, .001, 1), (0, .004, 1)], '#6A6866', (px, py, z), PLASTER, 6)
def curls(mb, R, x, y, z, w=.3, k=16, col='#E0B67A'):
    """Trucioli arricciati di pialla."""
    for _ in range(k):
        r, L, a = R.uniform(.012, .026), R.uniform(.018, .040), R.uniform(0, 6.28); px, py = x+R.gauss(0, w*.32), y+R.gauss(0, w*.32); t = R.uniform(3.6, 8.5)
        with put(mb, px, py, z+r, math.degrees(a)), tint(mb, R.choice((col, '#D2A264', '#EAC892'))):
            f = lambda u, v: Vector((L*(v-.5)+.35*L*u, r*(1-.45*u)*math.cos(t*u), r*(1-.45*u)*math.sin(t*u))); [sheet(mb, f, 9, 1, W_PAINT[1], lambda u, v: .82+.18*u, lambda u, v: (.1+.2*u, .1+.6*v), flip=fl) for fl in (False, True)]
def mallet(mb, R, x, y, z, a=0):
    with put(mb, x, y, z, a): rod(mb, (-.15, 0, .022), (.10, 0, .034), .012, '#A9763F', .010, 8, W_PAINT[1]); box(mb, R, (.12, 0, .036), (.075, .13, .072), '#8A5C36', 1, bev=.010)
def chisel(mb, R, x, y, z, a=0):
    with put(mb, x, y, z, a): rod(mb, (-.11, 0, .014), (-.01, 0, .014), .013, '#B07A44', .011, 9, W_PAINT[1]); rod(mb, (-.012, 0, .014), (.002, 0, .014), .012, BRASS, n=9); box(mb, R, (.065, 0, .009), (.13, .020, .005), STEEL, bev=.001)
def coil(mb, R, x, y, z, r=.11, col='#C9A46A'):
    """Matassa di corda con il capo lento."""
    P = [(x+(r+.012*math.sin(i*1.7))*math.cos(i*.52), y+(r+.010*math.cos(i*2.3))*math.sin(i*.52), z+.012+.010*(i*.52/6.283)) for i in range(49)]; tube(mb, P, .0105, col=col, n=6, reg=THATCH, k=1); a = 48*.52; tube(mb, [P[-1], (x+(r+.07)*math.cos(a+.3), y+(r+.07)*math.sin(a+.3), z+.03), (x+(r+.13)*math.cos(a+.7), y+(r+.13)*math.sin(a+.7), z+.011), (x+(r+.17)*math.cos(a+1.2), y+(r+.17)*math.sin(a+1.2), z+.011)], .0100, col=col, n=6, reg=THATCH)
def veg(mb, R, x, y, z, k=5):
    for i in range(k):
        px, py = x+R.gauss(0, .055), y+R.gauss(0, .05); q = R.randrange(3)
        if q == 0: soft(mb, (px, py, z), (.068, .068, .060), '#C98A4A', 2, .04, 12, 8); rod(mb, (px, py, z+.055), (px+.008, py, z+.082), .004, '#D9B87A', .001, 5, THATCH)
        elif q == 1: soft(mb, (px, py, z), (.085, .062, .054), '#A9835A', 2.2, .10, 10, 7)
        else: a = R.uniform(0, 6.28); rod(mb, (px, py, z+.016), (px+.13*math.cos(a), py+.13*math.sin(a), z+.008), .017, '#D9752E', .003, 9, PLASTER); [rod(mb, (px, py, z+.016), (px-.05*math.cos(a+t), py-.05*math.sin(a+t), z+.02), .003, '#7E9A4A', .001, 4, PLASTER) for t in (-.4, 0, .4)]
def leaf_to(mb, R, p, q, cols):
    """Fogliolina dal punto p al punto q."""
    d = q-p; t = d.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > 1e-6 else Vector((1, 0, 0)); w = d.length*.28
    with tint(mb, R.choice(cols)): mb.add([p, p+d*.5+t*w, q, p+d*.5-t*w], [(0, 1, 2, 3)], [uv(PLASTER, *g) for g in ((.4, .3), (.5, .4), (.4, .5), (.3, .4))], [.65, .95, 1., .95], mat=1, smooth=False)
def herb_pile(mb, R, x, y, z, k=9, col=None):
    for i in range(k):
        a = .5+R.gauss(0, .16); c = col or R.choice(('#7E9A4A', '#94AC58', '#8A7AAE')); p, q = Vector((x-.10*math.cos(a), y-.10*math.sin(a), z+.004)), Vector((x+.10*math.cos(a), y+.10*math.sin(a), z+.012+.01*R.random())); rod(mb, p, q, .0022, '#8A8450', .0012, 4, PLASTER); [leaf_to(mb, R, p.lerp(q, t), p.lerp(q, t)+Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), .008)), (c,)) for t in (.45, .6, .72, .85, .97)]
    tube(mb, [(x-.06*math.cos(.5)+.014*math.cos(t), y-.06*math.sin(.5)+.014*math.cos(t), z+.010+.012*math.sin(t)) for t in (0, 1.2, 2.4, 3.6, 4.8, 6.0)], .0025, col='#C9A46A', n=5, reg=PLASTER)
def mortar(mb, R, x, y, z):
    turn(mb, [(0, 0, .6), (.045, 0, .7), (.050, .012, .9), (.040, .022, .8), (.066, .080, 1), (.070, .092, 1.05), (.058, .092, .8), (.040, .040, .4), (0, .034, .35)], '#A8A49C', (x, y, z), PLASTER, 20, sm=1); rod(mb, (x-.02, y, z+.045), (x+.075, y+.02, z+.150), .010, '#B5B0A6', .013, 9, PLASTER); soft(mb, (x, y, z+.034), (.075, .075, .016), '#8A9A4E', 2, .1, 10, 5)
def leaves_dry(mb, R, x, y, z, k=7): [leaf_to(mb, R, Vector((px, py, z+.003)), Vector((px+.05*math.cos(a), py+.05*math.sin(a), z+.010)), ('#B98A3E', '#A8663A', '#8A7A3E')) for px, py, a in ((x+R.gauss(0, .10), y+R.gauss(0, .10), R.uniform(0, 6.28)) for _ in range(k))]
def pebbles(mb, R, x, y, z, k=8): [boulder(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .08), z), (q, q*.8, q*.6), .2) for q in (R.uniform(.012, .034) for _ in range(k))]
def key_(mb, R, x, y, z):
    with put(mb, x, y, z+.004, R.uniform(0, 360)): ring_rod(mb, (0, 0, 0), .016, .003, BRASS, 12, 'z'); rod(mb, (.016, 0, 0), (.075, 0, 0), .003, BRASS, n=6); [box(mb, R, (.060+.012*i, .008, 0), (.005, .014, .003), BRASS, bev=.0005) for i in range(2)]
# (funzione, raggio d'appoggio, altezza)
_T = dict(stub=(lambda m, R, x, y, z: stub(m, R, x, y, z, R.uniform(.04, .10)), .045, .14), candle=(lambda m, R, x, y, z: candle(m, R, x, y, z, .13), .075, .24), tankard=(lambda m, R, x, y, z: tankard(m, R, x, y, z, R.uniform(0, 360), R.random() < .5), .075, .14), plate=(lambda m, R, x, y, z: plate(m, R, x, y, z, .10, R.choice((PEWTER, '#9A6E46', '#B9764E')), R.choice(('bones', 'stew', 'cheese', None))), .11, .07),
    jug=(lambda m, R, x, y, z: jug(m, R, x, y, z, R.choice(('#6E4A34', '#4F6A86', '#8A5A3A', '#6E7E4E')), R.uniform(.18, .24), R.uniform(0, 360)), .11, .27), apple=(lambda m, R, x, y, z: [feast(m, R, z, (('apple', x+.04*i, y+.03*(i % 2)),)) for i in (-1, 1)], .09, .09), loaf=(lambda m, R, x, y, z: feast(m, R, z, (('loaf', x, y, R.uniform(-20, 20)),)), .19, .13), knife=(lambda m, R, x, y, z: knife(m, R, x, y, z, R.uniform(0, 360)), .12, .03), spoon=(lambda m, R, x, y, z: spoon(m, R, x, y, z, R.uniform(0, 360)), .09, .03),
    books=(lambda m, R, x, y, z: [book(m, R, x, y, z+.045*i, R.choice(('#6E3A34', '#3E5A6E', '#5E6A3E', '#8A6A34')), (.21-.02*i, .15-.01*i, .042), R.uniform(-25, 25)) for i in range(R.choice((1, 2, 3)))], .14, .16), sheets=(sheets, .15, .03), quill=(quill, .05, .24), coins=(coins, .07, .03), crumbs=(crumbs, .09, .02), key=(key_, .08, .02), folded=(folded, .18, .12), nails=(nails, .10, .02), shavings=(curls, .10, .06), mallet=(lambda m, R, x, y, z: mallet(m, R, x, y, z, R.uniform(0, 360)), .17, .09), chisel=(lambda m, R, x, y, z: chisel(m, R, x, y, z, R.uniform(0, 360)), .13, .03),
    coil=(coil, .15, .06), veg=(veg, .13, .10), herbs=(herb_pile, .12, .04), mortar=(mortar, .075, .17), bottle=(lambda m, R, x, y, z: [bottle(m, x+.05*i, y+.02*i, z, R.choice(('#5E8A4A', '#4F7A9A', '#A9763F', '#7A4A6E')), R.uniform(.14, .22), .034) for i in (-1, 1)], .10, .24), jar=(lambda m, R, x, y, z: jar(m, x, y, z, R.choice(('#B08A5E', '#8A5A3A', '#5E7E86', '#C9B088')), R.uniform(.13, .20), .065, .6), .075, .22), bowl=(lambda m, R, x, y, z: bowl(m, x, y, z, .10, R.choice(('#9A6E46', '#4A6A9A', '#B9764E')), R.choice(('#C98A4A', '#8A9A4E', '#E6D8B8'))), .11, .10),
    straw=(lambda m, R, x, y, z: scatter_straw(m, R, x-.16, x+.16, y-.16, y+.16, 22, z+.002), .16, .02), leaves=(leaves_dry, .14, .02), pebbles=(pebbles, .12, .03), flour=(lambda m, R, x, y, z: dust(m, R, x, y, z+.0012, .30, .24, '#F4E8D2', '#A8703A', 150), .15, .02), logs=(lambda m, R, x, y, z: [log(m, R, (x-.20, y+q, z+.045+h_), (x+.20, y+q+.02, z+.045+h_), .042, wob=.2) for q, h_ in ((-.06, 0), (.05, 0), (0, .075))], .22, .17), boots=(lambda m, R, x, y, z: boots(m, R, x, y, z, R.choice(('#5E3E2A', '#6E4430')), R.uniform(0, 360)), .17, .34), bucket=(lambda m, R, x, y, z: merge(m, p_bucket(R, .14, .25, R.choice((None, '#8FB0B8'))), x, y, z, R.uniform(0, 360)), .18, .42), sack=(lambda m, R, x, y, z: merge(m, p_basket(R, .16, .18, None), x, y, z), .19, .30), rag=(lambda m, R, x, y, z: folded(m, R, x, y, z, .22, .17, 1), .14, .05))
CLOTHY = {'folded', 'rag', 'coil', 'books'}
# tema: (cose sui ripiani, cose per terra)
THEMES = dict(
    bakery=('flour loaf knife bowl jar crumbs spoon stub rag jug flour'.split(), 'flour straw crumbs bucket sack logs'.split()), store=('stub jar bottle coil rag veg key jug bowl'.split(), 'straw pebbles coil sack bucket veg'.split()), inn=('tankard plate stub jug coins crumbs bottle tankard apple rag'.split(), 'straw crumbs logs bucket'.split()), bed=('books candle folded sheets jug apple bowl key rag'.split(), 'boots folded straw books leaves'.split()),
    herbs=('herbs mortar bottle jar sheets books stub herbs knife bowl quill'.split(), 'leaves sack straw books bucket leaves'.split()), wood=('shavings mallet chisel nails sheets tankard stub shavings rag coil'.split(), 'shavings shavings nails logs coil sack bucket shavings'.split()), clay=('bowl jar jug rag stub spoon bowl sheets'.split(), 'pebbles bucket straw rag sack'.split()), dye=('bowl jar folded bottle stub sheets folded coil'.split(), 'folded bucket sack leaves'.split()), scribe=('books sheets quill stub books key candle coins'.split(), 'books sheets leaves'.split()), guard=('tankard plate stub key coins sheets knife bottle'.split(), 'straw boots logs bucket pebbles coil'.split()))
THEME_OF = dict(bakery='bakery', bakery_cellar='store', bakery_loft='bed', inn_common='inn', inn_cellar='store', inn_landing='bed', inn_guest='bed', inn_attic='store', herbalist='herbs', herbalist_cellar='store', cartwright='wood', potter='clay', potter_cellar='clay', dyer='dye', dyer_attic='dye', tithe_barn='store', barn_cellar='store', cooperage='wood', gate_room='guard', bell_base='store', bell_ringer='guard', keep_undercroft='guard', keep_archive='scribe')
TONE = {}                                                                                                # stanza: (muri, soffitto) moltiplicatori del colore, riempita dalle revisioni
FEW = {}                                                                                            # stanza: quanti oggetti sciolti al massimo, contando quelli scelti a mano
def settle(rm, R, tops=26, floors=20):
    """Posa gli oggetti piccoli nei posti liberi. Ritorna quanti ne ha messi."""
    from mathutils.bvhtree import BVHTree
    gather(rm); A, B_ = THEMES[THEME_OF.get(rm.name, 'store')]; vs, fs, own = [], [], []
    for g in GROUPS:
        m = rm.g[g]; k = len(vs); vs += m.v; q = [f for f, s in zip(m.f, m.m) if s != 1 or True]; fs += [[k+i for i in f] for f in q]; own += [(g, i) for i, _ in enumerate(q)]
    T = BVHTree.FromPolygons(vs, fs); dn, up = Vector((0, 0, -1)), Vector((0, 0, 1)); X = [v.x for v in vs]; Y = [v.y for v in vs]; bx = (min(X)+.1, max(X)-.1, min(Y)+.1, max(Y)-.1); done, count, more = [], [0, 0], 0; way = []; seen = {}; most = dict(stub=2, candle=1, jar=3, bowl=2, tankard=4, books=2, jug=2, bucket=2, basket=2, logs=2)
    for key in ('ramp', 'stair'):
        if key in rm.info: p0, p1, w = rm.info[key]; way.append((Vector(p0), Vector(p1), w/2+.12))
    gates = [Vector((e['at'][0], -e['at'][2])) for e in rm.exits]; gates.append(Vector((rm.info['spawn'][0], -rm.info['spawn'][2]))) if 'spawn' in rm.info else None
    def on_way(p):
        if any(x0 < p.x < x1 and y0 < p.y < y1 for x0, x1, y0, y1 in getattr(rm, 'sgombro', ())): return True      # pianerottoli: niente oggetti fra i piedi
        for a, b, w in way:
            d = (b-a).to_2d(); t = max(-.1, min(1.1, (p.to_2d()-a.to_2d()).dot(d)/d.length_squared)); 
            if (a.to_2d()+d*t-p.to_2d()).length < w: return True
        return False
    def free(p, r, h):
        if any((p.to_2d()-q.to_2d()).length < r+s+.015 and abs(p.z-q.z) < .3 for q, s in done) or on_way(p): return False
        for i in range(10):
            a = .6283*i; o = p+Vector((r*math.cos(a), r*math.sin(a), 0)); hit = T.ray_cast(o+up*.04, dn, .09)
            if hit[0] is None or abs(hit[0].z-p.z) > .009 or T.ray_cast(o+up*.012, up, h)[0] is not None: return False
            for z in (.02, h*.6):
                if T.ray_cast(p+up*z, (o-p).normalized(), r+.012)[0] is not None: return False
        return T.ray_cast(p+up*.012, up, h)[0] is None
    for _ in range(9000):
        if count[0] >= tops and count[1] >= floors: break
        x, y = R.uniform(*bx[:2]), R.uniform(*bx[2:]); z = rm.info.get('size', [4, 4, 3])[2]+2.
        for _ in range(7):
            hit = T.ray_cast(Vector((x, y, z)), dn, 9.)
            if hit[0] is None: break
            p, n, i, _d = hit; z = p.z-.03
            if n.z < .97 or p.z > 2.0 or math.hypot(x, y) > getattr(rm, 'within', 99): continue
            g = own[i][0]
            if g == 'Props': continue
            low = p.z < .10
            if low:
                if count[1] >= floors or min((p.to_2d()-q).length for q in gates or [Vector((9, 9))]) < .75: continue
                wall = min(T.ray_cast(p+up*.35, Vector((math.cos(a), math.sin(a), 0)), 3.)[3] or 3. for a in (0, .785, 1.571, 2.356, 3.142, 3.927, 4.712, 5.498))
                W_, D_ = rm.info.get('size', [4, 4, 3])[:2]; edge_ = min(W_/2-abs(p.x), D_/2-abs(p.y)) if rm.info.get('cam') != 'round' else 0.
                if edge_ > .72: wall = 9.
                if wall > .60 and R.random() > .05: continue
                name = R.choice(B_); lim = 1
            elif p.z > .38 and count[0] < tops:
                name = R.choice(A); lim = 0
                if p.z < .62 and name not in CLOTHY: continue                                       # sedie e panche: solo stoffe, corde e libri
            else: continue
            if seen.get(name, 0) >= most.get(name, 5): continue                                      # niente file di candele uguali
            fn, r, h = _T[name]
            if len(rm.loose_items)+more >= FEW.get(rm.name, 999) and name not in ('flour', 'straw', 'crumbs', 'pebbles', 'leaves', 'shavings', 'nails'): continue      # briciole e trucioli sono parte della stanza, il resto si tocca
            if lim and wall > .60 and h > .06: continue                                             # in mezzo alla stanza niente che faccia inciampare
            if free(p, r, h): m_ = rm.g['Base' if g in ('Ceiling',) else g]; n_ = len(getattr(m_, 'props', [])); fn(m_, R, p.x, p.y, p.z); more += len(getattr(m_, 'props', []))-n_; done.append((p.copy(), r)); count[lim] += 1; seen[name] = seen.get(name, 0)+1; break
    rm.info['small_props'] = sum(count); gather(rm); return count
# ---------- stoffe appese con pieghe profonde al posto dei teli piatti
def drape(mb, w, h, col, over=.0, d=.0, folds=3, amp=.03, seed=0):
    """Panno appeso: raccolto sul bordo alto, pieghe che si aprono e si muovono verso il basso."""
    F = folds*1.6; A = lambda v: amp*(.55+.75*(1-v)); X = lambda u, v: w*(u-.5)*(1-.07*math.sin(math.pi*v))+.35*amp*math.sin(u*F*6.283*.5+seed+3*(1-v)); g = lambda u, v: math.sin(u*F*6.283+seed+.7*math.sin(3*(1-v)+seed))+.35*math.sin(u*F*13.1+seed*2+1.5*v)
    f = lambda u, v: Vector((X(u, v), -d-A(v)*(1.25+g(u, v)), -h*(1-v)*(1+.02*math.sin(u*F*6.283+seed+1)))); sh = lambda u, v: .86+.14*math.tanh(-g(u, v))
    with tint(mb, col):
        for fl in (False, True): sheet(mb, f, max(18, int(13*folds)), 9, PLASTER, sh, lambda u, v: (.1+.5*u, .1+.5*v), flip=fl)
        if over: sheet(mb, lambda u, v: Vector((w*(u-.5), lerp(-d-amp*.7, over, v), .012+.004*math.sin(u*9))), 10, 3, PLASTER, 1., lambda u, v: (.1+.5*u, .1+.3*v))
drape = _classed(drape, CLOTH_)
def p_pegs(R, w=.8, hang=((-.2, .32, .95, '#7A4260'), (.2, .30, .90, TEAL))):
    mb = MB(); box(mb, R, (0, -.02, 0), (w, .045, .12), HONEY, 0, bev=.012); n = max(3, round(w/.2))
    for i in range(n): x = -w/2+w*(i+.5)/n; tube(mb, [(x, -.03, 0), (x, -.10, .01), (x, -.14, .05)], .013, .010, OAK, 8); soft(mb, (x, -.142, .040), (.032, .032, .026), OAK, 2, 0, 9, 6, W_PAINT[1])
    for x, wd, L, c in hang: cloak(mb, R, min((-w/2+w*(i+.5)/n for i in range(n)), key=lambda q: abs(q-x)), .02, wd*2.3, L, c)
    return mb
_cup0 = cup
def cup(mb, x, y, z, col='#8C9296', s=1.):
    if s < 1.2: _cup0(mb, x, y, z, col, s); return
    with put(mb, x, y, z, (x*911+y*377) % 360, s=s/1.3): turn(mb, [(0, 0, .6), (.056, 0, .8), (.056, .010, 1), (.049, .018, .85), (.047, .060, .95), (.049, .064, 1.1), (.046, .070, .9), (.044, .112, 1), (.048, .118, 1.1), (.041, .118, .8), (.040, .070, .45), (0, .070, .4)], PEWTER if col in ('#9A9C9C', '#8C9296') else col, reg=PLASTER, n=20); tube(mb, [(.044, 0, .104), (.082, 0, .100), (.090, 0, .066), (.066, 0, .030), (.046, 0, .030)], .0065, col=PEWTER if col in ('#9A9C9C', '#8C9296') else col, n=7)
# ---- stoviglie da primo piano: profili torniti con labbro, piede e manico pieni (Valerio, 22/12: niente oggetti a bassa qualita')
def jar(mb, x, y, z, col=CLAY, h=.24, r=.09, neck=.5, plug=None):
    """Vaso smaltato: piede, ventre, due solchi del tornio, collo e labbro arrotondato."""
    n, s = (18, 1) if h < .16 else (24, 2) if h < .4 else (34, 3); k = r*neck
    turn(mb, [(0, 0, .6), (r*.58, 0, .62), (r*.63, h*.025, .8), (r*.60, h*.06, .85), (r*.95, h*.27, .92), (r, h*.45, 1), (r*.975, h*.52, .98), (r*.955, h*.535, .74), (r*.955, h*.55, .98), (r*.84, h*.67, 1), (k*1.10, h*.79, .90), (k, h*.86, .86), (k*1.10, h*.93, 1), (k*1.24, h*.975, 1.08), (k*1.16, h, 1.1), (k*.92, h*.985, .75), (k*.84, h*.84, .32), (0, h*.78, .22)], col, (x, y, z), PLASTER, n, sm=s, wob=.02)
    if plug: turn(mb, [(k*.92, h*.95, .7), (k*.98, h*1.03, .95), (k*.86, h*1.10, 1.05), (k*.30, h*1.13, 1), (0, h*1.13, 1)], plug, (x, y, z), PLASTER, 16)
def bottle(mb, x, y, z, col='#5E8A4A', h=.22, r=.045):
    """Bottiglia di vetro soffiato con anello al collo, tappo di sughero e filo di spago."""
    turn(mb, [(0, .004, .55), (r*.86, 0, .62), (r, h*.03, .8), (r*1.03, h*.25, 1), (r*1.0, h*.47, 1), (r*.72, h*.60, .95), (r*.38, h*.70, .88), (r*.35, h*.86, 1), (r*.50, h*.89, 1.1), (r*.50, h*.92, 1.1), (r*.38, h*.94, .85), (r*.42, h, 1.1), (r*.28, h, .6)], col, (x, y, z), PLASTER, 18, sm=1); turn(mb, [(r*.30, h*.97, .7), (r*.33, h*1.07, 1), (r*.27, h*1.09, 1.05), (0, h*1.09, 1)], '#C9A06A', (x, y, z), PLASTER, 12); ring_rod(mb, (x, y, z+h*.72), r*.40, r*.05, '#D9C08A', 16)
def bowl(mb, x, y, z, r=.12, col=OAK, fill=None):
    """Ciotola tornita: piede ad anello, parete tonda, bordo pieno."""
    turn(mb, [(0, r*.05, .5), (r*.34, r*.04, .5), (r*.40, 0, .6), (r*.47, r*.01, .72), (r*.46, r*.08, .74), (r*.72, r*.20, .88), (r*.92, r*.42, .97), (r, r*.62, 1.05), (r*.975, r*.665, 1.12), (r*.92, r*.64, 1.0), (r*.84, r*.42, .72), (r*.58, r*.24, .58), (0, r*.17, .55)], col, (x, y, z), PLASTER, 28, sm=1)
    if fill: turn(mb, [(r*.875, r*.50, .82), (r*.70, r*.54, .95), (r*.35, r*.60, 1), (0, r*.62, 1.02)], fill, (x, y, z), PLASTER, 24)
def mug(mb, x, y, z, col='#8E5A3A', s=1.):
    """Tazza di coccio con labbro consumato, fascia smaltata e manico a orecchio."""
    with put(mb, x, y, z, (x*911+y*377) % 360, s=s): turn(mb, [(0, .003, .5), (.034, 0, .55), (.039, .004, .75), (.0365, .010, .82), (.0415, .030, .92), (.0455, .060, 1), (.0450, .074, .98), (.0440, .077, .78), (.0445, .080, 1), (.0450, .098, 1.05), (.0435, .103, 1.12), (.0405, .101, .95), (.0385, .090, .6), (.0370, .030, .38), (0, .024, .34)], col, reg=PLASTER, n=28, sm=1); tube(mb, [(.0425, 0, .084), (.066, 0, .088), (.079, 0, .064), (.070, 0, .038), (.0435, 0, .030)], .0068, .0060, col, 10, PLASTER, 6)
_plate_old = plate
def plate(mb, R, x, y, z, r=.11, col=PEWTER, food=None):
    """Piatto con piede, cavetto, tesa inclinata e filo sul bordo; il cibo resta quello di prima."""
    turn(mb, [(0, .003, .5), (r*.50, .002, .55), (r*.56, 0, .62), (r*.60, .004, .75), (r*.86, .014, .92), (r*.985, .021, 1), (r, .0245, 1.12), (r*.975, .0255, 1.12), (r*.94, .0225, .86), (r*.90, .0205, 1), (r*.68, .0130, .97), (r*.62, .0090, .76), (r*.56, .0078, .86), (0, .0078, .92)], col, (x, y, z), PLASTER, 36)
    if food: _plate_old(mb, R, x, y, z-.0004, r*.62, col, food)
def jug(mb, R, x, y, z, col='#6E4A34', h=.24, a=0):
    """Brocca con becco versatoio e manico spesso schiacciato alle attaccature."""
    with put(mb, x, y, z, a):
        k0 = len(mb.v); r = h*.36; jar(mb, 0, 0, 0, col, h, r, .55); inv = mb.M.inverted()
        for i in range(k0, len(mb.v)):                                                               # becco: il labbro si allunga e si alza dal lato opposto al manico
            p = inv @ mb.v[i]
            if p.z > h*.86 and p.x < 0: q = min(1, (p.z-h*.86)/(h*.12))*max(0, -p.x/max(1e-4, math.hypot(p.x, p.y)))**6; mb.v[i] = mb.M @ Vector((p.x-.045*q*h/.24, p.y*(1-.35*q), p.z+.012*q))
        tube(mb, [(h*.225, 0, h*.90), (h*.36, 0, h*.97), (h*.53, 0, h*.80), (h*.50, 0, h*.52), (h*.335, 0, h*.40)], .0125, .0105, col, 12, PLASTER, 7); [soft(mb, (px*h, 0, pz*h-.011), (d, d*1.2, .026), col, 2, 0, 10, 7) for px, pz, d in ((.250, .90, .024), (.350, .40, .032))]
def loaf(mb, R, x, y, z, s=.24, rz=0, rnd=False):
    """Pagnotta: crosta irregolare e tagli aperti che seguono la curva, con l'orlo tostato e la mollica chiara."""
    e = 2.3; a, b, c = s/2, s*(.95 if rnd else .55)/2, s*.22; col = R.choice(('#C07C36', '#B56C2C', '#CC8C46'))
    top = lambda u, v: c*(1+max(0., 1-abs(u/a)**e-abs(v/b)**e)**(1/e))
    with put(mb, x, y, z, rz):
        soft(mb, (0, 0, 0), (a*2, b*2, c*2), col, e, .02, 28, 16, dark=.50)
        for q in (-.46, 0, .46):
            L, w, t = b*(1.05 if q else 1.25), s*.036, math.radians(62); K = 10; row = []
            for i in range(K+1):
                g = -1+2*i/K; f = max(.06, 1-g*g); m = (q*a+g*L*.5*math.cos(t), g*L*.62*math.sin(t)); row.append([(m[0]-o*w*f*math.sin(t), m[1]+o*w*f*math.cos(t), k*s*(.35+.65*f)) for o, k in ((-1.5, -.012), (-1.05, .022), (-.62, .006), (0, .013), (.62, .006), (1.05, .022), (1.5, -.012))])
            for cc, j0, j1, sh in (('#8E5222', 0, 2, (.8, 1.05, .7)), ('#F0D6A4', 2, 4, (.72, 1.05, .72)), ('#8E5222', 4, 6, (.7, 1.05, .8))):
                n = j1-j0+1; vs = [(u, v, top(u, v)+k) for r_ in row for u, v, k in r_[j0:j1+1]]
                with tint(mb, cc): mb.add(vs, [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(K) for j in range(n-1)], [uv(PLASTER, .2+.6*i/K, .3+.1*j) for i in range(K+1) for j in range(n)], [sh[j] for _ in row for j in range(n)])
