# ---------- riva ovest dei Narrows, flora (tavola narrows-dettagli-4-flora): salicornia, marram, balani, roccia muschiosa, roccia con felci
# Fronte -Y, origine a terra, metri.
from mathutils.bvhtree import BVHTree

FLORA1_GREY, FLORA1_GREY2, FLORA1_WET = '#9A958C', '#85827D', '#4A6890'
FLORA1_SAND = ('#D9B477', '#CFA868', '#E3C58C')


def flora1_ground(mb, R, rx, ry, h, col, pebbles=14, n=28):
    """Chiazza di terra o sabbia dall'orlo irregolare, con ciottoli: lega il pezzo alla riva."""
    n = L3(n, 16, 9); sd = R.uniform(0, 90); V = [Vector((0, 0, h))]; us = [uv(PLASTER, .5, .5)]; cs = [1.04]
    for j, (t, z, sh) in enumerate(((.45, .9, 1.0), (.78, .55, .96), (1., .004, .88))):
        for i in range(n):
            a = 6.2832*i/n; k = t*(1+(.16 if j == 2 else .07)*n3((math.cos(a)*2.3, math.sin(a)*2.3, sd), 1.))
            V.append(Vector((math.cos(a)*rx*k, math.sin(a)*ry*k, h*z+.008*n3((a*3, j, sd), 1.)))); us.append(uv(PLASTER, .5+.45*k*math.cos(a), .5+.45*k*math.sin(a))); cs.append(sh*R.uniform(.93, 1.07))
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(2) for i in range(n)]
    with tint(mb, col): mb.add(V, F, us, cs)
    for _ in range(L3(pebbles, pebbles//2, 0)):
        a, t = R.uniform(0, 6.28), R.uniform(.62, 1.02); s = R.uniform(.03, .075)
        with tint(mb, R.choice(('#A79C8C', '#8C857A', '#C2B29A'))): chunk(mb, R, (math.cos(a)*rx*t, math.sin(a)*ry*t, h*(1-t)*.6+s*.2), (s*1.5, s*1.2, s*.8), fine=False)


def flora1_hit(mb):
    """Funzione (origine, verso) -> (punto, normale verso l'esterno) sulle facce gia' posate."""
    T = BVHTree.FromPolygons([Vector(p) for p in mb.v], [list(f) for f in mb.f])
    def go(o, d):
        p, n, _, _ = T.ray_cast(Vector(o), Vector(d).normalized())
        if p is None: return None, None
        return p, (n if n.dot(Vector(d)) < 0 else -n)
    return go


@contextmanager
def flora1_crag():
    """Facce spaccate e crepe sui massi grandi, solo dentro questo blocco."""
    o = ST_CFG['crag']; ST_CFG['crag'] = True
    try: yield
    finally: ST_CFG['crag'] = o


def flora1_tufts(mb, R, pts, s=1.):
    """Ciuffi d'erba secca e verde al piede."""
    for x, y in pts:
        for _ in range(L3(16, 7, 3)):
            az = R.uniform(0, 6.28)
            blade(mb, R, (x+R.gauss(0, .04), y+R.gauss(0, .04), 0), R.uniform(.12, .34)*s, L3(.022, .036, .07), R.uniform(.2, .8), az, R.choice((0, 1, 2)), .6)
        for _ in range(L3(7, 3, 0)):
            flora1_ribbon(mb, R, (x+R.gauss(0, .04), y+R.gauss(0, .04), 0), R.uniform(0, 6.28), R.uniform(.18, .38)*s, R.uniform(.3, .8), .014, R.choice(('#C9B25C', '#B9A24E', '#8F9A3E')), 3)


def flora1_ribbon(mb, R, p, az, h, bend, w, col, n=5):
    """Foglia d'erba lunga: nastro che sale e si piega in punta, superficie delle foglie."""
    p = Vector(p); d = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-d.y, d.x, 0)); V, sh = [], []
    for i in range(n+1):
        t = i/n; c = p+d*h*bend*t*t*1.1+Vector((0, 0, h*(t*(1.15-.15*t)-bend*.55*t**3))); q = w*(1-t**2.2)+.0015
        V += [c-s*q, c+s*q]; sh += [.55+.65*t]*2
    for i in range(n): fl_tri(mb, [V[2*i], V[2*i+1], V[2*i+3], V[2*i+2]], col, shades=[sh[2*i], sh[2*i]*1.08, sh[2*i+2]*1.08, sh[2*i+2]])


def flora1_stem(mb, R, pts, r, col, n):
    """Fusto carnoso di salicornia: articoli gonfi con la strozzatura fra l'uno e l'altro, punta chiara."""
    b = hx(col); m = len(pts)-1; rings, shade = [], []
    for i, (a, c) in enumerate(zip(pts, pts[1:])):
        k = 1-.3*i/max(1, m); prof = ((0., .62), (.22, 1.), (.72, 1.08), (.96, .72)) if C.lod == 0 else ((0., .7), (.5, 1.05))
        for t, q in prof: rings.append((a.lerp(c, t), r*q*k)); shade.append((.62+.5*(i+t)/(m+1))*(1.1 if q >= 1 else .82))
    d0 = (pts[-1]-pts[-2]).normalized(); rings.append((pts[-1]+d0*r*.45, r*.12)); shade.append(1.3)
    V, cs = [], []; x = None
    for i, (p, q) in enumerate(rings):
        d = (rings[min(i+1, len(rings)-1)][0]-rings[max(i-1, 0)][0]).normalized(); x = (x-d*x.dot(d)).normalized() if x else d.orthogonal().normalized(); y = d.cross(x)
        for k in range(n):
            a = 6.283*k/n; V.append(p+(x*math.cos(a)+y*math.sin(a))*q); cs.append(tuple(min(1, z*shade[i]*(1.1 if k < n/2 else .9)) for z in b))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(rings)-1) for k in range(n)], [uv(PLASTER, .5, .5)]*len(V), cs, mat=2); mb.t = o


def flora1_samphire(R):
    """Salicornia a candelabro che cresce dalla cima di un masso grigio spaccato."""
    mb = MB(); flora1_ground(mb, R, .78, .66, .05, '#B08A52')
    for pos, size, rz, c in (((0, .02, -.04), (.82, .66, .50), 12, FLORA1_GREY), ((-.32, -.12, -.05), (.46, .40, .32), -25, FLORA1_GREY2), ((.34, -.06, -.05), (.48, .42, .36), 38, FLORA1_GREY),
                             ((.06, -.28, -.05), (.36, .26, .22), 5, FLORA1_GREY2), ((.02, .06, .24), (.44, .38, .28), -40, FLORA1_GREY), ((-.05, .30, -.05), (.5, .34, .28), 60, FLORA1_GREY2)):
        with flora1_crag(): st_rock(mb, R, pos, size, rz, cuts=6, col=c, moss=0.)
    hit = flora1_hit(mb)
    n = L3(5, 4, 3); cols = ('#4E8A3A', '#62A044', '#74AC48', '#457C38')
    for k in range(L3(30, 24, 14)):
        a = k*2.4+R.uniform(-.3, .3); t = math.sqrt((k+.5)/L3(30, 24, 14)); p, _ = hit((math.cos(a)*.24*t, math.sin(a)*.18*t+.03, 2), (0, 0, -1))
        base = p-Vector((0, 0, .03)); out = Vector((math.cos(a), math.sin(a), 0))*t
        L = R.uniform(.34, .60)*(1.1-.25*t); seg = L3(6, 4, 2); col = R.choice(cols)
        pts = [base+out*L*(.95*u-.42*u*u)+Vector((R.gauss(0, .008), R.gauss(0, .008), L*(.45*u+.55*u*u if t > .5 else u)*(1-.12*t))) for u in (i/seg for i in range(seg+1))]
        flora1_stem(mb, R, pts, .026, col, n)
        for j in range(L3(R.randint(1, 2), 1, 0)):                                                     # rametti che svoltano in su
            i = R.randint(1, seg-2); side = Vector((-out.y, out.x, 0)).normalized()*R.choice((-1, 1)) if t > .1 else Vector((1, 0, 0))
            b0 = pts[i]; l = R.uniform(.09, .18); b1 = b0+side*l*.55+out*.03+Vector((0, 0, l*.35))
            flora1_stem(mb, R, [b0, b1, b1+side*l*.15+Vector((0, 0, l*.6)), b1+side*l*.18+Vector((0, 0, l*1.15))], .019, col, n)
    for _ in range(L3(26, 8, 0)):                                                                      # muschio nelle fessure
        a = R.uniform(0, 6.28); z = R.uniform(.02, .28); p, nn = hit((math.cos(a)*2, math.sin(a)*2, z), (-math.cos(a), -math.sin(a), 0))
        if p is not None: st_clump(mb, R, p, nn, R.uniform(.025, .055), R.choice(ST_MOSS[1:]), h=.5)
    flora1_tufts(mb, R, [(-.66, -.08), (.68, .04), (.5, .36), (-.4, -.42)], .9)
    return mb, [((-.52, -.38, 0), (.55, .44, .5))]


def flora1_marram(R):
    """Due cespi di marram sulla duna bassa: foglie lunghe arcuate e spighe chiare."""
    mb = MB(); flora1_ground(mb, R, 1.05, .72, .12, FLORA1_SAND[0], pebbles=22)
    for x, y, r, h, k, sp in ((-.30, .02, .16, 1.05, 260, 12), (.52, .10, .11, .76, 140, 6), (.17, -.16, .06, .34, 40, 0)):
        for _ in range(L3(k, k//2, k//7)):
            a = R.uniform(0, 6.28); t = math.sqrt(R.random()); p = (x+math.cos(a)*r*t, y+math.sin(a)*r*t*.8, .08)
            az = a+R.gauss(0, .45); tall = h*R.uniform(.55, 1.05)*(1-.12*t)
            flora1_ribbon(mb, R, p, az, tall, R.uniform(.08, .35)+.55*t*R.random(), L3(.013, .022, .05), R.choice(('#B8AC48', '#CDBE5A', '#8E9C3C', '#748C34', '#A89440')), L3(5, 3, 2))
        for _ in range(L3(sp, sp//2+1, 0) if sp else 0):
            a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); p0 = Vector((x, y, .1))+d*R.uniform(0, r); tall = h*R.uniform(.98, 1.28); lean = R.uniform(.12, .42)
            at = lambda t: p0+d*tall*lean*t*t+Vector((0, 0, tall*(t-.12*t**3)))
            for i in range(4):
                a_, b_ = at(i/4*.8), at((i+1)/4*.8); s = Vector((-d.y, d.x, 0))*.005; fl_tri(mb, [a_-s, a_+s, b_+s, b_-s], '#C9AE62', shades=(.8, .8, 1., 1.))
            for j in range(L3(11, 6, 0)):
                t = .78+.22*j/L3(10, 5, 1); c = at(t); ax = (at(t+.03)-at(t-.03)).normalized(); s = ax.orthogonal().normalized(); q = .020*(1-.55*abs(j/L3(10, 5, 1)-.4))
                for m in (s, ax.cross(s)):
                    for sg in (-1, 1): fl_tri(mb, [c-ax*.012, c+m*sg*q+ax*.025, c+ax*.065, c+m*sg*q*.3+ax*.03], '#E2C678', shades=(.8, 1., 1.15, 1.05))
        for _ in range(L3(50, 20, 6)):                                                                 # guaine secche al piede
            a = R.uniform(0, 6.28); blade(mb, R, (x+math.cos(a)*r*R.random(), y+math.sin(a)*r*.8*R.random(), .09), R.uniform(.10, .24), L3(.022, .035, .07), R.uniform(.6, 1.2), a, R.choice((0, 1, 3)), .7)
    for _ in range(L3(7, 3, 0)):                                                                       # conchiglie
        a, t = R.uniform(3.4, 6.0), R.uniform(.5, .85)
        with put(mb, math.cos(a)*1.0*t, math.sin(a)*.7*t, .12*(1-t)+.015, R.uniform(0, 360), 12), tint(mb, R.choice(('#F0D8C8', '#E8BFAE', '#F4EAD8'))): lathe(mb, [(.05, 0, .8), (.04, .018, 1), (0, .03, .95)], PLASTER, n=7)
    return mb, []


def flora1_barnacle(mb, R, p, n, r):
    """Balano: cono troncato a piastre (coste chiare e solchi), bocca scura con l'orlo bruno."""
    k = L3(6, 5, 4); m = 2*k; n = n.normalized(); x = n.orthogonal().normalized(); y = n.cross(x); h = r*R.uniform(1.05, 1.5); a0 = R.uniform(0, 6.28); tone = hx(R.choice(('#DCDCD0', '#CCCDC0', '#E8E8DC', '#BABDAE')), sat=.8)
    prof = ((1.08, -.10, .55, .10), (1.04, .30, .82, .17), (.86, .70, 1.0, .13), (.62, 1.0, 1.08, .10), (.44, .98, .50, .0), (.30, .78, .22, .0), (.0, .70, .10, .0))
    if C.lod: prof = (prof[0], prof[2], prof[3], prof[5], prof[6])
    V, cs = [], []
    for rr, z, sh, rib in prof:
        for i in range(m):
            a = a0+6.283*i/m; q = r*rr*(1+rib*(1 if i % 2 else -1)); zz = z*h+(r*.14*(i % 2) if .9 < z and rr > .5 else 0)
            V.append(p+(x*math.cos(a)+y*math.sin(a))*q+n*zz); brown = .32 < rr < .5
            cs.append((.20, .11, .06) if brown else tuple(min(1, t*sh*(1.06 if i % 2 else .80)) for t in tone))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(len(prof)-1) for i in range(m)], [uv(PLASTER, .5, .5)]*len(V), cs, smooth=False); mb.t = o


def flora1_barnacles(R):
    """Scoglio grigio con la colonia di balani sul dorso e qualche gruppetto al piede."""
    mb = MB(); flora1_ground(mb, R, 1.08, .86, .05, '#A98A58', pebbles=18)
    for pos, size, rz, c in (((-.12, .08, -.08), (1.05, .90, .88), 10, FLORA1_GREY2), ((.45, .0, -.08), (.82, .74, .58), -28, FLORA1_GREY), ((-.55, -.10, -.08), (.66, .64, .54), 33, FLORA1_GREY),
                             ((.68, -.16, -.06), (.50, .42, .32), 8, FLORA1_GREY2), ((.05, -.32, -.06), (.62, .42, .34), -12, FLORA1_GREY), ((-.18, .04, .5), (.55, .48, .38), -30, FLORA1_GREY)):
        with flora1_crag(): st_rock(mb, R, pos, size, rz, cuts=8, col=c, moss=0.)
    hit = flora1_hit(mb); put_ = []
    def colony(cx, cy, cz, sx, sz, k, rmin, rmax):
        done = 0
        for _ in range(k*14):
            if done >= k: break
            o = Vector((cx+R.gauss(0, sx), -2.0, cz+R.gauss(0, sz))); d = Vector((0, 1, -.42)); o.z += .84
            p, nn = hit(o, d)
            if p is None or p.z < .03: continue
            r = R.uniform(rmin, rmax)
            if any((p-q).length < (r+s)*.82 for q, s in put_): continue
            put_.append((p, r)); done += 1
            flora1_barnacle(mb, R, p-nn*.01, nn*.6+Vector((0, -.25, .55)), r)
    colony(-.20, 0, .66, .20, .17, L3(30, 24, 14), .065, .105)
    colony(-.22, 0, .58, .34, .24, L3(26, 14, 0), .035, .06)
    for cx, cz, k in ((-.72, .08, 5), (.22, .10, 7), (.68, .18, 4)): colony(cx, 0, cz, .07, .05, L3(k, k//2+1, 0), .035, .062)
    for _ in range(L3(40, 12, 0)):                                                                     # alghe verdi al piede
        a = R.uniform(0, 6.28); p, nn = hit((math.cos(a)*2, math.sin(a)*2, R.uniform(.03, .10)), (-math.cos(a), -math.sin(a), 0))
        if p is not None: st_clump(mb, R, p, nn, R.uniform(.025, .055), R.choice(('#5C6E22', '#7C8A2C', '#46581C')), h=.45)
    flora1_tufts(mb, R, [(-.96, .12), (.94, .14), (.6, .5)], .6)
    return mb, [((-.82, -.48, 0), (.90, .50, .62)), ((-.45, -.2, .62), (.12, .3, .84))]


def flora1_mossrock(R):
    """Masso tondo, scuro e bagnato, coperto da un cappuccio di muschio a cuscini e trifoglietti."""
    mb = MB(); flora1_ground(mb, R, 1.12, .92, .04, '#8C744E', pebbles=26)
    sd = R.uniform(0, 90); RX, RY, H = .88, .70, .80; n, m = L3((44, 18), (22, 9), (12, 6))
    def surf(a, t):
        """t = 0 in cima, 1 al piede"""
        d = Vector((math.cos(a)*math.sin(t*1.62), math.sin(a)*math.sin(t*1.62), max(-.05, math.cos(t*1.62))))
        k = 1+.20*n3(d, 1.4, sd)+.09*n3(d, 3.2, sd+2)-.05*abs(n3(d, 5.5, sd+5))
        return Vector((d.x*RX*k, d.y*RY*k, d.z*H*k-.02))
    def green(q): return step01(-.22, .22, (q.z/H-.56)*1.6+.9*n3((q.x*2.3, q.y*2.3, q.z*2.3), 1., sd+7)+.3*n3((q.x*6, q.y*6, q.z*6), 1.))
    wet = hx(FLORA1_WET); V, cs, us = [], [], []
    for j in range(m+1):
        for i in range(n+1):
            a = 6.2832*(i % n)/n; q = surf(a, max(.001, j/m)); V.append(q); g = green(q); s = .72+.55*max(0, n3((q.x*3.4, q.y*3.4, q.z*5), 1., sd+9))+.22*q.z
            moss = hx(ST_MOSS[1], sat=.95); cs.append(tuple(min(1, lerp(w*s, gm*(.8+.4*n3((q.x*9, q.y*9, q.z*9), 1.)), g)) for w, gm in zip(wet, moss))); us.append(uv(S_PAINT[1], tri_wave(q.x*.8+q.z*.4), tri_wave(q.y*.8+q.z*.5)))
    w = n+1; o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(m) for i in range(n)], us, cs); mb.t = o
    for x, y, r in ((-.72, -.34, .34), (.74, -.30, .28), (.62, .42, .36), (-.1, -.66, .2)):              # sassi bagnati al piede
        st_rock(mb, R, (x, y, -.08), (r*1.3, r, r*.75), R.uniform(-40, 40), cuts=7, col=FLORA1_WET, moss=.35)
    def at(a, t):
        q = surf(a, t); nn = Vector((q.x/RX**2, q.y/RY**2, max(.02, q.z)/H**2)).normalized(); return q, nn
    for _ in range(L3(680, 100, 0)):
        a, t = R.uniform(0, 6.28), math.sqrt(R.random())*.95; q, nn = at(a, t)
        if green(q) < .5: continue
        st_clump(mb, R, q-nn*.008, nn, R.uniform(.028, .058), R.choice((ST_MOSS[1], ST_MOSS[1], '#6E8E22', ST_MOSS[2])), h=.55)
    for x, y in ((-.36, -.06), (.2, -.2), (.1, .26), (-.1, -.36)):                                       # cuscini gonfi
        fl_mossball(mb, R, (x, y, surf(math.atan2(y/RY, x/RX), math.asin(min(1, math.hypot(x/RX, y/RY)))/1.62).z-.07), R.uniform(.14, .22), R.uniform(.09, .14), 1.)
    for _ in range(L3(70, 16, 0)):                                                                      # gruppetti di trifoglio
        a, t = R.uniform(0, 6.28), math.sqrt(R.random())*.9; q, nn = at(a, t)
        if green(q) < .65: continue
        x = nn.orthogonal().normalized(); y = nn.cross(x); c = q+nn*.06; col = R.choice(('#7FAE2E', '#98BC3A', '#5E9426'))
        for i in range(3):
            aa = 2.09*i+t*7; d = x*math.cos(aa)+y*math.sin(aa); s = nn.cross(d); fl_tri(mb, [c, c+d*.03+s*.022, c+d*.048+nn*.01, c+d*.03-s*.022], col, shades=(.7, 1., 1.2, 1.))
    for a, t in ((.6, .45), (2.6, .2), (1.3, .65)):                                                      # ciuffi d'erba sul dorso
        q, _ = at(a, t)
        for _ in range(L3(10, 5, 2)): flora1_ribbon(mb, R, q-Vector((0, 0, .02)), R.uniform(0, 6.28), R.uniform(.14, .30), R.uniform(.2, .7), .011, R.choice(('#A8B446', '#C2B85A')), 3)
    flora1_tufts(mb, R, [(-.98, .1), (.96, .08), (.3, -.74)], .6)
    return mb, [((-.82, -.60, 0), (.82, .62, .5)), ((-.55, -.42, .5), (.55, .42, .76))]


def flora1_frond(mb, R, p0, az, L, rise, droop, col):
    """Fronda di felce: costa ad arco e pinne appuntite alterne, piu' corte in punta."""
    p0 = Vector(p0); d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0))
    at = lambda t: p0+d*L*(t*.92)+Vector((0, 0, L*(rise*t-droop*t*t)))
    n = L3(15, 9, 5)
    for i in range(n):
        a, b = at(i/n), at((i+1)/n); s = w*.011*(1-.8*i/n)
        fl_tri(mb, [a-s, a+s, b+s*.8, b-s*.8], '#7A8A2E', shades=(.8, .8, 1., 1.))
    for i in range(1, n):
        t = i/n; c = at(t); ax = (at(t+.02)-at(t-.02)).normalized(); side = ax.cross(Vector((0, 0, 1))).normalized(); up = side.cross(ax)
        ln = L*.27*math.sin(math.pi*min(1, t*.82+.14))**.8+.015; wd = L*.82/n
        for sg in (-1, 1):
            out = (side*sg+ax*.5-up*R.uniform(.05, .28)).normalized(); tip = c+out*ln
            m = c+out*ln*.42
            if C.lod == 0:                                                                              # orlo dentellato
                fl_tri(mb, [c, m+ax*wd*.62, c+out*ln*.62+ax*wd*.30, c+out*ln*.72+ax*wd*.42, tip], col, shades=(.6, .9, .95, 1.1, 1.3))
                fl_tri(mb, [c, tip, c+out*ln*.72-ax*wd*.40, c+out*ln*.62-ax*wd*.28, m-ax*wd*.55], col, shades=(.6, 1.2, .9, .8, .72))
            else: fl_tri(mb, [c, m+ax*wd*.6, tip, m-ax*wd*.5], col, shades=(.65, 1., 1.25, .85))
    fl_tri(mb, [at(1-1/n)-w*wd*.4, at(1.06), at(1-1/n)+w*wd*.4], col, shades=(.9, 1.3, .9))


def flora1_fernrock(R):
    """Roccia alta e spaccata, piu' larga in cima, con le zolle di muschio e un grande cespo di felce che ricade sul fronte."""
    mb = MB(); flora1_ground(mb, R, 1.0, .82, .05, '#9C7E4C', pebbles=18)
    for pos, size, rz, tl, c in (((.0, .14, -.1), (.80, .68, 1.34), 4, (0, 0), FLORA1_GREY2),
                                 ((-.37, -.02, -.06), (.40, .56, 1.30), 14, (0, -9), FLORA1_GREY),
                                 ((.39, .02, -.06), (.42, .56, 1.24), -16, (0, 10), FLORA1_GREY),
                                 ((-.12, -.22, -.06), (.34, .26, .92), -8, (3, -4), FLORA1_GREY),
                                 ((.22, -.18, -.06), (.30, .28, .66), 24, (4, 6), FLORA1_GREY2),
                                 ((-.42, -.28, -.08), (.38, .34, .34), 40, (0, 0), FLORA1_GREY2),
                                 ((.50, -.22, -.08), (.34, .30, .28), -20, (0, 0), FLORA1_GREY)):
        with flora1_crag(): st_rock(mb, R, pos, size, rz, tl, cuts=8, col=c, moss=0.)
    hit = flora1_hit(mb)
    def top(x, y):
        p, _ = hit((x, y, 4), (0, 0, -1)); return p
    for _ in range(L3(230, 60, 14)):                                                                    # cappuccio di muschio sulla cima
        x, y = R.uniform(-.70, .70), R.uniform(-.32, .50); p = top(x, y)
        if p is not None and p.z > .92: st_clump(mb, R, p-Vector((0, 0, .01)), Vector((R.gauss(0, .3), R.gauss(-.1, .3), 1)).normalized(), R.uniform(.05, .10)*L3(1, 1.3, 2.), R.choice((ST_MOSS[1], ST_MOSS[1], ST_MOSS[2], '#6E8E22')), h=.6)
    for _ in range(L3(120, 30, 0)):                                                                     # muschio al piede e nelle fessure
        a = R.uniform(0, 6.28); z = R.uniform(.01, .14) if R.random() < .7 else R.uniform(.2, 1.1); p, nn = hit((math.cos(a)*2, math.sin(a)*2, z), (-math.cos(a), -math.sin(a), 0))
        if p is not None: st_clump(mb, R, p, nn, R.uniform(.025, .06), R.choice(ST_MOSS[1:]), h=.45)
    for _ in range(L3(110, 30, 8)):                                                                    # ciglio: il muschio ricade oltre l'orlo
        a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0))
        for z in (1.30, 1.22, 1.14, 1.06):
            p, nn = hit(d*2+Vector((0, 0, z-R.uniform(0, .08))), -d)
            if p is not None: st_clump(mb, R, p, (nn+Vector((0, 0, .6))).normalized(), R.uniform(.045, .085)*L3(1, 1.3, 2.), R.choice((ST_MOSS[1], '#6E8E22', ST_MOSS[2], '#A4A03A')), h=.6); break
    for x, y, rr in ((-.54, -.14, .19), (.55, -.10, .21), (.40, .24, .17), (-.36, .30, .18)):           # zolle gonfie sugli spigoli
        p = top(x, y)
        if p is not None and p.z > .8: fl_mossball(mb, R, p-Vector((0, 0, .05)), rr, rr*.6, .45)
    base = top(0, .02); crown = Vector((0, -.02, base.z-.02))
    greens = ('#4E8A26', '#64A030', '#3E7420', '#7FB43A')
    k = L3(13, 10, 7)
    for i in range(k):                                                                                  # giro esterno: fronde lunghe che ricadono
        a = 6.2832*i/k+R.uniform(-.18, .18); front = max(0, -math.sin(a))
        flora1_frond(mb, R, crown+Vector((math.cos(a)*.08, math.sin(a)*.06, 0)), a, R.uniform(.74, .92)+.14*front, R.uniform(.95, 1.25), R.uniform(.85, 1.0)+.75*front, R.choice(greens[:3]))
    for i in range(L3(8, 6, 4)):                                                                        # cuore: fronde giovani, chiare e ritte
        a = 2.4*i+R.uniform(-.3, .3)
        flora1_frond(mb, R, crown, a, R.uniform(.48, .66), R.uniform(1.6, 2.2), R.uniform(.7, 1.1), R.choice(greens[1:]))
    for x, y, s in ((-.52, .04, .34), (.50, .10, .30)):                                                 # felcette sugli orli
        p = top(x, y)
        if p is None: continue
        for i in range(L3(7, 4, 0)): flora1_frond(mb, R, p, 6.28*i/7+R.uniform(-.3, .3), s*R.uniform(.8, 1.2), 1.2, .9, R.choice(greens))
    flora1_tufts(mb, R, [(-.72, -.24), (.74, -.1), (.1, -.52), (-.2, .62)], .85)
    for x, y in ((-.6, .12), (.55, -.06)):
        p = top(x, y)
        if p is not None:
            for _ in range(L3(9, 4, 0)): flora1_ribbon(mb, R, p, R.uniform(0, 6.28), R.uniform(.14, .3), R.uniform(.4, 1.), .010, '#B4AE4C', 3)
    return mb, [((-.60, -.36, 0), (.62, .48, 1.2))]


FARSHORE_flora1 = {"coast_far_samphire": flora1_samphire, "coast_far_marram": flora1_marram, "coast_far_barnacles": flora1_barnacles,
                   "coast_far_mossrock": flora1_mossrock, "coast_far_fernrock": flora1_fernrock}
