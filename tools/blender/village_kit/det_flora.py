"""Tavole di dettaglio di Stillmere: ciuffi e legni della palude (tavola 4). Quota 0 = suolo o pelo dell'acqua."""

MF_LEAF = ('#5E7E34', '#6E8E3A', '#4F702E', '#86963E')
MF_DRY = ('#B08A45', '#C29A52', '#94763A')
MF_SOIL = ('#4A3A28', '#57452E', '#3E3224')
MF_WOOD = '#8C765A'


def mf_ground(mb, R, rx, ry, h=.08, stones=6, litter=30):
    """Zolla di terra muschiata sotto il pezzo: cupola bassa dal bordo lobato, sassolini, paglia caduta e fili d'erba."""
    n, m = L3(30, 16, 9), L3(5, 3, 2); sd = R.uniform(0, 90); o = getattr(mb, 't', None); mb.t = None
    soil, mossc = hx(R.choice(MF_SOIL)), hx('#5F6C2E'); vs = [Vector((0, 0, h))]; cs = [soil]; us = [uv(S_PAINT[2], .5, .5)]
    for j in range(1, m+1):
        t = j/m
        for i in range(n):
            a = 6.2832*i/n; k = t*(1+.22*n3((math.cos(a)*2, math.sin(a)*2, sd), 1.)*t); x, y = math.cos(a)*rx*k, math.sin(a)*ry*k
            g = min(1, max(0, .45+1.8*n3((x*3.2, y*3.2, sd+4), 1.))); q = .85+.6*n3((x*7, y*7, sd), 1.)
            vs.append(Vector((x, y, h*(1-t**2.4)+.015*n3((x*6, y*6, sd), 1.)-(.07 if j == m else 0)))); cs.append(tuple(lerp(a_, b_, g)*q for a_, b_ in zip(soil, mossc))); us.append(uv(S_PAINT[2], tri_wave(x*.7+sd), tri_wave(y*.7)))
    mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs); mb.t = o
    for _ in range(L3(stones, stones//2, 1)):
        a, q = R.uniform(0, 6.28), R.uniform(.55, .95); s = R.uniform(.03, .075)
        with tint(mb, R.choice(('#8A867A', '#76746A', '#968E7C'))): boulder(mb, R, (math.cos(a)*rx*q, math.sin(a)*ry*q, h*(1-q**2.4)-.025), (s*1.4, s, s*.8), rough=.2)
    for _ in range(L3(litter, litter//3, 0)):
        a, q = R.uniform(0, 6.28), math.sqrt(R.random()); p = Vector((math.cos(a)*rx*q, math.sin(a)*ry*q, h*(1-q**2.4)+.012))
        lam(mb, p, Vector((R.gauss(0, 1), R.gauss(0, 1), .06)), R.uniform(.08, .19), .010, hx(R.choice(MF_DRY)), R.uniform(.6, .95))
    for _ in range(L3(14, 7, 4)):                                                                 # ciuffetti d'erba sull'orlo (superficie dell'erba)
        a, q = R.uniform(0, 6.28), R.uniform(.6, .98); x, y = math.cos(a)*rx*q, math.sin(a)*ry*q
        for _ in range(L3(6, 3, 1)): blade(mb, R, (x+R.gauss(0, .025), y+R.gauss(0, .025), h*(1-q**2.4)-.02), R.uniform(.08, .22), .018*L3(1, 1.8, 2.8), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .6)


def mf_blade(mb, R, p, h, w, lean, az, col, tip=1.1):
    """Foglia a spada: nastro piegato a V, piede scuro, punta che ricade."""
    d = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-d.y, d.x, 0)); c = hx(col); n = L3(6, 3, 2); vs, cs = [], []; q = R.uniform(.85, 1.12); p = Vector(p); o = getattr(mb, 't', None); mb.t = None
    w *= L3(1, 1.4, 2.2)
    for i in range(n):
        t = i/n; c_ = p+d*h*lean*t**2.4+Vector((0, 0, h*(t-.55*lean*t**3.5))); k = w/2*(1-t**3.2)*(.7+.3*min(1, t*4)); b = lerp(.55, 1.15, min(1, t*1.4))*q
        vs += [c_-s*k, c_+d*k*.45, c_+s*k]; cs += [tuple(z*b for z in c), tuple(z*b*.80 for z in c), tuple(z*b*1.10 for z in c)]
    vs.append(p+d*h*lean+Vector((0, 0, h*(1-.55*lean)))); cs.append(tuple(z*tip*q for z in c))
    F = [(3*i+j, 3*i+j+1, 3*i+j+4, 3*i+j+3) for i in range(n-1) for j in (0, 1)]+[(3*n-3, 3*n-2, 3*n), (3*n-2, 3*n-1, 3*n)]
    mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o


def mf_tuft(mb, R, k, r, h, w, lean, cols=MF_LEAF, z=.04, dry=.12):
    """Cespo di foglie a spada che parte da un piede comune e si apre."""
    for i in range(L3(k, k*3//5, k//4)):
        a = i*2.4+R.uniform(-.4, .4); q = r*math.sqrt(R.random()); out = q/r
        mf_blade(mb, R, (math.cos(a)*q, math.sin(a)*q, z), h*R.uniform(.55, 1.05), w*R.uniform(.7, 1.15), min(.95, lean*(.25+1.1*out)*R.uniform(.5, 1.5)), a+R.uniform(-.5, .5), R.choice(MF_DRY) if R.random() < dry else R.choice(cols))


def mf_stem(mb, pts, r, col):
    """Stelo tondo a sezione ridotta lungo una curva."""
    n = L3(5, 4, 3); P_ = catmull(pts, L3(6, 3, 2)); c = hx(col); o = getattr(mb, 't', None); mb.t = None; vs, cs = [], []
    for j, p in enumerate(P_):
        d = (P_[min(j+1, len(P_)-1)]-P_[max(j-1, 0)]).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
        for i in range(n): a = 6.2832*i/n; vs.append(p+(s*math.cos(a)+t*math.sin(a))*r); cs.append(tuple(z*lerp(.65, 1.1, j/len(P_))*(1+.15*math.cos(a)) for z in c))
    mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(P_)-1) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o


def marsh_tuft_cattail(R):
    """Ciuffo di tife: tre o quattro mazze brune su steli dritti, foglie lunghe a nastro. Alto 1,7 m."""
    mb = MB(); mf_ground(mb, R, .62, .55)
    mf_tuft(mb, R, 76, .22, 1.45, .056, .36, ('#6F8432', '#849038', '#5C7430', '#98913C'), dry=.2)
    mf_tuft(mb, R, 30, .34, .40, .022, .6, z=.02, dry=.4)
    for i, (x, y, h) in enumerate(((-.17, .02, 1.42), (.03, -.05, 1.68), (.20, .05, 1.34), (.08, .15, 1.08))):
        base = Vector((x*.4, y*.4, .02)); top = Vector((x*1.35, y*1.35, h)); d = (top-base).normalized()
        mf_stem(mb, [base, base.lerp(top, .5)+Vector((x*-.06, 0, 0)), top], .014, '#8A8A3C')
        a = top-d*.02
        with put(mb, a.x, a.y, a.z, 0, -math.degrees(d.y), math.degrees(d.x)), tint(mb, R.choice(('#6B3E22', '#5C341E', '#784828'))):
            lathe(mb, [(.012, -.015, .6), (.042, .015, .85), (.047, .09, 1.), (.047, .22, 1.08), (.040, .28, 1.), (.010, .30, .7)], W_PAINT[1], n=L3(12, 8, 5), wob=.04)
        mf_stem(mb, [a+d*.29, a+d*.36, a+d*.43], .007, '#C2A862')
    return mb, []


def mf_iris_bloom(mb, R, p, s, az):
    """Fiore di giaggiolo: tre petali larghi che ricadono con la gola bruna, tre stendardi dritti."""
    for i in range(3):
        a = az+i*2.0944; d = Vector((math.cos(a), math.sin(a), 0))
        leaf(mb, p, d+Vector((0, 0, .45)), .15*s, .052*s, hx(R.choice(('#F2C81C', '#EAB814', '#F8D732'))), R.uniform(1.0, 1.15), .28, .85)
        lam(mb, p+d*.015*s+Vector((0, 0, .02*s)), d+Vector((0, 0, .15)), .07*s, .010*s, hx('#9A5A14'), 1.)
        b = a+1.047; e = Vector((math.cos(b), math.sin(b), 0))
        leaf(mb, p+Vector((0, 0, .01)), e*.40+Vector((0, 0, 1)), .11*s, .030*s, hx('#F6D42A'), 1.1, .5, -.05)
    mf_stem(mb, [p-Vector((0, 0, .11*s)), p-Vector((0, 0, .04*s)), p+Vector((0, 0, .01))], .018*s, '#6E8A30')


def marsh_tuft_iris(R):
    """Ciuffo di giaggioli d'acqua: foglie a spada e fiori gialli. Alto 1,2 m."""
    mb = MB(); mf_ground(mb, R, .60, .52)
    mf_tuft(mb, R, 72, .24, 1.0, .062, .48, ('#4F7A34', '#5F8A3A', '#44692E', '#729440'), dry=.04)
    mf_tuft(mb, R, 26, .36, .34, .020, .8, z=.02, dry=.4)
    for i, (x, y, h, s) in enumerate(((-.27, -.10, .76, 1.15), (.02, -.02, 1.16, 1.25), (.29, -.07, .88, 1.15), (.10, .20, .72, .95))):
        base = Vector((x*.3, y*.3, .03)); top = Vector((x, y, h))
        mf_stem(mb, [base, base.lerp(top, .55)-Vector((x*.1, 0, 0)), top-Vector((0, 0, .1*s))], .013, '#5F8032')
        mf_iris_bloom(mb, R, top, s, R.uniform(-2.2, -.9))
    for x, y, h in ((-.12, -.14, .80), (.20, .08, 1.0)):                                          # boccioli
        mf_stem(mb, [(x*.3, y*.3, .03), (x*.8, y*.8, h*.55), (x, y, h)], .010, '#5F8032')
        lam(mb, Vector((x, y, h-.01)), Vector((x*.1, y*.1, 1)), .14, .022, hx('#7E9A3A'), 1.); lam(mb, Vector((x, y, h+.07)), Vector((x*.1, y*.1, 1)), .07, .012, hx('#E8C224'), 1.)
    return mb, []


def mf_pad(mb, R, p, r, nrm, col, az):
    """Foglia tonda a rene della calta: disco a coppa con la tacca al picciolo, nervature chiare e orlo dentellato."""
    n = L3(11, 8, 5); nrm = Vector(nrm).normalized(); a_ = Vector((math.cos(az), math.sin(az), 0)); a_ = (a_-nrm*a_.dot(nrm)).normalized(); b_ = nrm.cross(a_); c = hx(col); p = Vector(p); o = getattr(mb, 't', None); mb.t = None
    vs, cs = [p-nrm*r*.10], [tuple(z*1.25 for z in c)]; q = R.uniform(.82, 1.15)
    rings = (.55, 1.) if C.lod == 0 else (1.,)
    for j, t in enumerate(rings):
        for i in range(n+1):
            a = lerp(.28, 6.00, i/n); rr = r*t*(1+(.05 if i % 2 and t == 1 else 0))
            vs.append(p+(a_*math.cos(a)+b_*math.sin(a))*rr+nrm*r*(.14*t*t-.10+.05*math.sin(a*3)*(t == 1))); k = q*(.82+.20*t+(.20 if i % 3 == 0 and t < 1 else 0)); cs.append(tuple(z*k for z in c))
    F = [(0, 1+i, 2+i) for i in range(n)]+([(1+i, n+2+i, n+3+i, 2+i) for i in range(n)] if len(rings) == 2 else [])
    mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o


def mf_cup_flower(mb, R, p, s):
    """Fiore di calta: cinque petali larghi a coppa e il cuore di stami arancio."""
    a0 = R.uniform(0, 6.3); tl = Vector((R.gauss(0, .2), R.uniform(-.6, .1), 0))
    for i in range(L3(6, 5, 4)):
        a = a0+i*6.2832/L3(6, 5, 4); d = Vector((math.cos(a), math.sin(a), .42))+tl
        leaf(mb, p, d, .058*s, .030*s*L3(1, 1.1, 1.4), hx(R.choice(('#F5C516', '#FBD524', '#EDB40E'))), R.uniform(1.05, 1.2), .25, -.12)
    for i in range(L3(7, 3, 0)):
        a = i*.9; lam(mb, p+Vector((0, 0, .005)), Vector((math.cos(a)*.6, math.sin(a)*.6, 1))+tl, .030*s, .006*s, hx('#D8820E'), 1.1)


def marsh_tuft_marigold(R):
    """Cespo di calta palustre: foglie tonde a cupola fitta e fiori gialli a coppa. Alto 0,55 m, largo 1,1 m."""
    mb = MB(); mf_ground(mb, R, .66, .58, litter=20)
    N = L3(42, 30, 18)
    for i in range(N):
        a = i*2.39996; q = math.sqrt((i+.5)/N); x, y = math.cos(a)*q*.45, math.sin(a)*q*.39; z = .07+.30*(1-q*q)+R.uniform(-.03, .04)
        r = R.uniform(.076, .112)*L3(1, 1.3, 1.9)
        mf_pad(mb, R, (x, y, z), r, (x*1.6+R.gauss(0, .2), y*1.6-.20+R.gauss(0, .2), 1), R.choice(('#4F8A2E', '#5C9A34', '#437A2A', '#6AA038')), a+3.14)
        if C.lod == 0 and i % 3 == 0: mf_stem(mb, [(x*.3, y*.3, .03), (x*.8, y*.8, z*.7), (x, y, z-.02)], .007, '#6E8A36')
    N = L3(19, 14, 8)
    for i in range(N):
        a = i*2.39996+.7; q = math.sqrt((i+.5)/N); x, y = math.cos(a)*q*.45, math.sin(a)*q*.38-.04; z = .23+.29*(1-q*q)+R.uniform(-.02, .07)
        mf_stem(mb, [(x*.4, y*.4, .05), (x*.9, y*.9, z*.75), (x, y, z)], .008, '#7A9438')
        mf_cup_flower(mb, R, Vector((x, y, z)), R.uniform(.95, 1.25))
    mf_tuft(mb, R, 20, .55, .26, .018, .7, z=.0, dry=.5)
    return mb, []


def marsh_tuft_cottongrass(R):
    """Ciuffo di eriofori: fiocchi bianchi su steli sottili sopra foglie fini, su un cuscino di torba. Alto 1,1 m."""
    mb = MB(); mf_ground(mb, R, .60, .53)
    with tint(mb, '#4E3A28'): boulder(mb, R, (0, 0, -.09), (.70, .62, .26), rough=.14)
    mf_tuft(mb, R, 92, .24, .82, .027, .6, ('#587C36', '#6C8C3C', '#4A6C30'), z=.10, dry=.08)
    mf_tuft(mb, R, 48, .33, .36, .016, .95, z=.09, dry=.9)
    for x, y, h in ((-.31, -.02, .86), (-.15, -.12, 1.10), (-.08, .10, .74), (.06, -.04, .94), (.10, -.14, .66), (.17, .10, 1.06), (.31, -.04, .90)):
        top = Vector((x, y, h)); mf_stem(mb, [(x*.25, y*.25, .10), (x*.7, y*.7, h*.6), top], .0075, '#8A7A3C')
        with tint(mb, '#F4EEDC'): lathe(mb, [(.0, -.02, .62), (.030, -.008, .80), (.052, .030, 1.0), (.046, .070, 1.12), (.052, .092, 1.15), (.026, .118, 1.18), (0, .125, 1.1)], PLASTER, (x, y, h), n=L3(13, 8, 5), wob=.38, seed=x*9)
        for i in range(L3(9, 3, 0)):                                                              # filamenti che sfuggono dal fiocco
            a = R.uniform(0, 6.28); lam(mb, top+Vector((0, 0, .05)), Vector((math.cos(a), math.sin(a), R.uniform(-.9, .5))), R.uniform(.06, .095), .014, hx('#F6F0DE'), .95)
    return mb, []


def mf_cushion(mb, R, c, rx, ry, rz, col):
    """Cuscino di sfagno: cupola bitorzoluta a grana fine, coperta di rosette."""
    n, m = L3(18, 12, 8), L3(7, 5, 3); sd = R.uniform(0, 90); b = hx(col); c = Vector(c); o = getattr(mb, 't', None); mb.t = None
    def P(th, ph):
        d = Vector((math.cos(th)*math.cos(ph), math.sin(th)*math.cos(ph), math.sin(ph))); g = n3(d, 5.5, sd); k = 1+.14*n3(d, 2., sd)+.10*g
        return c+Vector((d.x*rx*k, d.y*ry*k, d.z*rz*k)), d, g
    vs, cs, us = [], [], []
    for j in range(m+1):
        for i in range(n+1):
            p, d, g = P(6.2832*(i % n)/n, lerp(-.45, 1.5708, j/m)); vs.append(p); k = lerp(.45, 1.12, max(0, d.z)**.5)*(1+1.1*g); cs.append(tuple(max(0, z*k) for z in b)); us.append(uv(PLASTER, tri_wave(i*.3), tri_wave(j*.4)))
    mb.add(vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], us, cs)
    for _ in range(L3(int(850*rx*ry), int(350*rx*ry), 6)):
        p, d, g = P(R.uniform(0, 6.2832), math.asin(R.uniform(-.1, 1))); s = R.uniform(.016, .028)*L3(1, 1.8, 3)
        t = d.orthogonal().normalized(); u = d.cross(t); a = R.uniform(0, 6.3); e, f = t*math.cos(a)+u*math.sin(a), u*math.cos(a)-t*math.sin(a); q = lerp(.8, 1.25, max(0, d.z))*R.uniform(.8, 1.25)*(1+.6*g)
        mb.add([p+e*s, p+f*s*.55, p-e*s, p-f*s*.55, p+d*s*.8], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .5, .5)]*5, [tuple(z*q*.8 for z in b)]*4+[tuple(z*q*1.3 for z in b)], mat=2, smooth=False)
    mb.t = o


def marsh_moss_mound(R):
    """Dosso di sfagno: cuscini verdi, ocra e rossicci addossati. Largo 1,3 m, alto 0,5 m."""
    mb = MB(); mf_ground(mb, R, .86, .72, stones=9)
    for x, y, z, rx, ry, rz, col in ((0, .06, .08, .40, .36, .37, '#8E9A38'), (-.36, .02, .05, .27, .28, .27, '#9A5A24'), (.37, .06, .05, .28, .28, .28, '#A06A26'),
                                     (-.06, -.29, .05, .26, .22, .25, '#7C9434'), (.25, -.25, .03, .22, .21, .20, '#8A5422'), (-.33, -.22, .03, .19, .18, .17, '#6E8430'),
                                     (-.18, .34, .04, .24, .22, .23, '#7A8C30'), (.22, .32, .04, .25, .23, .25, '#A8842C')):
        mf_cushion(mb, R, (x, y, z), rx, ry, rz, col)
    mf_tuft(mb, R, 22, .72, .28, .014, .6, MF_DRY, z=.0, dry=0)
    return mb, []


def mf_splinters(mb, R, z, r, k, h, col=MF_WOOD):
    """Schegge del tronco spezzato: lame di legno di altezze diverse attorno al bordo."""
    for i in range(L3(k, k*2//3, k//3+2)):
        a = 6.2832*i/L3(k, k*2//3, k//3+2)+R.uniform(-.3, .3); q = r*R.uniform(.35, .85); p = Vector((math.cos(a)*q, math.sin(a)*q, z-.08))
        hh = h*R.uniform(.25, .65)*(1.7 if math.sin(a) > .5 else 1)
        limb(mb, R, [p, p+Vector((0, 0, hh*.55)), p+Vector((R.gauss(0, .025), R.gauss(0, .025), hh))], lambda t: lerp(r*.36, .006, t), R.choice((col, '#9C8462', '#76624A')), 7, .12, .22, .2, i, CLEAN, False)


def mf_roots(mb, R, k, r, l, rad, col):
    for i in range(k):
        a = 6.2832*i/k+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0))*R.uniform(-.12, .12); q = l*R.uniform(.7, 1.15)
        limb(mb, R, [d*r*.5+Vector((0, 0, rad*3)), d*r*1.15+w*.4+Vector((0, 0, rad*1.2)), d*q+w+Vector((0, 0, .04)), d*(q+.14)+w*1.5+Vector((0, 0, -.12))], lambda t: lerp(rad, rad*.16, t), col, 8, .12, .18, .7, i*2.1, CLEAN)


def mf_bracket(mb, R, p, az, r, th):
    """Fungo a mensola: semidisco a cerchi concentrici bruni e crema, orlo chiaro, sotto poroso."""
    n = L3(20, 12, 7); o = getattr(mb, 't', None); mb.t = None; sd = R.uniform(0, 90); d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0)); p = Vector(p)
    top = ((.0, 1.0, '#6A4020'), (.30, .98, '#8A5A24'), (.48, .86, '#B8862E'), (.62, .74, '#7A4A20'), (.78, .60, '#C09038'), (.90, .40, '#9A6A28'), (.98, .22, '#E8CC80'))
    prof = top+((1.0, -.02, '#E2C47C'), (.90, -.26, '#D0AE6C'), (.55, -.34, '#B89458'), (.0, -.40, '#8A6A40'))
    if C.lod == 2: prof = prof[::2]+(prof[-1],)
    vs, cs, us = [], [], []
    for j, (t, z, col) in enumerate(prof):
        c = hx(col)
        for i in range(n+1):
            a = -1.95+3.9*i/n; k = r*t*(1+.16*n3((math.cos(a)*2, math.sin(a)*2, sd), 1.)); e = math.cos(a)
            vs.append(p+d*k*e*.92+w*k*math.sin(a)*1.08+Vector((0, 0, th*z-.02*r*t*t+.008*n3((a*4, t*5, sd), 1.)))); q = 1+.30*n3((a*7, t*3, sd), 1.); cs.append(tuple(v*q for v in c)); us.append(uv(PLASTER, tri_wave(i*.15), tri_wave(j*.2)))
    mb.add(vs, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(len(prof)-1) for i in range(n)], us, cs); mb.t = o


def marsh_fungus_stump(R):
    """Ceppo scheggiato con quattro funghi a mensola a scalare. Alto 1,25 m."""
    mb = MB(); mf_ground(mb, R, .72, .66, stones=8)
    limb(mb, R, [(0, 0, -.2), (-.01, 0, .28), (.02, .01, .58), (0, 0, .86)], lambda t: lerp(.23, .14, min(1, t*1.6)), MF_WOOD, 16, .14, .22, .5, 3, CLEAN, False)
    mf_splinters(mb, R, .86, .19, 13, .46)
    mf_roots(mb, R, 7, .2, .56, .095, '#7C6648')
    for az, z, r, th in ((-2.55, .66, .30, .075), (-.55, .56, .34, .085), (-1.75, .84, .27, .070), (-2.05, .40, .23, .065)):
        d = Vector((math.cos(az), math.sin(az), 0)); mf_bracket(mb, R, d*.11+Vector((0, 0, z)), az, r, th)
    for x, y, z, s in ((-.16, -.10, .20, .10), (.14, -.13, .13, .12), (.10, .12, .40, .09), (-.12, .13, .62, .08), (.0, -.20, .05, .14)):
        moss(mb, R, (x, y, z), s, R.choice(SMUSCHIO), .55, .10)
    for x, y in ((-.42, -.22), (.40, -.30), (.42, .25), (-.35, .35)): moss(mb, R, (x, y, .06), R.uniform(.10, .15), R.choice(SMUSCHIO), .45)
    mf_tuft(mb, R, 18, .66, .34, .015, .55, MF_DRY, z=.0, dry=0)
    return mb, [((-.24, -.24, -.2), (.24, .24, 1.0))]


def marsh_dead_snag2(R):
    """Albero morto spezzato: fusto scortecciato a coste, cima a schegge, due rami secchi contorti, radici nell'acqua. Alto 2,6 m."""
    mb = MB(); mf_ground(mb, R, 1.05, .90, h=.09, stones=12, litter=40)
    trunk = [(0, 0, -.3), (.07, 0, .35), (.02, .02, .90), (.10, .01, 1.45), (.14, 0, 1.75)]
    limb(mb, R, trunk, lambda t: lerp(.33, .17, min(1, t*2.0)), MF_WOOD, 18, .12, .26, 1.1, 7, CLEAN, False)
    for i in range(L3(9, 5, 3)):                                                                  # coste in rilievo sul fusto
        a = 6.2832*i/9+R.uniform(-.2, .2); P_ = [(x+math.cos(a+z*.7)*r, y+math.sin(a+z*.7)*r, z) for (x, y, z), r in zip(trunk, (.34, .22, .17, .155, .14))]
        limb(mb, R, P_, lambda t: lerp(.060, .022, t), R.choice(('#9C8462', '#76624A', '#A89272')), 7, .14, .2, .4, i, CLEAN, False)
    with put(mb, .14, 0, 0): mf_splinters(mb, R, 1.75, .19, 12, .80)
    def branch(P_, r0, r1, col='#7A6650'): limb(mb, R, P_, lambda t: lerp(r0, r1, t**.8), col, 9, .09, .18, .8, P_[-1][0]*5, CLEAN)
    branch([(0, 0, 1.10), (-.30, 0, 1.38), (-.46, -.02, 1.68), (-.42, 0, 1.95), (-.62, 0, 2.20), (-.78, .02, 2.28)], .12, .018)
    branch([(-.45, -.02, 1.68), (-.68, -.05, 1.82), (-.80, -.04, 2.02)], .055, .008)
    branch([(-.44, 0, 1.95), (-.30, .02, 2.18), (-.34, .02, 2.45), (-.22, .03, 2.60)], .048, .006)
    branch([(-.60, 0, 2.18), (-.58, -.02, 2.40), (-.68, -.03, 2.52)], .028, .005)
    branch([(.10, 0, 1.00), (.42, -.02, 1.20), (.55, -.03, 1.50), (.78, -.02, 1.62), (.84, 0, 1.92)], .085, .010)
    branch([(.55, -.03, 1.48), (.80, .02, 1.40), (.96, .03, 1.52)], .034, .006)
    branch([(.76, -.02, 1.62), (.70, 0, 1.84), (.75, .02, 2.00)], .024, .004)
    mf_roots(mb, R, 9, .3, .98, .13, '#72604A')
    for x, y, z, s in ((-.20, -.20, .26, .14), (.22, -.16, .42, .11), (-.10, -.20, .72, .09), (.16, -.14, 1.05, .07), (-.55, -.35, .06, .20), (.52, .30, .06, .18), (.45, -.45, .06, .17)):
        moss(mb, R, (x, y, z), s, R.choice(SMUSCHIO), .45, .14)
    for x, y in ((-.66, .18), (.70, -.20), (-.20, -.66)):
        with tint(mb, '#8A867A'): boulder(mb, R, (x, y, -.04), (.30, .24, .17), rough=.18)
        moss(mb, R, (x, y, .12), .11, R.choice(SMUSCHIO), .4)
    for i in range(3):                                                                            # rami caduti
        a = -2.6+i*.9; p = Vector((math.cos(a)*.55, math.sin(a)*.55, .09)); e = p+Vector((math.cos(a+.9)*.55, math.sin(a+.9)*.45, -.04))
        limb(mb, R, [p, p.lerp(e, .5)+Vector((0, 0, .06)), e], lambda t: lerp(.040, .012, t), '#6A5640', 6, .12, .15, .3, i, CLEAN)
    for i in range(L3(14, 8, 3)):                                                                 # ciuffo di giunchi sul fianco
        mf_blade(mb, R, (-.62+R.gauss(0, .06), .02+R.gauss(0, .06), .02), R.uniform(.35, .85), .024, R.uniform(.08, .4), R.uniform(0, 6.3), R.choice(MF_LEAF))
    return mb, [((-.36, -.32, -.2), (.38, .32, 2.2))]


def marsh_fallen_log2(R):
    """Tronco caduto e tagliato, scanalato, testa ad anelli, muschio sul dorso, in una pozza di terra nera. Lungo 2,3 m lungo X."""
    mb = MB(); mf_ground(mb, R, 1.45, .74, h=.05, stones=10, litter=40)
    a, b = Vector((-1.10, -.07, .24)), Vector((1.12, .09, .26)); r0, r1 = .27, .23; ax = (b-a).normalized(); side = ax.cross(Vector((0, 0, 1))).normalized(); up = side.cross(ax)
    bark_log(mb, R, a, b, r0, r1, col='#7E6A4E', caps=(0, 0), seg=L3(12, 4, 2))
    def surf(t, ang, q=1.): r = lerp(r0, r1, t)*q; return a.lerp(b, t)+(side*math.cos(ang)+up*math.sin(ang))*r
    for i in range(L3(13, 7, 3)):                                                                 # fibre e spacchi del legno scortecciato
        ang = R.uniform(-.5, 3.6); t0 = R.uniform(.02, .45); t1 = min(.99, t0+R.uniform(.3, .55))
        limb(mb, R, [surf(t, ang+.08*math.sin(t*9+i), .99) for t in (t0, (t0+t1)/2, t1)], lambda t: .004+.024*math.sin(math.pi*min(.95, max(.05, t))), R.choice(('#96805E', '#64523C', '#A48E6A')), 6, .15, .2, .2, i, CLEAN, False)
    n = L3(24, 14, 8); o = getattr(mb, 't', None); mb.t = None
    for t, out in ((0, -1), (1, 1)):                                                              # teste tagliate: anelli scuri e chiari
        ph = R.uniform(0, 6); rings = (.0, .14, .30, .46, .62, .76, .86, 1.0); cols = ('#3E2C1C', '#8A6A44', '#5C442C', '#94744C', '#604830', '#86683F', '#3A2A1C', '#4E3C28')
        if C.lod == 2: rings, cols = (.0, .6, 1.0), ('#3E2C1C', '#7A5C3A', '#4E3C28')
        vs, cs, us = [], [], []
        for j, (q, col) in enumerate(zip(rings, cols)):
            c = hx(col)
            for i in range(n+1):
                an = 6.2832*(i % n)/n; crack = .45 if abs((an-ph+3.14) % 6.28-3.14) < .16 else 1.
                vs.append(surf(t, an, q*(1+.05*n3((math.cos(an)*2, math.sin(an)*2, t), 1.)))+ax*out*(.012*(1-q))); cs.append(tuple(v*crack for v in c)); us.append(uv(ENDS[0], .5+.46*q*math.cos(an), .5+.46*q*math.sin(an)))
        F = [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(len(rings)-1) for i in range(n)]
        mb.add(vs, F if out > 0 else [f[::-1] for f in F], us, cs, smooth=False)
    mb.t = o
    for i in range(L3(22, 12, 6)):
        t = R.uniform(.08, .97); ang = 1.5708+R.gauss(0, .55)
        moss(mb, R, surf(t, ang, .99), R.uniform(.055, .125), R.choice(SMUSCHIO), .35, .08)
    for i in range(L3(13, 7, 3)):
        t = R.random(); sg = R.choice((-1, 1)); p = a.lerp(b, t)+side*sg*R.uniform(.28, .46)
        moss(mb, R, (p.x, p.y, .045), R.uniform(.09, .17), R.choice(SMUSCHIO), .42)
    for i in range(L3(11, 7, 4)):                                                                 # lenticchie d'acqua e fogliame a terra
        an, q = R.uniform(0, 6.3), R.uniform(.65, 1.05); mf_pad(mb, R, (math.cos(an)*1.45*q, math.sin(an)*.72*q, .045), R.uniform(.035, .06)*L3(1, 1.2, 1.6), (0, 0, 1), '#5C8A32', R.uniform(0, 6))
    for x, y in ((-.85, .42), (.55, .48), (1.18, -.22), (.10, -.52)):
        for i in range(L3(12, 6, 2)): mf_blade(mb, R, (x+R.gauss(0, .04), y+R.gauss(0, .04), .01), R.uniform(.16, .40), .016, R.uniform(.15, .6), R.uniform(0, 6.3), R.choice(MF_DRY))
    ang = math.degrees(math.atan2(ax.y, ax.x))
    return mb, [((-1.11, -.27, -.1), (1.12, .27, .50), 'rot', ang)]


DET_FLORA = {f.__name__: f for f in (marsh_tuft_cattail, marsh_tuft_iris, marsh_tuft_marigold, marsh_tuft_cottongrass, marsh_moss_mound, marsh_fungus_stump, marsh_dead_snag2, marsh_fallen_log2)}
