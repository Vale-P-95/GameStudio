# ---------- Cedar Deep: gola con i ponti e villaggio dei boscaioli (concept 01-cedar-ponti e 02-cedar-boscaioli)
# Tronchi di riferimento del livello: raggio 3,5 m. Ponti lungo X con quota 0 = piano di arrivo; scale e scivolo partono dal piede e salgono verso +Y.
BARK, CUT, CEDAR, DECK_, ROPE_ = '#A85C3C', '#F0B468', '#A85A3C', '#A9835A', '#D2B480'
_w = W_PAINT[3]; CLEAN = (_w[0]+_w[2]*.2, _w[1], _w[2]*.8, _w[3])                                 # striscia di legno senza chiodi, per tronchi e scivolo
def bark_log(mb, R, p0, p1, r0, r1=None, top=None, caps=(1, 1), stubs=0, col=BARK, seg=None):
    """Tronco grande con la corteccia a solchi profondi. top = quota (in raggi) dello spianato superiore, lasciato a legno vivo con i segni dell'ascia."""
    p0, p1 = Vector(p0), Vector(p1); r1 = r1 or r0*.92; ax = p1-p0; L = ax.length; ax.normalize(); up = Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((0, 1, 0)); sx = ax.cross(up).normalized(); sy = sx.cross(ax)
    K_ = 2*max(1, round(math.pi*r0/.9)); n = L3(max(28, round(r0*76)), 26, 12); n = max(1, round(n/K_))*K_ if C.lod < 2 else n; m = seg or max(2, round(L/L3(.36, 1.2, 3.))); H_ = max(1, round(m*2.4/L))   # i giri di trama cadono sui vertici: niente toppe stirate
    sd = R.uniform(0, 90); nr = max(7, round(r0*14)); bk, ct = hx(col), hx(CUT); o = getattr(mb, 't', None); mb.t = None; vs, cs, us, fs = [], [], [], []
    ph = [R.uniform(0, 6.28) for _ in range(3)]
    for j in range(m+1):
        t = j/m; r = lerp(r0, r1, t); c = p0+ax*(L*t)
        for i in range(n+1):
            a = 2*math.pi*(i % n)/n; w = a+.16*n3((L*t*.55, math.cos(a), math.sin(a)), 1., sd); g = abs(math.sin(w*nr*.5+ph[0]+.5*math.sin(L*t*1.1+ph[1])+1.9*n3((L*t*.7, math.cos(a)*2.6, math.sin(a)*2.6+sd), 1.5))); g = min(1, g*1.35); k = .062*(g-1)*(1 if C.lod < 2 else 0)+.05*n3((math.cos(a)*2, math.sin(a)*2, L*t*.6+sd), 1.4)
            q = r*(1+k); x, y = math.cos(a)*q, math.sin(a)*q; flat = top is not None and y > top*r; d = .30+.72*g+.14*n3((L*t*1.7, math.cos(a)*3, math.sin(a)*3+sd), 1.6)
            if flat: y = top*r+.012*n3((x*2.5, L*t*3.2, sd), 1.8); d = .92+.16*n3((x*3, L*t*4, sd), 1.7)-.20*(abs(x) > r*math.sqrt(max(0, 1-top*top))*.88)
            vs.append(c+sx*x+sy*y); cs.append(tuple(max(.05, d)*z for z in (ct if flat else bk))); us.append(uv(CLEAN, tri_wave(j/H_), tri_wave(x/.9) if flat else tri_wave(K_*i/n)))
    for j in range(m):
        for i in range(n): b = j*(n+1)+i; fs.append((b, b+n+1, b+n+2, b+1))
    mb.add(vs, fs, us, cs)
    for e, on in ((0, caps[0]), (1, caps[1])):                                                    # testa segata: anelli, crepe a raggiera
        if not on: continue
        rg = [vs[e*m*(n+1)+i] for i in range(n)]; ctr = (p1 if e else p0)+ax*(.03 if e else -.03)*r0; rr = [ctr+(p-ctr)*.90+ax*(.02 if e else -.02) for p in rg]; er = ENDS[0]; U = lambda k: [uv(er, .5+k*math.cos(2*math.pi*i/n), .5+k*math.sin(2*math.pi*i/n)) for i in range(n)]
        F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)]; F = [f[::-1] for f in F] if e else F
        mb.add(rg+rr+[ctr], F, U(.48)+U(.42)+[uv(er, .5, .5)], [tuple(.55*z for z in bk)]*n+[(.95, .90, .84)]*n+[1.05]*1, smooth=False)
        if C.lod == 0:
            for _ in range(5): a = R.uniform(0, 6.28); d = sx*math.cos(a)+sy*math.sin(a); s_ = ax.cross(d)*r0*.018; q = ctr+ax*(.012 if e else -.012); l = r0*R.uniform(.35, .8); k = [q+d*r0*.08-s_*.3, q+d*l, q+d*r0*.08+s_*.3+d*l*.3]; mb.add(k, [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [(.20, .13, .09)]*3, smooth=False)
    mb.t = o
    with tint(mb, col):
        for _ in range(stubs): t = R.uniform(.12, .9); a = R.choice((R.uniform(-.9, .3), R.uniform(2.8, 4.1))); d = sx*math.cos(a)+sy*math.sin(a); p = p0+ax*(L*t)+d*r0*.9; log(mb, R, p, p+d*r0*R.uniform(.25, .6)+ax*R.uniform(-.1, .2), r0*.12, r0*.09, wob=.2, seg=1)
def frond(mb, T, k, c=(.8, .8, 1.1, .9)):
    """Lamina di foglia: faccia unica nel materiale dell'erba (doppia faccia, senza contorno)."""
    r = BLADES[k]; mb.add(T, [tuple(range(len(T)))], [uv(r, .3+.4*(i % 2), .4+.1*i) for i in range(len(T))], list(c)[:len(T)]+[.8]*(len(T)-len(c)), mat=1)
def fern(mb, R, x, y, z, s=.6, k=7):
    """Felce: fronde ad arco con i lobi ai due lati."""
    if C.lod == 2: return
    for i in range(L3(k, k//2+1, 0)):
        a = 6.28*i/k+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); l = s*R.uniform(.7, 1.15); m = L3(8, 3, 2); P_ = [Vector((x, y, z))+d*l*t+Vector((0, 0, l*(1.1*t-1.05*t*t))) for t in (j/m for j in range(m+1))]; g = R.choice((0, 2, 2)); q_ = R.uniform(.62, .95)
        with tint(mb, '#FFFFFF'):
            for j in range(m):
                q = l*.22*math.sin(math.pi*min(1, (j+.8)/m))+.01; b, c = P_[j], P_[j+1]
                for sg in (-1, 1): frond(mb, [b, c, b.lerp(c, .8)+w*sg*q-Vector((0, 0, q*.35)), b.lerp(c, .2)+w*sg*q*.8-Vector((0, 0, q*.2))][::sg], g, tuple(q_*z for z in ((.6, .7, 1.1, .95) if sg > 0 else (.95, 1.1, .7, .6))))
def cushion(mb, R, p, s, col):
    """Cuscino di muschio: cupola bassa dal bordo irregolare, liscia e vellutata."""
    n, m = L3(9, 6, 4), L3(3, 2, 1); sd = R.uniform(0, 90); a0 = R.uniform(0, 6.3); rs = S_PAINT[R.choice((0, 3, 4, 7))]; h = s*R.uniform(.34, .50); vs, us, cs = [p+Vector((0, 0, h))], [uv(rs, .5, .5)], [1.12]
    for j in range(1, m+1):
        for i in range(n):
            a = a0+2*math.pi*i/n; t = j/m; k = s*t*(1+.55*n3((math.cos(a), math.sin(a), sd), 1.1)); vs.append(p+Vector((math.cos(a)*k*1.25, math.sin(a)*k*.9, h*(1-t**2.2)*(1+.25*n3((math.cos(a)*2, math.sin(a)*2, sd+t*3), 1.))-.03*s*(t == 1)))); us.append(uv(rs, .5+.4*t*math.cos(a), .5+.4*t*math.sin(a))); cs.append(lerp(1.08, .55, t**1.5))
    with tint(mb, col): mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs)
def moss_run(mb, R, f, k, w=(.10, .30)):
    """Cuscini di muschio a grappoli e ciuffi d'erba lungo una linea f(t)."""
    for _ in range(L3(k, k//2, k//5)):
        t = R.random(); s_ = R.uniform(*w); g = R.choice(('#5F7A34', '#6E8A3C', '#4F6A2E', '#8A9A48'))
        for i in range(L3(3, 1, 1)):
            p = f(min(1, max(0, t+R.gauss(0, .006)*i))); q = s_*R.uniform(.55, 1.)*L3(1, 1.4, 1.9)
            cushion(mb, R, Vector((p.x+R.gauss(0, s_*.5), p.y+R.gauss(0, s_*.22), p.z-s_*.10)), q*.72, g)
        for _ in range(L3(9, 2, 1)): blade(mb, R, (p.x+R.gauss(0, s_*.7), p.y+R.gauss(0, s_*.35), p.z), R.uniform(.09, .26), .022, R.uniform(.4, 1.3), R.uniform(0, 6.28), 1, .85)
def rope_line(mb, R, P_, s=.12, r=.026, zs=(1.0, .52), posts=True, rad=.075, drop=.25):
    """Pali piantati nei punti P_ e due corde che fanno pancia da uno all'altro, con i giri di legatura."""
    if posts:
        for p in P_: log(mb, R, p-Vector((0, 0, drop)), p+Vector((R.gauss(0, .02), R.gauss(0, .02), zs[0]+.14)), rad, rad*.88, wob=.14, seg=2)
    for z in zs:
        for a, b in zip(P_, P_[1:]): cord(mb, sag(tuple(a+Vector((0, 0, z))), tuple(b+Vector((0, 0, z))), s*(b-a).length/3), r)
        if C.lod == 0: [wrap(mb, p.x, p.y, p.z+z-.04, rad*1.12, 2) for p in P_]
def hang_rope(mb, a, b, r=.02): cord(mb, [Vector(a).lerp(Vector(b), i/3) for i in range(4)], r)
def forest_log_bridge(R):
    """Cedro abbattuto spianato sopra: luce 18 m, piano largo 2,4 m, corrimano di corda."""
    mb = MB(); r, h = 1.56, .64; E = 10.4; bark_log(mb, R, (-E, 0, -r*h), (E, 0, -r*h), r*1.03, r*.97, top=h, stubs=5); W = 1.12
    for sg in (-1, 1): rope_line(mb, R, [Vector((x, sg*W+R.uniform(-.03, .03), 0)) for x in (-9.6, -6.2, -3.1, 0, 3.2, 6.3, 9.6)], .16, .030, rad=.085)
    for sg in (-1, 1):
        for x in (-E+.35, E-.35): log(mb, R, (x, sg*1.42, -1.3), (x, sg*1.42, 1.55), .16, .13, wob=.16); wrap(mb, x, sg*1.42, 1.02, .165, 4); cord(mb, sag((x, sg*1.42, 1.05), (math.copysign(9.6, x), sg*W, 1.0), .05), .03)
        moss_run(mb, R, lambda t, sg=sg: Vector((lerp(-E, E, t), sg*(1.20+.16*math.sin(t*40)), -.05-.12*abs(math.sin(t*23)))), 70)
        moss_run(mb, R, lambda t, sg=sg: Vector((sg*lerp(E-1.6, E, (t*7.3) % 1), math.copysign(lerp(.85, 1.25, abs(2*t-1)), t-.5), -.02)), 14)
        for x in (-7.9, -1.6, 4.6, 8.6): fern(mb, R, x*sg, sg*1.36, -.28, .62)
    for sg in (-1, 1):                                                                            # edera e licheni a tralci che pendono dai fianchi del tronco
        for q, x in enumerate((-9.1, -7.0, -5.2, -2.6, -.4, 2.1, 4.3, 6.4, 8.7)):
            with put(mb, 0, 0, 0, 0 if sg < 0 else 180): falls(mb, R, x*sg+R.uniform(-.3, .3), -.30, R.uniform(.7, 1.7), R.uniform(.7, 2.0), R.choice((4, 5, 7)), -1.62, .13, 50+q+20*sg)
    return mb, [((-E, -1.2, -1.6), (E, 1.2, 0)), ((-E, -1.5, -2.), (E, 1.5, -.75))]
def forest_rope_bridge(S, W, D):
    """Ponte di corda: S luce, W larghezza del piano, D freccia al centro."""
    def go(R):
        mb = MB(); H = S/2; z = lambda x: -D*(1-min(1, abs(x)/H)**2); n = L3(round(S/.27), round(S/.42), round(S/1.0)); gone = set() if C.lod else {n//2+7, n//3}
        for i in range(n):
            x = -H+S*(i+.5)/n; sl = math.atan2(z(x+.1)-z(x-.1), .2)
            if i in gone: continue
            w = W*R.uniform(.94, 1.1); half = C.lod == 0 and R.random() < .05
            with tint(mb, R.choice((DECK_, '#B8926A', '#97734E', '#A47C50'))): plank(mb, R, (x, (w*.2 if half else R.uniform(-.04, .04)), z(x)-.035), (S/n*.86, w*(.6 if half else 1), .065), Matrix.Rotation(-sl, 4, 'Y') @ Matrix.Rotation(R.gauss(0, .035), 4, 'Z'), long=1)
        k = L3(36, 18, 8); pt = lambda y, dz, s=1.: [Vector((x, y, z(x)*s+dz)) for x in (-H+S*i/k for i in range(k+1))]
        for y in (-W*.36, W*.36): cord(mb, pt(y, -.10), .045)
        m = round(S/1.2)
        for sg in (-1, 1):
            top = lambda x: z(x)*1.0+.98-.10*(1-(x/H)**2); ys = lambda x: sg*(W/2+.12+.10*(1-(x/H)**2)); hi = [Vector((x, ys(x), top(x))) for x in (-H+S*i/k for i in range(k+1))]; hi = [Vector((-H-.22, sg*(W/2+.20), .97))]+hi[1:-1]+[Vector((H+.22, sg*(W/2+.20), .97))]; cord(mb, hi, .040); cord(mb, [Vector((p.x, p.y-sg*.05*(0 < i < k), p.z-.45)) for i, p in enumerate(hi)], .024)
            for i in range(1, m):
                x = -H+S*i/m; a = Vector((x, ys(x), top(x))); b = Vector((x, sg*W*.40, z(x)-.09)); cord(mb, [a, a.lerp(b, .5)+Vector((0, sg*.03, 0)), b], .020)
                if C.lod == 0: wrap(mb, x, a.y, a.z-.03, .05, 1)
        for e in (-1, 1):
            for sg in (-1, 1):
                x, y = e*(H+.22), sg*(W/2+.22); log(mb, R, (x, y, -1.1), (x+e*.06, y, 1.55), .17, .14, wob=.16); wrap(mb, x, y, .90, .185, 6); wrap(mb, x, y, -.12, .185, 4); cord(mb, sag((x, y, 1.0), (e*(H+1.5), y*1.35, .0), .05), .04); log(mb, R, (e*(H+1.5), y*1.35, -.5), (e*(H+1.42), y*1.35, .22), .075, wob=.15, seg=1)
                fern(mb, R, x+e*.2, y+sg*.25, -.05, .5)
            moss_run(mb, R, lambda t, e=e: Vector((e*(H+.12), lerp(-W/2-.4, W/2+.4, t), -.04)), 7, (.05, .12)); log(mb, R, (e*(H+.05), -W/2-.42, -.16), (e*(H+.05), W/2+.42, -.16), .13, wob=.12)
            y = -e*(W/2+.22); log(mb, R, (e*(H+.24), y-e*.1, 1.42), (e*(H+.24), y-e*.62+e*.0, 1.60), .05, wob=.12, seg=1); lantern(mb, R, e*(H+.24), y-e*.52, 1.52)
        q = 12; return mb, [((-H+S*i/q, -W/2, min(z(-H+S*i/q), z(-H+S*(i+1)/q))-.25), (-H+S*(i+1)/q, W/2, 0), z(-H+S*i/q), z(-H+S*(i+1)/q), 'x') for i in range(q)]
    return go
def root(mb, R, P_, r0, r1, col='#A0603F', w=1.1):
    """Radice nodosa: tubo unico e storto lungo i punti P_, che si assottiglia."""
    P_ = [Vector(p) for p in P_]; m = (len(P_)-1)*L3(5, 2, 1); n = L3(9, 6, 4); sd = R.uniform(0, 90); Q = []
    for i in range(m+1):                                                                          # curva morbida (Catmull-Rom) con un poco di storto
        t = i/m*(len(P_)-1); a = min(int(t), len(P_)-2); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(len(P_)-1, a+2)]
        p = .5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3); Q.append(p+Vector([n3((i*.31, h*7, sd), 1.)*r0*w for h in range(3)]))
    vs, cs, us, c = [], [], [], hx(col); o = getattr(mb, 't', None); mb.t = None; s_ = None; run = 0.
    for i, p in enumerate(Q):
        run += (p-Q[i-1]).length/2.2 if i else 0
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_); rr = lerp(r0, r1, (i/m)**.8)*(1+.22*n3((i*.55, sd, 1), 1.))
        for k in range(n+1): a = 2*math.pi*(k % n)/n; g = 1+.16*math.sin(3*a+i*.4+sd); vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr*g); cs.append(tuple(max(.05, (.62+.40*(g-.84)/.32))*z for z in c)); us.append(uv(CLEAN, tri_wave(run), .08+.84*tri_wave(2*k/n)))
    F = [(i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k) for i in range(m) for k in range(n)]; vs += [Q[0], Q[-1]]; us += [us[0]]*2; cs += [cs[0]]*2; e = m*(n+1); mb.add(vs, F+[((k+1), k, len(vs)-2) for k in range(n)]+[(e+k, e+k+1, len(vs)-1) for k in range(n)], us, cs, smooth=True); mb.t = o
def forest_root_stairs(R):
    """Scala di pietra tenuta dalle radici: sale 2,5 m in 4 m, larga 2 m. Le rampe si mettono in fila."""
    mb = MB(); H, L, W, n = 2.5, 4., 1., 14; rise, run = H/n, L/n
    for i in range(n):
        y, z = i*run, (i+1)*rise
        with tint(mb, R.choice(('#9A96A0', '#A8A2A6', '#8C8A9A', '#B0A8A0'))):
            k = R.choice((1, 2, 2)) if C.lod < 2 else 1; c = [-W]+([R.uniform(-.35, .35)] if k == 2 else [])+[W]
            for a, b in zip(c, c[1:]):
                w = b-a-.02; q = [Vector((a+.01, y-.05-R.uniform(0, .05), 0)), Vector((b-.01, y-.05-R.uniform(0, .05), 0)), Vector((b-.01, y+run+.05, 0)), Vector((a+.01, y+run+.05, 0))]; zt = [z+R.uniform(-.012, .008) for _ in range(4)]; ch = .022
                T = [Vector((p.x+(ch if j in (0, 3) else -ch), p.y+(ch if j < 2 else 0), zt[j])) for j, p in enumerate(q)]; M_ = [Vector((p.x, p.y, zt[j]-ch)) for j, p in enumerate(q)]; B = [Vector((p.x, p.y+.03, z-rise-.12)) for p in q]; r = R.choice(S_PAINT); u, v = R.uniform(0, .4), R.uniform(0, .6)
                mb.add(T+M_+B, [(0, 1, 2, 3)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)]+[(8+j, 8+(j+1) % 4, 4+(j+1) % 4, 4+j) for j in range(4)], [uv(r, u+(p.x-a)*.55, v+(p.y-y+z-p.z)*.8) for p in T+M_+B], [1.16]*4+[.86]*4+[.40]*4, smooth=False)
    for sg in (-1, 1):                                                                            # fianchi di roccia e radici che fanno da cordolo
        for i in range(L3(34, 16, 7)):
            t = R.random(); y = t*L; zt = t*H; zz = R.uniform(-.2, max(-.1, zt-.15)); s_ = R.uniform(.35, .8)
            with tint(mb, R.choice(('#7E7A88', '#8A8590', '#6E6C7C'))): chunk(mb, R, (sg*(W+.16), y, zz), (s_*.6, s_*1.1, s_*1.2))
        f = lambda t, a=0, sg=sg: Vector((sg*(W+.10+.16*math.sin(t*7+a+sg)), t*(L+.5)-.35, t*(H+.05)+.05+.12*math.sin(t*9+a)))
        root(mb, R, [f(i/7, 0) for i in range(8)][::-1], .17, .07); root(mb, R, [f(i/6, 2.4)+Vector((sg*.16, 0, -.10)) for i in range(7)][::-1], .12, .045)
        for i in range(5):                                                                        # radici che scendono lungo la roccia
            t = R.uniform(.25, 1.); a = f(t, 0); m = a+Vector((sg*R.uniform(.12, .3), R.uniform(-.3, .2), -a.z*.45)); root(mb, R, [a, m, Vector((m.x+sg*.12, m.y+R.uniform(-.4, .2), -.15))], .085, .03)
        moss_run(mb, R, lambda t, f=f, sg=sg: f(t)+Vector((sg*R.uniform(-.05, .25), 0, R.uniform(-.1, .14))), 30, (.08, .22))
        for t in (.12, .45, .8): p = f(t); fern(mb, R, p.x+sg*.18, p.y, p.z, .5)
    for t, x in ((.32, .3), (.71, -.4)): z = (int(t*n)+1)*rise+.02; root(mb, R, [Vector((-W-.1, t*L+.1, z)), Vector((x, t*L-.02, z+.03)), Vector((W+.1, t*L+.12, z-.02))], .055, .03)
    rope_line(mb, R, [Vector((W+.22, y, y/L*H)) for y in (.15, 2.0, 3.85)], .14, .028, drop=.5)
    return mb, [((-W, 0, -.4), (W, L, 0), 0., H), ((-W-.35, .4, -.4), (-W, L, 0), .1, H+.1), ((W, .4, -.4), (W+.35, L, 0), .1, H+.1)]
# --- legno del piazzale: stessa forma e stessi colori nei tre livelli. Ogni pezzo prende i numeri da un caso suo, estratto prima di ogni ramo sul livello.
LG_HEAD, LG_MID = (1., .84, .70), (.86, .60, .42)                                                # taglio fresco: quasi neutro sul bordo (l'atlante ha gia' anelli e oro), appena piu' caldo al centro
def _lg_log(mb, Q, p0, p1, r0, r1=None, col=BARK, K=6, step=(.6, 2.2, 4.4), cracks=5, heads=(1, 1), back=1, wide=.42):
    """Tronco segato con la corteccia a K creste larghe e solchi scuri. I vertici stanno sempre su solco e cresta: da lontano restano le stesse righe."""
    p0, p1 = Vector(p0), Vector(p1); r1 = r1 or r0*.95; ax = p1-p0; L = ax.length; ax.normalize(); up = Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((0, 1, 0)); sx = ax.cross(up).normalized(); sy = sx.cross(ax)
    q = random.Random(Q.randrange(1 << 30)); sd = q.uniform(0, 90); w = 6.28319/K; A = [w*(k+q.uniform(-.17, .17)) for k in range(K)]; tone = [q.uniform(.74, 1.14) for _ in range(K)]; fl = [q.random() < .5 for _ in range(K)]; hs = [q.randrange(1 << 30) for _ in (0, 1)]; u0 = [(q.uniform(0, .32), q.random() < .5) for _ in range(K)]
    T = max(1, round(L/3)); m = max(T, round(L/L3(*step)/T)*T); X_ = L3((0, .13, .40, .74, .90), (0, .16, .5, .84) if r0 < .6 else (0, .22, .72), (0, .5)); n = K*len(X_); dp = min(.24*w*r0, .10*r0); bk = hx(col); lo = L3(.26, .27, .38 if r0 > .6 else .52)
    # i solchi vicini serpeggiano insieme e non si incrociano mai; piegano solo dove anche il modello lontano ha un giro di punti
    N = max(T, round(L/step[2]/T)*T)
    def bend(F, d): t = d/L*N; j = min(N-1, int(t)); t -= j; return lerp(F(L*j/N), F(L*(j+1)/N), lerp(t, t*t*(3-2*t), .6))
    way = [(lambda d, k=k: n3((d*.34+sd, math.cos(w*k)*K*.09, math.sin(w*k)*K*.09), 1.)) for k in range(K)]; fade = [(lambda d, k=k: min(1, max(.18, .80+1.3*n3((d*.5, k*2.3+9, sd), 1.)))) for k in range(K)]
    ang = lambda k, d: A[k % K]+w*(k//K*K)+wide*w*bend(way[k % K], d); deep = lambda k, d: bend(fade[k % K], d); vs, cs = [], []
    for j in range(m+1):
        d = L*j/m; c = p0+ax*d; r = lerp(r0, r1, j/m)
        for k in range(K):
            a0, a1, e0, e1 = ang(k, d), ang(k+1, d), deep(k, d), deep(k+1, d); hi = tone[k]*(1+.20*n3((d*.45, k*3.1, sd+4), 1.)); hi *= 1+(.10*n3((d*3.4, k*5.3, sd), 1.) if C.lod == 0 else 0)
            for x in X_:
                a = lerp(a0, a1, x); g = min(1, min(x, 1-x)/.20); g = g*(2-g); e = e0 if x < .5 else e1; q_ = r*(1+.03*n3((math.cos(a)*1.4, math.sin(a)*1.4, d*.5+sd), 1.))-dp*e*(1-g)-.18*dp*abs(2*x-1)**2
                vs.append(c+(sx*math.cos(a)+sy*math.sin(a))*q_); cs.append(tuple(min(1, z*hi*lerp(1-(1-lo)*e, 1, g)) for z in bk))
    s = len(X_); at = lambda j, i: j*n+i % n; fs = [(at(j, i), at(j+1, i), at(j+1, i+1), at(j, i+1)) for j in range(m) for i in range(n)]
    def U(fi, v): i = fi % n; k = i//s; x = X_[v % n % s] if v % n//s == k else 1.; t = tri_wave((v//n)/m*T); return uv(CLEAN, u0[k][0]+.68*(1-t if u0[k][1] else t), .04+.92*(1-x if fl[k] else x))
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, fs, U, cs)
    for e in (0, 1):
        if heads[e]: _lg_head(mb, hs[e], vs[e*m*n:e*m*n+n], p1 if e else p0, ax if e else -ax, sx, sy, r1 if e else r0, bk, cracks if C.lod < 2 or r0 > .3 and e == 0 or r0 > .6 else 0, 1 if e == 0 else back)
    mb.t = o


def _lg_head(mb, seed, rim, c, ax, sx, sy, r, bk, cracks, fine=1):
    """Testa segata: labbro di corteccia, disco chiaro con gli anelli dell'atlante (il cuore rosso di Cedar Deep, largo due terzi, resta fuori dalla mappa) e crepe a cuneo dall'orlo."""
    q = random.Random(seed); n = len(rim); h = n if C.lod == 2 and fine > 0 and n < 20 and not .15 < r < .2 else n//2; rim = rim[1:]+rim[:1] if C.lod == 2 and h < n else rim; a0 = q.uniform(0, 6.28); er = ENDS[q.randrange(2)]; ecc = sx*q.uniform(-.07, .07)*r+sy*q.uniform(-.07, .07)*r; out = ax*r*.02
    th = [math.atan2((p-c).dot(sy), (p-c).dot(sx)) for p in rim[::n//h]]; D = [c+(sx*math.cos(a)+sy*math.sin(a))*min(r*(.90 if h > 6 else .95), (p-c).length*.965)+out for a, p in zip(th, rim[::n//h])]
    lip = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)] if h == n else [f for i in range(h) for f in ((2*i, 2*i+1, n+i), (2*i+1, (2*i+2) % n, n+(i+1) % h, n+i))]; turn = (rim[1]-rim[0]).cross(c-rim[0]).dot(ax) < 0; O = lambda F: [f[::-1] for f in F] if turn else F
    if C.lod == 2 and fine < 0:                                                                   # testa di dietro da lontano: un ventaglio solo, orlo bruno compreso
        mb.add(list(rim)+[c+out], O([(i, (i+1) % n, n) for i in range(n)]), [uv(PLASTER, .3, .5)]*(n+1), [tuple(.66*z for z in hx('#EFA452'))]*n+[hx('#EFA452')], smooth=False); return
    mb.add(list(rim)+D, O(lip), [uv(CLEAN, .3+.03*(i % 5), .45) for i in range(n+h)], [tuple(.50*z for z in bk)]*n+[tuple(.26*z for z in bk)]*h, smooth=False)
    at = lambda a, k: uv(er, .514+k*math.cos(a+a0), .467+k*math.sin(a+a0)); mid = lambda i: th[i]+((th[(i+1) % h]-th[i]+9.42478) % 6.28319-3.14159)/2
    if r < .6: mb.add(D+[c+ecc+out], O([(i, (i+1) % h, h) for i in range(h)]), lambda f, i: at(mid(f), .325) if i == h else at(th[i], .425), [LG_HEAD]*h+[LG_MID], smooth=False)
    else:                                                                                         # testa grande: l'atlante sarebbe sfocato, gli anelli sono strisce sottili vere, storte tutte allo stesso modo
        sd = q.uniform(0, 90); ws = [(k+q.uniform(-.022, .022), q.uniform(.010, .021), q.uniform(.0, 1.)) for k in (.89, .77, .64, .51, .38, .25, .12)]; g = hx('#FFA66A'); g1 = hx('#EC8E50'); dk = hx('#8E4E28'); sm = [uv(PLASTER, .3+.12*math.cos(a), .5+.12*math.sin(a)) for a in th]
        mb.add(D+[c+ecc+out], O([(i, (i+1) % h, h) for i in range(h)]), sm+[uv(PLASTER, .3, .5)], [tuple(z*L3(1, 1, .95)*(1+.10*n3((math.cos(a)*1.5, math.sin(a)*1.5, sd), 1.)) for z in g) for a in th]+[g1], smooth=False)
        for k, w_, t_ in ws[:L3(7, 7, 0)]:
            V = [(sx*math.cos(a)+sy*math.sin(a))*r*.89*(e*(1+.05*n3((math.cos(a)*1.3, math.sin(a)*1.3, sd+k), 1.)))+c+ecc*(1-k)+out+ax*.008 for e in (k, k-w_) for i, a in enumerate(th)]
            mb.add(V, O([(i, (i+1) % h, h+(i+1) % h, h+i) for i in range(h)]), sm+sm, [tuple(lerp(a, b, .35+.4*t_) for a, b in zip(dk, g))]*2*h, smooth=False)
    for i in range(cracks):
        a = 6.28319*(i+q.uniform(-.3, .3))/cracks; l = q.uniform(.12, .55); wd = q.uniform(.012, .024)*r*min(1.3, .5+.32/r); d = sx*math.cos(a)+sy*math.sin(a); s_ = ax.cross(d)*wd; b = c+out*1.35+ax*.003
        mb.add([b+d*r*.885-s_, b+d*r*.885+s_, b+ecc*.5+d*r*l], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [(.30, .13, .06)]*3, smooth=False)


def _lg_beam(mb, Q, a, b, w, t, side, col, ends=1):
    """Trave squadrata con l'ascia, larga w lungo side e spessa t: spigoli tagliati e un filo d'incurvatura da vicino, testate a legno vivo."""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; d /= L; X = Vector(side); X = (X-d*X.dot(d)).normalized(); Y = d.cross(X); q = random.Random(Q.randrange(1 << 30)); k0, v0, bow, tw = q.uniform(.88, 1.08), q.random(), q.uniform(-.012, .012)*min(L, 3), [q.uniform(.94, 1.06) for _ in range(4)]
    T = max(1, math.ceil(L/3.3)); m = max(T, L3(2, 1, 1)); m = math.ceil(m/T)*T; e = min(w, t)*.13; P_ = [(-w/2+e, -t/2), (w/2-e, -t/2), (w/2, -t/2+e), (w/2, t/2-e), (w/2-e, t/2), (-w/2+e, t/2), (-w/2, t/2-e), (-w/2, -t/2+e)] if C.lod == 0 else [(-w/2, -t/2), (w/2, -t/2), (w/2, t/2), (-w/2, t/2)]; n = len(P_); c = hx(col); o = getattr(mb, 't', None); mb.t = None
    G = [[a+d*(L*j/m)+X*(x*(1+.05*math.sin(j*2.+v0*6))+bow*math.sin(math.pi*j/m))+Y*y for x, y in P_] for j in range(m+1)]
    for i in range(n):
        i1 = (i+1) % n; cut = n == 8 and i % 2; f = k0*(1.16 if cut else tw[i//2 if n == 8 else i]); vs = [g[z] for g in G for z in (i, i1)]; sp = min(.86, math.dist(P_[i], P_[i1])/.30); lo = v0*(1-sp)
        mb.add(vs, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], [uv(CLEAN, tri_wave(j/m*T*min(1, L/2.2)+(v0 if T == 1 and L < 1.1 else 0)), lo+sp*z) for j in range(m+1) for z in (0, 1)], [tuple(min(1, z*f) for z in c) for j in range(m+1) for _ in (0, 1)], smooth=False)
    if ends:
        for g, fl in ((G[0], 1), (G[-1], 0)): F = tuple(range(n)); mb.add(g, [F[::-1] if fl else F], [uv(PLASTER, .3+x*.4, .5+y*.4) for x, y in P_], [hx('#D8935A')]*n, smooth=False)
    mb.t = o


def _lg_flakes(mb, seed, x, y, rx, ry, k, big=.20, cols=('#E58A42', '#F2A860', '#C8622E', '#D97838'), z=.014):
    """Schegge e lembi a terra: le stesse in tutti i livelli, una faccia l'una."""
    q = random.Random(seed)
    for i in range(k):
        a, d = q.uniform(0, 6.28), math.sqrt(q.random()); l = big*q.uniform(.45, 1.); u = Vector((math.cos(q.uniform(0, 6.28)), 0, 0)); az = q.uniform(0, 6.28); u = Vector((math.cos(az), math.sin(az), 0)); s_ = Vector((-u.y, u.x, 0))*l*q.uniform(.14, .26); c = Vector((x+math.cos(a)*rx*d, y+math.sin(a)*ry*d, z)); h = Vector((0, 0, l*q.uniform(.06, .22))); cc = q.choice(cols)
        with tint(mb, cc): mb.add([c-u*l/2-s_, c+u*l/2-s_*.7, c+u*l/2+s_*.6+h, c-u*l/2+s_+h*.6], [(0, 1, 2, 3)], [uv(CLEAN, .3+l*.4*(j in (1, 2)), .3+.3*(j > 1)) for j in range(4)], [.86, .92, 1.06, 1.], smooth=False)


def _lg_tufts(mb, seed, pts, h=(.12, .26)):
    """Ciuffi d'erba ai piedi del pezzo, nello stesso posto a ogni distanza."""
    for i, (x, y) in enumerate(pts):
        q = random.Random(seed*97+i)
        for _ in range(L3(6, 5, 2)): blade(mb, q, (x+q.gauss(0, .09), y+q.gauss(0, .07), -.01), q.uniform(*h), L3(.034, .044, .085), q.uniform(.3, 1.), q.uniform(0, 6.28), 1, .85)


def _lg_coil(mb, Q, x, y, z, r):
    """Matassa di corda a terra; da lontano un anello solo, grosso come i giri insieme."""
    if C.lod < 2: rope_coil(mb, Q, x, y, z, r, 4); return
    cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+.10)) for a in (6.28319*i/5 for i in range(6))], .085, ROPE)


def _lg_band(mb, x, y, z, a, b, n=3):
    """Legatura attorno a un palo squadrato (mezze misure a, b): giri di corda da vicino, una fascia da lontano."""
    if C.lod == 0: [cord(mb, [Vector((x+p*a, y+q*b, z+(i-(n-1)/2)*.055)) for p, q in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8), (-1, -.8))], .03) for i in range(n)]; return
    h = n*.0275; P_ = [(x+p*a*1.06, y+q*b*1.06) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    with tint(mb, CY_ROPE): mb.add([(*p, z+s_*h) for s_ in (-1, 1) for p in P_], [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]+[(4, 5, 6, 7)], [uv(PLASTER, .3+.1*(i % 2), .3+.1*(i//4)) for i in range(8)], [.60]*4+[.70]*4, smooth=False)


LG_SPAN = (-.35, 1.3, 3.9, 6.5, 9.1, 12.)                                                        # campate dello scivolo: le assi piegano tutte negli stessi punti
def _lg_board(mb, q, P_, f, y0, y1, cols, step, cap):
    """Asse grossa che segue lo scivolo: P_ = sezione (x, quota sul piano), cols = tinta di ogni lato della sezione prima dello smusso."""
    G = [(i+j/step, lerp(a, b, j/step)) for i, (a, b) in enumerate(zip(LG_SPAN, LG_SPAN[1:])) for j in range(step)]+[(5, LG_SPAN[-1])]; G = [(t, max(y0, y)) for t, y in G if y0-.01 <= y <= y1+.001]; m = len(G)-1; n = len(P_); sd, tn, v0, bk = q.uniform(0, 90), q.uniform(.92, 1.08), q.uniform(0, .3), q.random() < .5; E = [(P_[i], P_[(i+1) % n], cols[i]) for i in range(n)]
    if C.lod == 0:                                                                                # smusso: ogni lato si accorcia e fra due lati resta una faccetta chiara
        S = []; e = .016
        for i in range(n):
            a, b = Vector(P_[i]), Vector(P_[(i+1) % n]); d = (b-a).normalized()*e; S.append((a+d, b-d, cols[i]))
        E = [x for i in range(n) for x in (S[i], (S[i][1], S[(i+1) % n][0], tuple(1.12*max(a, b) for a, b in zip(S[i][2], S[(i+1) % n][2]))))]
    Y = [y for _, y in G]
    for a, b, cc in E: mb.add([f(y, *p) for y in Y for p in (a, b)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], [uv(CLEAN, tri_wave(G[j][0]+bk), v0+.62*z) for j in range(m+1) for z in (0, 1)], [tuple(min(1, z*tn*(1+.16*n3((y*.4, a[0]*4, sd), 1.))) for z in cc) for y in Y for _ in (0, 1)], smooth=False)
    for y, fl in ((y0, 1), (y1, 0)):
        if fl and not cap[0] or not fl and not cap[1]: continue
        F = tuple(range(n)); mb.add([f(y, *p) for p in P_], [F[::-1] if fl else F], [uv(PLASTER, .3+.1*(i in (1, 2)), .5+.05*(i > 1)) for i in range(n)], [hx('#D8935A')]*n, smooth=False)


def forest_log_slide(R):
    """Scivolo dei tronchi: canala di assi grosse con le sponde aperte, consumata e chiara al centro, su cavalletti. Dislivello 6 m, lungo 12 m."""
    mb = MB(); Q = random.Random(4107); H, L = 6., 12.; k = lambda y: (lambda t: .22+(H-.22)*(t**1.55*.62+t*.38))(max(0, y/L)); mb.t = None
    dirs = lambda y: (lambda d: (d, Vector((0, -d.z, d.y))))(Vector((0, .2, k(y+.1)-k(y-.1))).normalized())
    f = lambda y, x, h: Vector((x, y, k(y)))+dirs(y)[1]*h; pale, mid, edge, out, low = (hx(c) for c in ('#D9A672', '#B87C4E', '#A5643E', '#9A5838', '#7E4A30')); st = L3(6, 2, 1)
    A, B = ((-.35, 1.3), (1.3, 6.5), (6.5, L)), ((-.35, 3.9), (3.9, 9.1), (9.1, L))              # le giunte cadono sui cavalletti, sfalsate fra un'asse e l'altra
    for x0, x1, h, c, J in ((-.55, -.185, .0, mid, B), (-.17, .17, -.012, pale, A), (.185, .55, .0, mid, B)):
        for y0, y1 in J: _lg_board(mb, Q, [(x1, h-.09), (x1, h), (x0, h), (x0, h-.09)][::-1], f, y0+.008*(y0 > 0), y1, (edge, c, edge, low), st, (y0 < 0 or C.lod < 2, y1 == L))
    for sg, J in ((-1, A), (1, B)):                                                               # sponde: assi inclinate verso fuori, bordo alto chiaro per lo sfregamento
        S = [(.50, .0), (.69, .44), (.81, .40), (.62, -.09)]; S = S if sg > 0 else [(-x, h) for x, h in S]; W = (edge, mid, out, low)
        for y0, y1 in J: _lg_board(mb, Q, S if sg > 0 else S[::-1], f, y0+.008*(y0 > 0), y1, W if sg > 0 else (out, mid, edge, low), st, (y0 < 0 or C.lod < 2, y1 == L))
    beam = lambda a, b, w, t, s, c=0, e=1: _lg_beam(mb, Q, a, b, w, t, s, ('#B06A44', '#A05C3C', '#C07A4E')[c], e or C.lod < 2)
    beam((-.80, -.16, .06), (.80, -.16, .06), .20, .14, (0, 1, 0), 2)                             # soglia a terra sotto il piede
    c = f(1.3, 0, -.09); r = c.z/2/dirs(1.3)[1].z*.985; _lg_log(mb, Q, (-.86, 1.3+r*dirs(1.3)[0].z, r), (.86, 1.3+r*dirs(1.3)[0].z, r), r, r, '#A85A3C', 6, cracks=3, back=-1)    # ceppo coricato: riempie la luce fra terra e assi
    for y in (3.9, 6.5, 9.1, 11.5):                                                               # cavalletti: traversa inclinata come il piano, due gambe che reggono anche le sponde, croce dietro
        d, u = dirs(y); c = f(y, 0, -.19); z = c.z; sp = .98+z*.09; top = z+.66 if y < 11 else H+1.25; beam(c-Vector((1.10, 0, 0)), c+Vector((1.10, 0, 0)), .20, .20, d)
        for sg in (-1, 1): beam((sg*sp, c.y, -.45), (sg*(.965 if y < 11 else .955), c.y, top), .19, .19, (0, 1, 0), 1)
        if z > 1.7: g = lambda s: lerp(sp, .97, s); [beam((sg*g(.10), c.y-sg*.13, lerp(-.45, top, .10)+.18), (-sg*g(.8), c.y-sg*.13, z-.30), .13, .08, (0, 0, 1), 2, 0) for sg in (-1, 1)]
        for sg in (-1, 1): _lg_band(mb, sg*lerp(sp, .965, .86), c.y, z+.02, .125, .12)
    beam((-1.10, f(11.5, 0, -.19).y, H+.98), (1.10, f(11.5, 0, -.19).y, H+.98), .18, .18, (0, 0, 1), 2)    # traversa del portale in cima
    for y, x, ln, r, tw in ((6.95, .03, 1.45, .205, .05),):                                       # un tronco che scende
        a, b = f(y, x-tw, r-.004), f(y+ln, x+tw, r-.004); _lg_log(mb, Q, a, b, r, r*.95, '#BC6038', 6, (.36, 1.4, 1.5), 4, back=-1)
    _lg_coil(mb, Q, 1.35, .55, .03, .30); _lg_flakes(mb, 11, 0, -.95, 1.2, .5, 8); _lg_flakes(mb, 12, .2, 2.6, 1.3, .9, 2)
    _lg_tufts(mb, 5, [(-1.05, -.2), (1.0, 1.1), (-1.0, 1.5), (-1.45, 3.8), (1.5, 4.0), (-1.6, 6.4), (1.55, 6.7), (-1.75, 9.0), (1.8, 9.2)])
    S = 10; bx = []
    for i in range(S): a, b = L*i/S, L*(i+1)/S; bx += [((-.42, a, k(a)-.5), (.42, b, 0), k(a), k(b))]+[((min(sg*.42, sg*.84), a, k(a)-.4), (max(sg*.42, sg*.84), b, 0), k(a)+.42, k(b)+.42) for sg in (-1, 1)]
    return mb, bx
def polar(r, a, z=0.): a = math.radians(a); return Vector((math.cos(a)*r, math.sin(a)*r, z))
def ring_deck(mb, R, r0, r1, a0=0, a1=360, z=0., wide=.30):
    """Assi radiali a ventaglio, ognuna con la sua lunghezza e il suo tono."""
    n = max(3, round(math.radians(a1-a0)*r1/L3(wide, wide*1.7, wide*4))); d = (a1-a0)/n
    for i in range(n):
        a = a0+d*(i+.5); g = d*.46; e, s_ = R.uniform(-.07, .10), R.uniform(-.03, .05); zt = z+R.uniform(-.008, .008); T = [polar(r0-s_, a-g, zt), polar(r1+e, a-g*.98, zt), polar(r1+e+R.uniform(-.03, .03), a+g*.98, zt), polar(r0-s_, a+g, zt)]; B = [p-Vector((0, 0, .075)) for p in T]; r = R.choice(W_PAINT); u = R.uniform(0, .3); v = R.uniform(0, .5); q = R.uniform(.74, 1.08)
        with tint(mb, R.choice((DECK_, '#B8926A', '#97734E', '#AD8052'))): mb.add(T+B, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)], [uv(r, u+(j in (1, 2, 5, 6))*(r1-r0)/2.4, v+(j in (2, 3, 6, 7))*.4) for j in range(8)], [q]*4+[q*.6]*4, smooth=False)
def ring_rail(mb, R, r, A, z=0., h=.98):
    """Parapetto di pali e traversi curvi: A angoli dei pali; None interrompe."""
    for i, a in enumerate(A):
        if a is None: continue
        p = polar(r, a, z); log(mb, R, p-Vector((0, 0, .30)), p+Vector((0, 0, h+.12)), .075, .065, wob=.14, seg=2)
        if i+1 < len(A) and A[i+1] is not None:
            b = A[i+1]; m = polar(r*1.004, (a+b)/2, z)
            for k, rr in ((h, .055), (.50*h, .042)): log(mb, R, p+Vector((0, 0, k)), polar(r, b, z+k), rr, wob=.14, seg=2, ends=(0, 0))
def forest_trunk_ring(R, hatch=False):
    """Passerella ad anello attorno a un tronco di raggio 3,5 m: piano da 3,7 a 5,6 m, varchi larghi circa 2 m a +X e -X.
    hatch = botola fra -52 e -4 gradi (in Godot da 4 a 52 gradi da +X verso +Z) per chi arriva dalla chiocciola."""
    mb = MB(); r0, r1 = 3.7, 5.6; N = 18; h0, h1 = -52, -4; hole = lambda a, q=0: hatch and h0-q < (a+180) % 360-180 < h1+q; ring_deck(mb, R, r0, r1, *((h1, h0+360) if hatch else (0, 360)))
    with tint(mb, CEDAR):
        for i in range(N):
            a = 360*(i+.5)/N
            if hole(a, 2): continue
            log(mb, R, polar(3.35, a, -.20), polar(5.72, a, -.17), .125, .105, wob=.14)
            if i % 2 == 0 or C.lod < 2: log(mb, R, polar(3.38, a, (-1.55 if hole(a, 25) else -2.15)+R.uniform(-.15, .15)), polar(5.15, a+R.uniform(-1.5, 1.5), -.26), .125, .10, wob=.16)
        for r in (4.0, 5.35):
            for i in range(N): log(mb, R, polar(r, 360*i/N, -.12), polar(r, 360*(i+1)/N, -.12), .06, wob=.12, seg=1, ends=(0, 0)) if (C.lod < 2 or r > 5) and not (r < 5 and (hole(360*i/N) or hole(360*(i+1)/N))) else None
    ring_rail(mb, R, 5.48, [a for s_ in (0, 180) for a in [s_+11+(158*i/8) for i in range(9)]+[None]])
    for a in (0, 180):
        for d in (-11, 11): p = polar(5.5, a+d); log(mb, R, p-Vector((0, 0, .4)), p+Vector((0, 0, 1.55)), .12, .10, wob=.15); wrap(mb, p.x, p.y, 1.0, .13, 3)
    if hatch:                                                                                     # testa della botola: trave, tre pali e due traversi radiali; bordo esterno rinforzato
        P_ = [polar(r, h0-1) for r in (3.86, 4.68, 5.48)]
        with tint(mb, CEDAR): log(mb, R, polar(3.35, h0-1, -.18), polar(5.72, h0-1, -.17), .125, .105, wob=.14); [log(mb, R, polar(5.50, h0+12*i, -.06), polar(5.50, h0+12*(i+1), -.06), .085, wob=.12, seg=1, ends=(0, 0)) for i in range(4)]
        for q in P_[:2]: log(mb, R, q-Vector((0, 0, .30)), q+Vector((0, 0, 1.10)), .08, .068, wob=.14, seg=2); wrap(mb, q.x, q.y, .90, .085, 2)
        for q, w in zip(P_, P_[1:]): [log(mb, R, q+Vector((0, 0, h)), w+Vector((0, 0, h)), rr, wob=.14, seg=2) for h, rr in ((.98, .055), (.49, .042))]
        moss_run(mb, R, lambda t: polar(lerp(3.75, 5.5, t), h0-1.5, .01), 7, (.06, .14))
    if C.lod < 2:                                                                                 # corda che stringe l'anello al tronco e cose lasciate sul piano
        k = L3(60, 30, 0); [cord(mb, [polar(3.56, (4+280*i/k) if hatch else 360*i/k, z+.03*math.sin(i)) for i in range(k+1)], .045) for z in (-1.98, -1.88)]
        p = polar(5.0, 62); merge(mb, basket(R, .26, .24), p.x, p.y, 0); p = polar(4.3, 118)
        with put(mb, p.x, p.y, 0): barrel(mb, R, .27, .66)
        p = polar(5.3, 250); lantern(mb, R, p.x, p.y, 1.25); p = polar(4.2, 236)
        with put(mb, p.x, p.y, 0, 30): crate(mb, R, .55, .42)
    moss_run(mb, R, lambda t: polar(R.choice((3.78, 5.55)), (lerp(h1, h0+360, t) if hatch else 360*t), .01), 34, (.07, .18))
    m = 20; rails = [((5.42, -.87, 0), (5.56, .87, 1.), 'rot', 360*i/m) for i in range(m) if i % 10]
    if hatch:                                                                                     # piano come superficie unica, con lo stesso buco
        k = 52; V_ = [tuple(polar(r, lerp(-.5, h0+360, i/k), z)) for i in range(k+1) for r in (3.5, 5.62) for z in (-.35, 0 if i else -.15)]; F_ = [f for i in range(k) for q in (4*i,) for f in ((q+1, q+3, q+7, q+5), (q, q+4, q+6, q+2), (q+2, q+6, q+7, q+3), (q, q+1, q+5, q+4))]+[(0, 2, 3, 1), (4*k, 4*k+1, 4*k+3, 4*k+2)]
        return mb, [('mesh', V_, F_), ((3.6, -.07, 0), (5.5, .07, 1.), 'rot', h0-1)]+rails
    return mb, [((3.5, -.92, -.35), (5.62, .92, 0), 'rot', 360*i/m) for i in range(m)]+rails
def forest_spiral_stair(R):
    """Scala a chiocciola attorno a un tronco di raggio 3,5 m: sale 6 m in 120 gradi, dal punto a -120 gradi fino a +X."""
    mb = MB(); H, a0, a1, n = 6., -120., 0., 30; r0, r1 = 3.45, 4.85; da = (a1-a0)/n
    for i in range(n):
        a, z = a0+da*(i+.5), H*(i+1)/n; g = da*.62; T = [polar(r0, a-g, z), polar(r1+R.uniform(-.05, .06), a-g, z), polar(r1+R.uniform(-.05, .06), a+g, z), polar(r0, a+g, z)]; B = [p-Vector((0, 0, .09)) for p in T]; r = R.choice(W_PAINT); q = R.uniform(.78, 1.08); u = R.uniform(0, .3)
        with tint(mb, R.choice((DECK_, '#B8926A', '#97734E', '#AD8052'))): mb.add(T+B, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)], [uv(r, u+(j in (1, 2, 5, 6))*.6, .1+(j in (2, 3, 6, 7))*.4) for j in range(8)], [q]*4+[q*.55]*4, smooth=False)
        if C.lod < 2 or i % 3 == 0:
            with tint(mb, CEDAR): log(mb, R, polar(3.38, a, z-.72), polar(4.62, a, z-.12), .058, wob=.14, seg=1)
    with tint(mb, CEDAR):
        k = 12
        for i in range(k): a, b = a0+(a1-a0)*i/k, a0+(a1-a0)*(i+1)/k; za, zb = H*i/k, H*(i+1)/k; log(mb, R, polar(4.72, a, za-.02), polar(4.72, b, zb-.02), .085, wob=.12, seg=2, ends=(i == 0, i == k-1))
    k = 10; P_ = [(a0+(a1-a0)*(i+.15)/k, H*(i+.15)/k) for i in range(k)]+[(a1-1, H)]
    for (a, z), (b, y) in zip(P_, P_[1:]+[(None, 0)]):
        p = polar(4.76, a, z); log(mb, R, p-Vector((0, 0, .2)), p+Vector((0, 0, 1.12)), .068, .058, wob=.15, seg=2)
        if b is not None: [log(mb, R, p+Vector((0, 0, h)), polar(4.76, b, y+h), rr, wob=.14, seg=2, ends=(0, 0)) for h, rr in ((1.0, .052), (.5, .038))]
    p = polar(4.76, P_[5][0]); lantern(mb, R, p.x, p.y, P_[5][1]+1.45); moss_run(mb, R, lambda t: polar(R.choice((3.6, 4.8)), lerp(a0, a1, t), H*t+.05), 16, (.05, .13))
    m = 48; at = lambda i, r, z: tuple(polar(r, lerp(a0, a1, i/m), H*i/m+z))                       # collisione: rampa a elica continua e parapetto, senza gradini tra un pezzo e l'altro
    V_ = [at(i, r, z) for i in range(m+1) for r, z in ((3.45, -.3), (3.45, 0), (4.72, 0), (4.72, 1.), (4.85, 1.), (4.85, -.3))]
    F_ = [(6*i+k, 6*i+(k+1) % 6, 6*i+6+(k+1) % 6, 6*i+6+k) for i in range(m) for k in range(6)]+[(5, 2, 1, 0), (5, 4, 3, 2), (6*m, 6*m+1, 6*m+2, 6*m+5), (6*m+2, 6*m+3, 6*m+4, 6*m+5)]
    return mb, [('mesh', V_, F_), ((3.45, 0, H-.3), (4.72, .5, H), 'rot', 0)]
# ---- cortile dei boscaioli
ROOF_ = ('#5A5638', '#4A4C32', '#665E3E', '#444630', '#565A34')
def lay(mb, R, a, b, w, t, side, bev=.012):
    """Asse dal punto a al punto b, larga w lungo side, spessa t."""
    d = b-a; L = d.length; d = d/L; s_ = (side-d*side.dot(d)).normalized(); n = s_.cross(d); plank(mb, R, (a+b)/2, (w, L, t), Matrix((s_, d, n)).transposed().to_4x4(), long=1, bev=bev)
def moss_mat(mb, R, f, k=1., hang=.38, joints=.34, lift=.075, W_=None):
    """Manto di muschio posato su una falda f(u, v): segue le assi, si ispessisce al colmo e pende dalla gronda. k = quanto ne copre."""
    W_, L_ = W_ or (f(1, .3)-f(0, .3)).length, (f(.5, 1)-f(.5, 0)).length; q = L3(.105, .24, .62); nu, nv, nh = max(4, round(W_/q)), max(4, round(L_/q)), L3(4, 2, 1); sd = R.uniform(0, 60); s01 = lambda x: (lambda t: t*t*(3-2*t))(min(1, max(0, x))); vs, cs, hs = [], [], []
    e = .01; flip = (f(.5+e, .3)-f(.5-e, .3)).cross(f(.5, .3+e)-f(.5, .3-e)).z < 0; dk, md, lt = hx('#242E18'), hx('#3F5224'), hx('#76853A')
    for i in range(nu+1):
        u = i/nu; x = u*W_; drop = hang*max(.12, .55+.9*n3((x*1.9, sd, 0), 1.)+.35*n3((x*5.5, sd, 3), 1.))
        for j in range(-nh, nv+1):
            v = max(0, j/nv); y = v*L_; vv = min(1-e, max(e, v)); uu = min(1-e, max(e, u)); nn = (f(uu+e, vv)-f(uu-e, vv)).cross(f(uu, vv+e)-f(uu, vv-e)).normalized(); nn = nn if nn.z > 0 else -nn
            m = .95*n3((x/1.15, y/2.1, sd), 1.)+.38*n3((x*2.3, y*1.5, sd+9), 1.)+.95*s01((v-.80)/.17)+.85*s01((.16-v)/.13)+.42*(math.cos(2*math.pi*(x+.05*n3((y*2, x, sd), 1.))/joints)-.35)*(.55+n3((x/.8, y/1.3, sd+4), 1.))+.30*(k-1)-.20
            h = s01(m/.32); lump = .5+.5*n3((x*4.2, y*4.2, sd+2), 1.); T = h*(.055+.075*lump)*(1+.5*s01((v-.85)/.12)); d = 0 if j >= 0 else -j/nh; t = lerp(-.05, lift, h)+T; o = f(u, v)
            out = (f(uu, e)-f(uu, 3*e)).normalized(); p = o+nn*t*(1-.35*d)+(out*(.16 if j >= 0 else .16+.07*math.sin(math.pi*min(1, d*.8)))+Vector((0, 0, -drop*d)) if j <= 0 else Vector())
            vs.append(p); hs.append(h); g = min(1, max(0, .28+.55*lump*h-.30*d+.30*n3((x, y, sd+6), 1.3))); c = tuple(lerp(a_, b_, g*2) for a_, b_ in zip(dk, md)) if g < .5 else tuple(lerp(a_, b_, g*2-1) for a_, b_ in zip(md, lt)); cs.append(tuple(q_*lerp(.62, 1, h) for q_ in c))
    w = nv+nh+1; F = [(a_, a_+w, a_+w+1, a_+1) for i in range(nu) for j in range(w-1) for a_ in (i*w+j,) if hs[a_]+hs[a_+w]+hs[a_+w+1]+hs[a_+1] > .55]; use = sorted({a_ for g in F for a_ in g}); ix = {a_: b_ for b_, a_ in enumerate(use)}; o_ = getattr(mb, 't', None); mb.t = None; rs = S_PAINT[R.choice((0, 3, 4, 7))]
    if F: mb.add([vs[a_] for a_ in use], [tuple(ix[a_] for a_ in (g[::-1] if flip else g)) for g in F], [uv(rs, tri_wave(a_//w/nu*W_/.7), tri_wave(a_ % w/nv*L_/.7)) for a_ in use], [cs[a_] for a_ in use])
    mb.t = o_; top = [a_ for a_ in use if hs[a_] > .8]
    for _ in range(round(W_*L_*k*L3(48, 10, 1.6)) if top else 0):                                    # erbetta e muschio alto: rompe il profilo del manto
        a_ = R.choice(top); p = vs[a_]; blade(mb, R, (p.x+R.gauss(0, .05), p.y+R.gauss(0, .05), p.z-.015), R.uniform(.03, .12), L3(.018, .04, .09), R.uniform(.3, 1.4), R.uniform(0, 6.28), 2, R.uniform(.30, .62))
def plank_roof(mb, R, f, W, courses=3, wide_=.34, moss_=1., over=.10, under=True, fascia=True, hang=.38):
    """Falda di assi scure e muschiate posate dalla gronda (v = 0) al colmo (v = 1) sulla superficie f(u, v), larga W."""
    n = max(3, round(W/L3(wide_, wide_*1.8, wide_*3.5))); K = courses if C.lod < 2 else max(1, courses//2); up = Vector((0, 0, 1))
    if under:
        fl = (f(.6, .4)-f(.4, .4)).cross(f(.5, .5)-f(.5, .3)).z < 0
        for g, o_ in ((fl, .0), (not fl, -.07)): sheet(mb, lambda u, v, o_=o_: f(u, v)+Vector((0, 0, o_-.04)), L3(6, 4, 2), L3(8, 4, 3), W_NAT[1], .46, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=g)
    with tint(mb, '#7A5A42'): [lay(mb, R, f(i/L3(4, 3, 1), 0)-up*.055, f((i+1)/L3(4, 3, 1), 0)-up*.055, .05, .15, (f(.5, .1)-f(.5, 0)).normalized()) for i in range(L3(4, 3, 1))] if fascia else None
    for k in range(K):
        for i in range(n):
            u = (i+.5)/n; v0 = max(0, k/K-over/K*2)+(R.uniform(-.03, .03) if k else R.uniform(0, .02)); v1 = min(1., (k+1)/K); a, b = f(u, v0), f(u, v1); sd = f(min(1, u+.02), (v0+v1)/2)-f(max(0, u-.02), (v0+v1)/2); w = (f((i+1)/n, v0)-f(i/n, v0)).length; nn = sd.cross(b-a).normalized(); nn = nn if nn.z > 0 else -nn
            if k == 0: a = a-(b-a).normalized()*R.uniform(.02, .16)
            a += nn*(.075+R.uniform(0, .02)); b += nn*.030
            with tint(mb, R.choice(ROOF_)): lay(mb, R, a, b, w*R.uniform(.93, 1.02), .055, sd)
    if moss_: moss_mat(mb, R, f, moss_, hang)
def horn(mb, R, p, d, r=.15, k=1.):
    """Testa di colmo scolpita: il tronco prosegue lungo d e si arriccia verso l'alto."""
    d = Vector(d).normalized(); up = Vector((0, 0, 1)); root(mb, R, [p-d*.1, p+d*.35*k+up*.04*k, p+d*.68*k+up*.26*k, p+d*.80*k+up*.60*k, p+d*.66*k+up*.86*k], r, r*.42, CEDAR, .15)
def steel(mb, P_, th=.012, col='#B4BCC2', dark=.75):
    """Lama piatta: P_ contorno nel piano XZ."""
    n = len(P_); o = getattr(mb, 't', None); mb.t = hx(col); us = [uv(PLASTER, .45+.02*math.cos(i), .5+.02*math.sin(i)) for i in range(n)]*2
    mb.add([(x, -th/2, z) for x, z in P_]+[(x, th/2, z) for x, z in P_], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], us, [1. if i % 3 else dark for i in range(n)]*2, smooth=False); mb.t = o
def saw_blade(mb, L=1.9, h=.17, teeth=26):
    """Segone a due mani: dorso curvo, denti e due impugnature."""
    k = L3(teeth, 10, 4); top = [(L*(i/8-.5), h*(.55+.45*math.sin(math.pi*i/8))) for i in range(9)]; bot = []
    for i in range(k): x = L*(.5-i/k); bot += [(x, 0), (x-L/k*.5, -.045)]
    steel(mb, bot[::-1]+top[::-1])
def axe(mb, R, p, rz=0, ry=0, L=.85):
    """Accetta: manico curvo e testa in acciaio, piantata col taglio nel punto p."""
    with put(mb, *p, rz):
        q = Matrix.Rotation(math.radians(ry), 4, 'Y'); M0 = mb.M; mb.M = M0 @ q
        steel(mb, [(-.085, .0), (.085, .0), (.045, .15), (.05, .24), (-.05, .24), (-.045, .15)], .045, '#8E969C'); steel(mb, [(-.095, -.03), (.095, -.03), (.08, .05), (-.08, .05)], .018, '#D6DCDF')
        with tint(mb, '#C79458'): root(mb, R, [Vector((-.03, 0, .19)), Vector((.30*L, 0, .31)), Vector((.64*L, 0, .47)), Vector((L*.95, 0, .57))], .026, .023, '#C79458', .3)
        mb.M = M0
def chips(mb, R, x, y, r, k, zz=0.):
    """Schegge di legno fresco sparse a terra."""
    for _ in range(L3(k, k//4, 0)): a = R.uniform(0, 6.28); d = r*math.sqrt(R.random()); s_ = R.uniform(.05, .15); plank(mb, R, (x+math.cos(a)*d, y+math.sin(a)*d, zz+.015), (s_, s_*R.uniform(.3, .6), .014), Matrix.Rotation(R.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(R.gauss(0, .22), 4, 'X'), bev=.003) if R.random() < .5 else _chip(mb, R, x+math.cos(a)*d, y+math.sin(a)*d, zz, s_)
def _chip(mb, R, x, y, z, s_):
    with tint(mb, '#F0BC78'): plank(mb, R, (x, y, z+.014), (s_, s_*.4, .012), Matrix.Rotation(R.uniform(0, 3), 4, 'Z'), bev=.003)
def mound(mb, R, x, y, rx, ry, h, col='#E0A25C'):
    """Mucchio basso di segatura o terra, dai bordi sfrangiati."""
    n, m, sd = L3(30, 16, 9), L3(7, 4, 2), R.uniform(0, 90); f = lambda u, v: (lambda a, k: Vector((x+math.cos(a)*rx*v*k, y+math.sin(a)*ry*v*k, h*(math.cos(math.pi*min(1, v))*.5+.5)*(1+.35*n3((math.cos(a)*v*3, math.sin(a)*v*3, sd), 1.6))-.03*v**6)))(2*math.pi*u, 1+.22*n3((math.cos(2*math.pi*u)*2, math.sin(2*math.pi*u)*2, sd), 1.5)); f0 = None
    with tint(mb, col): sheet(mb, f, n, m, PLASTER, lambda u, v: 1.05-.35*v**3, lambda u, v: (.2+.3*tri_wave(u*2), .2+.4*v), flip=True)
def rope_coil(mb, R, x, y, z, r=.26, k=4): 
    m = L3(18, 10, 6); cord(mb, [Vector((x+math.cos(a)*(r+.015*math.sin(a*3)), y+math.sin(a)*r, z+.03+.045*a/6.28)) for a in (2*math.pi*i/m for i in range(m*(k if not C.lod else 2)+1))], .026)
def sawlogs(mb, R, x, y0, y1, r, z=None): bark_log(mb, R, (x+R.uniform(-.02, .02), y0+R.uniform(-.14, .14), r if z is None else z), (x, y1+R.uniform(-.14, .14), r if z is None else z), r, r*R.uniform(.88, .98), col=R.choice((BARK, '#96543A', '#B0684A')), seg=L3(5, 2, 1))
# ---- tettoia e dispensa: ogni pezzo ha il suo sorteggio (_ts_S), cosi' i tre modelli mostrano le stesse cose nello stesso posto
_TS_RED, _TS_DARK, _TS_WALL, _TS_STEEL = '#9C5432', '#7C442A', ('#A05230', '#8A4226', '#B0603A', '#94492C'), '#9A8FAE'
def _ts_S(*k): return random.Random("ts %r" % (k,))
def _ts_beam(mb, key, p0, p1, w, h=None, col=_TS_RED, ends=(1, 1), bow=.016, arch=0., ch=.20):
    """Trave squadrata con l'ascia: sezione w x h a spigoli smussati, appena storta. arch = freccia verso l'alto (architravi curvi)."""
    S = _ts_S(key, 'trave'); p0, p1 = Vector(p0), Vector(p1); h = h or w; ax = p1-p0; L = ax.length; ax.normalize(); up = Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((0, 1, 0)); sx = ax.cross(up).normalized(); sy = sx.cross(ax)
    c = ch*min(w, h); a, b = w/2, h/2; sec = [(a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c), (-a+c, -b), (a-c, -b)] if C.lod < 2 else [(a, -b), (a, b), (-a, b), (-a, -b)]
    n = len(sec); m = max(L3(2, 1, 1), round(L/L3(.42, 1.9, 9)), L3(6, 4, 3) if arch else 1); r = S.choice(W_PAINT); u0, sd, e = S.uniform(0, 1.5), S.uniform(0, 90), S.uniform(.88, 1.04); ph = S.uniform(0, 6.28); k0 = S.uniform(.92, 1.0); C_ = [0.]
    for i in range(n): q, o = sec[i], sec[(i+1) % n]; C_.append(C_[-1]+math.dist(q, o))
    P_ = []
    for j in range(m+1):
        t = j/m; g = lerp(1., k0, t)*(1+(.05*n3((t*L*1.7, 0, sd), 1.) if C.lod < 2 else 0)); o = p0+ax*(L*t)+(sx*math.cos(ph)+sy*math.sin(ph))*bow*L*.5*math.sin(math.pi*t)+sy*arch*4*t*(1-t)
        P_.append([o+sx*(x*g+(S.uniform(-.006, .006) if C.lod == 0 else 0))+sy*(y*g+(S.uniform(-.006, .006) if C.lod == 0 else 0)) for x, y in sec])
    vs, us, cs = [], [], []; F = []
    for i in range(n):
        s_ = 1.16 if n == 8 and i % 2 else (.90, .98, .90, .82)[(i//2) if n == 8 else i]               # spigoli consumati piu' chiari, sotto piu' scuro
        for j in range(m+1):
            for k in (0, 1): vs.append(P_[j][(i+k) % n]); us.append(uv(r, tri_wave(u0+L*j/m/2.2), .05+.90*tri_wave(C_[i+k]/.42))); cs.append(e*s_*(1+.10*n3((j/m*L*1.3, i, sd), 1.)))
        b_ = i*(m+1)*2; F += [(b_+2*j, b_+2*j+1, b_+2*j+3, b_+2*j+2)[::-1] for j in range(m)]
    with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)
    o = getattr(mb, 't', None); mb.t = hx('#D89A68')
    for q, on in ((P_[0][::-1], ends[0]), (P_[-1], ends[1])):
        if on: mb.add(q[::-1] if False else q, [tuple(range(n))[::-1]], [uv(ENDS[0], .5+.45*math.cos(6.283*(i+.5)/n), .5+.45*math.sin(6.283*(i+.5)/n)) for i in range(n)], [.9]*n, smooth=False)
    mb.t = o
def _ts_wall(mb, key, x0, x1, y, zb, zt, col=_TS_WALL, w=.25, gaps=()):
    """Parete di assi verticali, le stesse in tutti i livelli: davanti smussate, dietro piane, spezzate dove cade un vano (xa, xb, za, zb)."""
    n = max(2, round((x1-x0)/w)); S = _ts_S(key, 'assi'); zt = zt if callable(zt) else (lambda x, q=zt: q); E_ = [x0]+[lerp(x0, x1, (i+S.uniform(-.16, .16))/n) for i in range(1, n)]+[x1]; o = getattr(mb, 't', None)
    for i in range(n):
        a, b = E_[i], E_[i+1]; r = S.choice(W_PAINT); mb.t = hx(S.choice(col)); e = S.uniform(.84, 1.08); u0, w0 = S.uniform(0, 1), S.uniform(0, .4); dy = S.uniform(0, .016); cut = sorted({a, b, *[q for g in gaps for q in g[:2] if a < q < b]})
        for xa, xb in zip(cut, cut[1:]):
            if xb-xa < .02: continue
            xm = (xa+xb)/2; Z = [zb]+[q for g in sorted(gaps, key=lambda g: g[2]) if g[0] <= xm <= g[1] for q in g[2:]]+[None]; g_ = .005 if xa == a else 0; h_ = .005 if xb == b else 0
            for c, d in zip(Z[::2], Z[1::2]):
                ta, tb = (zt(xa), zt(xb)) if d is None else (d, d); m = max(1, min(3, round((max(ta, tb)-c)/.8))); B = .012 if C.lod == 0 else 0
                Q = [(xa+g_, y+.02), (xa+g_, y-.026-dy+B), (xa+g_+B, y-.026-dy), (xb-h_-B, y-.026-dy), (xb-h_, y-.026-dy+B), (xb-h_, y+.02)] if C.lod == 0 else [(xa+g_, y-.026-dy), (xb-h_, y-.026-dy)]; D = (.4, .62, 1, 1, .62, .4) if C.lod == 0 else (.97, .97); k = len(Q)
                f_ = lambda x, j: lerp(c, lerp(ta, tb, (x-xa)/(xb-xa)), j/m); vs = [(x, y_, f_(x, j)) for j in range(m+1) for x, y_ in Q]
                mb.add(vs, [(j*k+i_, j*k+i_+1, (j+1)*k+i_+1, (j+1)*k+i_) for j in range(m) for i_ in range(k-1)], [uv(r, tri_wave(u0+v[2]/2.2), w0+.5*(v[0]-a)/(b-a)) for v in vs], [e*q for _ in range(m+1) for q in D], smooth=False)
                T_ = [(xb-h_, y+.026, f_(xb, 0)), (xa+g_, y+.026, f_(xa, 0)), (xa+g_, y+.026, f_(xa, m)), (xb-h_, y+.026, f_(xb, m))]; mb.add(T_, [(0, 1, 2, 3)], [uv(r, tri_wave(u0+v[2]/2.2), w0+.5*(v[0]-a)/(b-a)) for v in T_], [e*.95]*4, smooth=False)
    mb.t = o
def _ts_board(mb, key, c, size, rot=None, long=0, col='#B87246', bev=.010):
    with tint(mb, col): plank(mb, _ts_S(key, 'asse'), c, size, rot, long, bev)
def _ts_win(mb, key, w, h, frame='#8A4A2E', cross=2, back=False):
    """Finestra di carta oliata accesa: telaio grosso, un montante e cross traversi in tutti i livelli. Centrata in x = 0, davanzale a z = 0."""
    with tint(mb, '#F0A848'): mb.add([(-w/2, -.02, 0), (0, -.02, 0), (w/2, -.02, 0), (w/2, -.02, h), (0, -.02, h), (-w/2, -.02, h)], [(0, 1, 4, 5), (1, 2, 3, 4)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.4, .3), (.3, .5), (.6, .5), (.2, .5))], [.70, .95, .75, .85, 1., .8], smooth=False)
    for sg in (-1, 1): _ts_board(mb, (key, 'm', sg), (sg*w/2, -.06, h/2), (.10, .13, h+.08), None, 2, frame)
    _ts_board(mb, (key, 't'), (0, -.06, h), (w+.18, .14, .11), None, 0, frame); _ts_board(mb, (key, 'd'), (0, -.09, -.03), (w+.26, .20, .09), None, 0, frame)
    for a, b, c, d in [(-.022, .022, 0, h)]+[(-w/2, w/2, h*(i+1)/(cross+1)-.02, h*(i+1)/(cross+1)+.02) for i in range(cross)]:
        with tint(mb, frame): quad(mb, [(a, -.05, c), (b, -.05, c), (b, -.05, d), (a, -.05, d)], W_PAINT[0], .8, [(0, .2), (.4, .2), (.4, .5), (0, .5)])
def _ts_saw(mb, key, L=1.2, h=.16):
    """Lama da taglio appesa per il manico: z = 0 e' il chiodo, pende verso il basso; denti verso +X, dorso scuro, due impugnature."""
    S = _ts_S(key, 'lama'); k = 14; b0, b1 = h*S.uniform(.42, .60), h*S.uniform(.34, .48); wv = S.uniform(-.02, .02); z0, z1 = -.13, -.13-L; o = getattr(mb, 't', None); f = lambda t: (lerp(b0, b1, t)+.028*math.sin(math.pi*t))
    if C.lod < 2:
        T_ = []
        for i in range(k): t = i/k; T_ += [(f(t), t), (f(t)+.024, t+.55/k)]
        T_.append((f(1), 1))
    else: T_ = [(f(t)+.010, t) for t in (0, .5, 1)]
    T_ = [(x, lerp(z0, z1, t), t) for x, t in T_]; m = len(T_); pt = lambda sg: [(x, sg*.008, z) for x, z, t in T_]+[(-f(t)+wv*math.sin(3*t), sg*.008, z) for x, z, t in T_]
    F = [(i, i+1, m+i+1, m+i) for i in range(m-1)]; us = [uv(PLASTER, .45+.004*math.sin(i), .5+.004*math.cos(i)) for i in range(2*m)]; cs = [1.6 if i % 2 else 1.25 for i in range(m)]+[(.86, .74, .68)]*m; mb.t = hx(_TS_STEEL)
    mb.add(pt(-1), [g[::-1] for g in F], us, cs, smooth=False); mb.add(pt(1), F, us, cs, smooth=False); mb.t = o
    for z, a, b in ((z0+.03, h*.38, .05), (z1-.02, h*.31, .038)):                                 # impugnature di legno
        if C.lod < 2: _ts_board(mb, (key, z), (0, 0, z), (a*2, .05, b*2), None, 0, '#8E5230', .012); continue
        with tint(mb, '#8E5230'): [quad(mb, [(-a*q, -.025*q, z-b), (a*q, -.025*q, z-b), (a*q, -.025*q, z+b), (-a*q, -.025*q, z+b)], W_PAINT[1], .9) for q in (1,)]
    if C.lod < 2: cord(mb, [Vector((-.02, 0, z0+.05)), Vector((0, .01, .03)), Vector((.02, 0, z0+.05))], .010)
def _ts_axe(mb, key, L=.6, hung=True):
    """Ascia: manico curvo lungo Z e testa di ferro col taglio chiaro verso +X. z = 0 e' la testa, il manico scende."""
    S = _ts_S(key, 'ascia'); o = getattr(mb, 't', None); mb.t = hx('#8C8288'); P_ = [(-.05, .035), (.035, .035), (.12, .085), (.12, -.085), (.035, -.035), (-.05, -.035)]; T_ = (.022, .02, .004, .004, .02, .022); n = 6
    vs = [(x, -t, z) for (x, z), t in zip(P_, T_)]+[(x, t, z) for (x, z), t in zip(P_, T_)]; F = [(0, 1, 4, 5), (1, 2, 3, 4)]; F = [g[::-1] for g in F]+[tuple(q+6 for q in g) for g in F]+([(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)] if C.lod == 0 else [])
    mb.add(vs, F, [uv(PLASTER, .46+.01*(i % 4), .5) for i in range(12)], [1.5 if i % 6 in (2, 3) else .8 for i in range(12)], smooth=False); mb.t = o
    Q = [Vector((0, 0, .06)), Vector((.004, 0, -L*.35)), Vector((-.03, 0, -L*.75)), Vector((-.005, 0, -L))]; Q = (Q, [Q[0], Q[2], Q[3]], [Q[0], Q[3]])[C.lod]
    for i, (a, b) in enumerate(zip(Q, Q[1:])): _ts_beam(mb, (key, i), a, b, .034, .034, '#C08650', (i == 0, i == len(Q)-2), 0.)
def _ts_herb(mb, key, x, y, z, L=.50, col='#6F8A44'):
    """Mazzo d'erbe appeso: un cuore fitto che c'e' sempre e le foglie che ne escono, piu' poche e piu' larghe da lontano."""
    S = _ts_S(key, 'erba'); k = S.uniform(.88, 1.15); L *= S.uniform(.85, 1.1); w = L3(.62, .72, .92)
    with tint(mb, col): lathe(mb, [(.0, -L*.92, w), (.062*k, -L*.74, w), (.095*k, -L*.46, w*1.05), (.058*k, -L*.16, w*.9), (.018, -.02, w*.7)], S_PAINT[3], (x, y, z), n=L3(8, 7, 4), wob=.25, seed=S.uniform(0, 50))
    with tint(mb, '#C89A60'): lathe(mb, [(.030, -.075, .8), (.032, -.03, 1.), (.012, .06, .8)], PLASTER, (x, y, z), n=L3(6, 4, 3))
    for i in range(L3(60, 14, 0)):
        t = (i+.5)/L3(60, 14, 1); rr = k*(.02+.095*math.sin(min(1, t*1.2+.08)*math.pi*.72)); a = 2.4*i+S.uniform(-.3, .3); p = Vector((x+rr*math.cos(a), y+rr*math.sin(a), z-.06-L*.80*t)); l = S.uniform(.09, .15); q = S.uniform(.034, .05)*L3(1, 1.7, 2); d = Vector((math.cos(a)*.42, math.sin(a)*.42, -1)).normalized(); s_ = Vector((-math.sin(a), math.cos(a), 0)); r = BLADES[(0, 2, 2, 1)[i % 4]]; e = .56+.26*((i*7) % 5)/4
        mb.add([p, p+d*l*.5+s_*q/2, p+d*l, p+d*l*.5-s_*q/2], [(0, 1, 2, 3)], [uv(r, .5, .05), uv(r, 1, .4), uv(r, .5, .95), uv(r, 0, .4)], [.45*e, .82*e, e, .82*e], mat=1)
def _ts_jar(mb, x, y, z, r, h, col):
    with tint(mb, col): lathe(mb, [(r*.72, 0, .7), (r, h*.40, 1.), (r*.80, h*.80, .95), (r*.90, h*.95, 1.1), (r*.55, h, .5)], PLASTER, (x, y, z), n=L3(10, 5, 4))
def _ts_stump(mb, key, x, y, r, h):
    """Ceppo da spacco: corteccia a solchi da vicino, lo stesso tronco liscio da lontano, testa chiara."""
    if C.lod == 0: bark_log(mb, _ts_S(key, 'ceppo'), (x, y, -.15), (x, y, h), r, r*.9, seg=2); return
    n = L3(0, 12, 8)
    with tint(mb, BARK): lathe(mb, [(r, -.05, .62), (r*.93, h*.5, .80), (r*.90, h, .85)], CLEAN, (x, y, 0), n=n, rep=2)
    P_ = [(x+math.cos(6.283*i/n)*r*.9, y+math.sin(6.283*i/n)*r*.9, h) for i in range(n)]; mb.add(P_, [tuple(range(n))], [uv(ENDS[0], .5+.45*math.cos(6.283*i/n), .5+.45*math.sin(6.283*i/n)) for i in range(n)], [(.95, .90, .84)]*n, smooth=False)
def _ts_coil(mb, key, x, y, z, r=.22, rx=0, rz=0, k=3):
    """Matassa di corda: anelli accostati coi trefoli a bande; da lontano un solo anello schiacciato della stessa misura."""
    S = _ts_S(key, 'corda'); n, m = L3(20, 10, 7), L3(5, 3, 3); K = k if C.lod == 0 else 1
    with put(mb, x, y, z, rz, rx), tint(mb, '#D09A74'):
        for q in range(K):
            r_ = r*(S.uniform(.90, 1.06) if K > 1 else 1.); t_ = .024 if K > 1 else .036; h = .022+q*.040 if K > 1 else k*.022; vs, cs = [], []
            for i in range(n):
                a = 2*math.pi*i/n; g = r_*(1+.05*math.sin(2*a+q))
                for j in range(m): b = 2*math.pi*j/m+.5; R_ = g+math.cos(b)*t_; vs.append((R_*math.cos(a), R_*math.sin(a), h+math.sin(b)*t_*(1 if K > 1 else k*.62))); cs.append((.60 if (i+j) % 2 else 1.05) if C.lod == 0 else .85)
            mb.add(vs, [(i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n) for j in range(m)], [uv(PLASTER, .5, .5)]*len(vs), cs)
def _ts_billets(mb, key, x0, x1, z0, H, L, r=.088, low=0., lati=1):
    """Legna spaccata accatastata a file piene tra x0 e x1: fronte in y = 0, lunghezza L verso +Y. lati = 2 se anche il fianco verso x1 si vede da lontano; low = quota sotto cui la catasta e' coperta davanti: restano solo i ciocchi del fianco."""
    S = _ts_S(key, 'legna'); q = 0; z = z0+r; o = getattr(mb, 't', None); rows = []
    while z < z0+H: rows.append(z); z += r*1.66
    for q, z in enumerate(rows):
        n = max(1, int((x1-x0)/(2*r*1.02))); top = q >= len(rows)-2
        for i in range(n):
            x = x0+r+(i+.5*(q % 2))*(x1-x0-2*r)/max(1, n-.5); kind, a0, k, dy, e, br, dz, rr, gone = S.randrange(4), S.uniform(0, 6.28), S.uniform(.90, 1.12), S.uniform(-.07, .05), S.uniform(.85, 1.08), S.choice(('#8E5238', '#A0603F', '#7E4630')), S.uniform(-.01, .01), S.uniform(-.04, .04), S.random()
            sotto = z < low
            if (sotto and i) or (q == len(rows)-1 and gone < .4): continue
            sec = [(math.cos(a0+6.283*j/6), math.sin(a0+6.283*j/6)) for j in range(6)] if kind < 2 else [(math.cos(a0+math.pi*j/3), math.sin(a0+math.pi*j/3)) for j in range(4)] if kind == 2 else [(math.cos(a0+j*2.09)*1.08, math.sin(a0+j*2.09)*1.08) for j in range(3)]; n_ = len(sec)
            A, B = [(x+c*r*k, dy, z+dz+s_*r*k) for c, s_ in sec], [(x+rr+c*r*k, L+dy, z+dz+s_*r*k) for c, s_ in sec]; mb.t = hx('#E0A066'); None if sotto else mb.add(A, [tuple(range(n_))], [uv(ENDS[0], .5+.45*c, .5+.45*s_) for c, s_ in sec], [e*(1. if C.lod else .92)]*n_, smooth=False)
            orlo = i == 0 or (i == n-1 and (C.lod < 2 or lati > 1))                                              # i ciocchi di testa fila si vedono anche di fianco
            if C.lod == 2 and not top and not orlo: continue
            for j in range(n_):
                p, g = A[j], A[(j+1) % n_]; cut = kind > 1 and (j == n_-1 or (kind == 3 and j))         # le facce spaccate sono di legno vivo, le altre di corteccia
                if C.lod and (p[0]-g[0]) < .02 and not (orlo and ((g[2]-p[2]) if i else (p[2]-g[2])) > .03): continue                                               # da lontano solo le facce verso l'alto
                mb.t = hx('#D09058' if cut else br); mb.add([p, B[j], B[(j+1) % n_], g], [(0, 1, 2, 3)], [uv(W_PAINT[(i+q) % len(W_PAINT)], *u_) for u_ in ((0, .2), (.45, .2), (.45, .5), (0, .5))], [e*.9, e*.8, e*.8, e*.9], smooth=False)
    mb.t = hx('#4A2A1C'); quad(mb, [(x0+.02, .07, z0), (x1-.02, .07, z0), (x1-.02, .07, rows[-1]-r*.6), (x0+.02, .07, rows[-1]-r*.6)], PLASTER, .6)   # buio tra un ciocco e l'altro
    for x, s_ in ((x0+r*2.1, -1), (x1-r*2.1, 1)): p = [(x, .05, z0), (x, L, z0), (x, L, rows[-1]-r*.5), (x, .05, rows[-1]-r*.5)]; mb.t = hx('#4A2A1C'); quad(mb, p if s_ > 0 else p[::-1], W_PAINT[1], .75, [(0, 0), (.3, 0), (.3, 1), (0, 1)] if s_ > 0 else [(0, 1), (.3, 1), (.3, 0), (0, 0)])
    mb.t = o
def _ts_moss(mb, key, f, L):
    """Cuscini di muschio messi a mano sulla falda f: L = (u, metri dalla gronda, mezza larghezza, mezza lunghezza, spessore)."""
    W, L_ = (f(1, 0)-f(0, 0)).length, (f(.5, 1)-f(.5, 0)).length
    def at(x, y): u, v = min(1, max(0, x/W)), min(1, max(0, y/L_)); N = swoop_n(f, u, v); return f(u, v)+N*.10, N
    for i, (u, y, a, b, h) in enumerate(L): roof_moss(mb, _ts_S(key, i), at, u*W, y, a, b, h)
def forest_tool_shed(R):
    """Tettoia degli attrezzi: pali rossi squadrati con le saette, lame in fila contro la finestra accesa, erbe e barattoli sul banco, pavimento d'assi."""
    mb = MB(); X, Y0, Y1 = 2.6, -1.6, 1.5; zF, zR, zB = 2.35, 4.12, 2.35; yr = .0; y = Y1+.045
    f = swoop(X+.70, Y0-.85, 2.36, yr, zR, 1.6, .12, .34, .08); g = swoop(X+.70, Y1+.65, 2.44, yr, zR, 1.6, .12, .34, .08); roof = lambda q, u=.10: (f(u, 1-q/(Y0-.85)) if q < 0 else g(u, 1-q/(Y1+.65))).z
    for i, x in enumerate((-X, 0, X)):                                                            # telaio: pali, saette, architravi, travi di fianco
        _ts_beam(mb, ('palo', i), (x, Y0, -.4), (x, Y0, zF-.12), .27, .27, ends=(0, 0))
        if x: _ts_beam(mb, ('fondo', i), (x, Y1, -.4), (x, Y1, zB-.12), .24, ends=(0, 0)); _ts_beam(mb, ('ometto', i), (x, yr, zF-.10), (x, yr, zR+.02), .17, ends=(0, 0))
        if x: _ts_beam(mb, ('fianco', i), (x, Y0+.10, zF-.15), (x, Y1-.10, zF-.15), .20, .24, _TS_DARK, (0, 0)); _ts_beam(mb, ('saetta', i), (x, Y0+.09, 1.50), (x, Y0+.80, zF-.20), .12, .15, ends=(0, 0), arch=-.03)
        for sg in (-1, 1):
            if abs(x+sg*.3) < X: _ts_beam(mb, ('saetta', i, sg), (x+sg*.09, Y0, 1.50), (x+sg*.78, Y0, zF-.10), .12, .15, ends=(0, 0), arch=-.03)
    for q, z in ((Y0, zF+.01), (Y1, zB)): _ts_beam(mb, ('archi', q), (-X-.48, q, z), (X+.48, q, z), .25, .27, bow=.004)
    vano = (-2.12, -.42, 1.12, 2.06); wa, wb, z0, z1 = vano; xc, ww = (wa+wb)/2, wb-wa           # finestra bassa e larga di carta oliata: controluce per le lame
    _ts_wall(mb, 'parete', -X, X, Y1+.09, -.02, 2.42, gaps=(vano,))
    with put(mb, xc, Y1+.07, z0): _ts_win(mb, 'dentro', ww, z1-z0)
    with put(mb, xc, Y1+.11, z0, 180): _ts_win(mb, 'fuori', ww, z1-z0)
    for sg in (-1, 1):
        with put(mb, xc+sg*(ww/2+.05), Y1+.18, z0, 180+sg*14): teal_leaf(mb, _ts_S('anta', sg), 0 if sg < 0 else -.42, .42, z1-z0, sg)
    with tint(mb, '#4A2A1E'):                                                                     # fodera a mezzo spessore: dalle fessure non passa il cielo
        for a, b, c, d in ((-X, wa, 0, 2.38), (wb, X, 0, 2.38), (wa, wb, 0, z0), (wa, wb, z1, 2.38)): q = [(a, Y1+.09, c), (b, Y1+.09, c), (b, Y1+.09, d), (a, Y1+.09, d)]; quad(mb, q, PLASTER, .7); quad(mb, q[::-1], PLASTER, .7)
    for sg in (-1, 1):                                                                            # timpani di assi sopra le travi di fianco
        with put(mb, sg*X, 0, 0, 90*sg): _ts_wall(mb, ('timpano', sg), -1.72, 1.62, .0, zF-.10, lambda x, sg=sg: roof(x*sg)-.13, w=.27)
        for k in ((-1, 1) if C.lod < 2 else (sg,)): gable_back(mb, sg*X-k*.004, zF-.10, lambda q: roof(q)-.15, -1.70, 1.60, k)
    for i in range(16):                                                                           # pavimento d'assi a filo di terra
        S = _ts_S('piancito', i); a, b = -X+.15+S.uniform(0, .25), X-.15-S.uniform(0, .25); ya, yb = [lerp(Y0+.05, Y1+.04, k/16) for k in (i, i+1)]; r = S.choice(W_PAINT); u0 = S.uniform(0, .5); e = S.uniform(.78, 1.02)
        with tint(mb, S.choice(('#93502F', '#7E4429', '#A05C38'))): quad(mb, [(a, ya+.008, .035), (b, ya+.008, .035), (b, yb-.008, .035), (a, yb-.008, .035)], r, e, [(u0, .1), (u0+.5, .1), (u0+.5, .8), (u0, .8)]); quad(mb, [(a, ya+.008, -.05), (b, ya+.008, -.05), (b, ya+.008, .035), (a, ya+.008, .035)], r, e*.6, [(u0, .8), (u0+.5, .8), (u0+.5, .95), (u0, .95)]) if not i or C.lod == 0 else None
    # parete sinistra: sette lame in fila sulla stanga, davanti alla finestra
    _ts_beam(mb, 'stanga', (-X+.10, Y1-.28, 2.10), (-.16, Y1-.28, 2.10), .075, .085, _TS_DARK); [_ts_beam(mb, ('mensola', x), (x, Y1-.28, 2.10), (x, Y1+.07, 2.10), .06, .08, _TS_DARK, (0, 0)) for x in (-2.30, -.30)]
    for i, (x, L) in enumerate(((-2.20, .98), (-1.90, 1.14), (-1.60, .90), (-1.29, 1.10), (-.99, .96), (-.70, 1.12), (-.42, .86))):
        with put(mb, x, Y1-.345, 2.10, (-7, 5, -3, 8, -5, 3, 6)[i], 0, (2, -1, 1, -2, 2, 0, -2)[i]): _ts_saw(mb, i, L, .15+.035*(i % 2))
    for i, z in enumerate((.42, .10)): _ts_board(mb, ('panca', i), (-1.40, Y1-.12, z), (1.75, .32, .055), None, 0, '#A86238')   # panca bassa con le scorte
    [_ts_beam(mb, ('gamba', x), (x, Y1-.12, 0), (x, Y1-.12, .40), .10, .24, _TS_DARK, (0, 0)) for x in (-2.18, -.62)]
    for i, (x, r, h, c) in enumerate(((-1.95, .10, .22, '#7A5A48'), (-1.05, .085, .17, '#7E7480'), (-.80, .07, .24, '#9A6A44'))): _ts_jar(mb, x, Y1-.13, .447, r, h, c)
    with put(mb, -1.4, Y1-.25, .13): _ts_billets(mb, 'panca', -.70, .62, 0, .24, .24, .065)
    # parete destra: erbe sulla stanga, mensola coi barattoli, asce e lame corte ai chiodi, banco
    _ts_beam(mb, 'erbe', (.34, Y1-.18, 2.14), (X-.08, Y1-.18, 2.14), .065, .075, _TS_DARK); [_ts_beam(mb, ('mensola', x), (x, Y1-.18, 2.14), (x, Y1+.07, 2.14), .06, .08, _TS_DARK, (0, 0)) for x in (.42, 2.40)]
    for i, x in enumerate((.60, .95, 1.30, 1.66, 2.02, 2.32)): _ts_herb(mb, i, x, Y1-.18, 2.07, .46+.05*(i % 2), ('#738F46', '#5F7E44', '#8A8E48')[i % 3])
    _ts_board(mb, 'mensola', (1.36, Y1-.05, 1.40), (1.95, .25, .05), None, 0, '#A86238'); [_ts_beam(mb, ('staffa', x), (x, Y1+.055, 1.16), (x, Y1-.13, 1.38), .05, .07, _TS_DARK, (0, 0), 0.) for x in (.56, 2.16)]
    for i, (x, r, h, c) in enumerate(((.55, .07, .17, '#8E5A40'), (.75, .055, .13, '#7E7480'), (1.18, .075, .15, '#A8764A'), (1.55, .06, .19, '#6E6478'), (2.13, .08, .16, '#7A6048'))): _ts_jar(mb, x, Y1-.06, 1.425, r, h, c)
    for i, (x, L) in enumerate(((.78, .44), (1.08, .50), (1.94, .46))):
        with put(mb, x, Y1+.02, 1.26, (0, 0, 180)[i], 0, (4, -3, 5)[i]): _ts_axe(mb, i, L)
    with put(mb, 1.50, Y1+.02, 1.36, 0, 0, 4): _ts_saw(mb, 'corta', .34, .13)
    with put(mb, .10, Y1+.03, 1.62, 0, 90): _ts_coil(mb, 'chiodo', 0, 0, 0, .19)
    _ts_beam(mb, 'chiodo', (.10, Y1+.08, 1.79), (.10, Y1-.13, 1.81), .035, .035, _TS_DARK, (0, 1), 0.)
    with put(mb, 1.25, Y1-.62, 0):                                                                # banco con morsa, pialla e trucioli
        for i, dy in enumerate((-.25, 0, .25)): _ts_board(mb, ('banco', i), (0, dy, .85), (2.1, .24, .09), None, 0, ('#B06A3C', '#A25E36', '#BA7444')[i], .014)
        for sx in (-1, 1): [_ts_beam(mb, ('zampa', sx, sy), (sx*.88, sy*.25, 0), (sx*.86, sy*.24, .81), .12, .12, _TS_DARK, (0, 0)) for sy in (-1, 1)]; _ts_beam(MB() if C.lod == 2 else mb, ('catena', sx), (sx*.87, -.25, .26), (sx*.87, .25, .26), .07, .09, _TS_DARK, (0, 0), 0.)
        _ts_beam(mb, 'traversa', (-.87, 0, .26), (.87, 0, .26), .08, .10, _TS_DARK, (0, 0), 0.)
        _ts_board(mb, 'pialla', (-.35, -.08, .945), (.36, .09, .10), Matrix.Rotation(.2, 4, 'Z'), 0, '#8A4A2C'); _ts_board(MB() if C.lod == 2 else mb, 'pialla2', (-.42, -.10, 1.02), (.05, .05, .09), Matrix.Rotation(.2, 4, 'Z'), 2, '#6E3C26'); _ts_board(mb, 'pezzo', (.42, .02, .92), (.80, .17, .045), Matrix.Rotation(.12, 4, 'Z'), 0, '#D09A62')
        _ts_board(mb, 'morsa', (-.78, -.41, .78), (.30, .08, .22), None, 0, '#8A4A2C'); _ts_beam(mb, 'vite', (-.78, -.36, .74), (-.78, -.56, .74), .045, .045, '#6E6468', (0, 1), 0.); _ts_jar(mb, .92, .22, .895, .075, .18, '#7E7480')
        for i in range(7): S = _ts_S('riccioli', i); a = S.uniform(0, 6.28); s_ = S.uniform(.05, .09); q = (-.2+S.uniform(-.35, .35), S.uniform(-.28, .1), .901); quad(MB() if C.lod == 2 else mb, [(q[0]+s_*math.cos(a+k), q[1]+s_*.6*math.sin(a+k), q[2]+.012*(k > 3)) for k in (0, 1.2, 3.1, 4.4)], W_PAINT[0], (1.0, .78, .5))
    for i, (x, yb, r, h) in enumerate(((-X+.38, Y1-.62, .27, .72), (-X-.44, -.92, .30, .80))):
        with put(mb, x, yb, 0): barrel(mb, R, r, h)
    _ts_coil(mb, 'terra', -.40, .55, .035, .24)
    with put(mb, X+.94, .6, 0, 90): _ts_billets(mb, 'catasta', -.76, .76, 0, .92, .56, lati=2)            # catasta di fianco, tra due pali e contro il palo di fondo
    for z in (.16, .46, .76): _ts_board(mb, ('sponda', z), (X+.34, .6, z), (.04, 1.56, .27), None, 1, '#9A5A34')   # sponda d'assi dal lato della tettoia
    for yb in (-.21, 1.40): _ts_beam(mb, ('paletto', yb), (X+.60, yb, -.3), (X+.60, yb, 1.10), .09, .09, _TS_DARK, (0, 1))
    for i, (x, h) in enumerate(((-.16, 1.75), (.36, 1.15))): S = _ts_S('tavola', i); _ts_board(mb, ('tavola', i), (x, Y1-.17, h/2+.03), (.17, .035, h), Matrix.Rotation(-.36/h*.8, 4, 'X'), 2, '#B87444')
    lamps = ((-1.22, Y0), (1.24, Y0)); [porch_lantern(mb, _ts_S('lume', x), x, yb+.02, zF-.13, .16, 1.10) for x, yb in lamps]
    lamplight(mb, 0, ((-1.22, Y0+.2, 1.85), (1.24, Y0+.2, 1.85), (xc, Y1-.3, 1.6), (1.35, Y1-.45, 1.55)), 1.35, .62)
    curved_roof(mb, R, f, 2, .34, first=.9, moss=.8, rafters=7); curved_roof(mb, R, g, 2, .36, first=.9, moss=.75)
    _ts_moss(mb, 'davanti', f, ((.30, .95, .42, .30, .065), (.42, 1.20, .50, .22, .065), (.55, 1.38, .34, .16, .06), (.86, .75, .30, .34, .06))); _ts_moss(mb, 'dietro', g, ((.25, .7, .45, .28, .065), (.7, 1.0, .5, .22, .065)))
    horn_ridge(mb, _ts_S('colmo'), f, .46, .46, .17, '#A8683F'); ridge_moss(mb, R, f, g, 2*X+1.4, .95)
    for i, (u, sg) in enumerate(((0, -1), (1, 1))): [scroll_beam(mb, _ts_S('cimasa', i, s_), [h(u, v)+Vector((sg*.08, 0, .01)) for v in (.97, .66, .36, .12, 0)], (0, s_, 0), .12, .15, '#A8683F') for h, s_ in ((f, -1), (g, 1))]
    _ts_stump(mb, 'ceppo', -X-.38, -1.62, .27, .56)
    with put(mb, -X-.36, -1.62, .60, 200, 0, 118): _ts_axe(mb, 'ceppo', .72)
    tufts(mb, _ts_S('ciuffi'), [(-3.0, -1.95), (-2.95, .4), (.9, -2.1), (3.0, -1.7), (3.05, .9), (-1.4, 2.0), (1.7, 2.05)])   # fuori dal pavimento, gli stessi nei tre modelli
    return mb, [((x-.14, Y0-.14, 0), (x+.14, Y0+.14, zF)) for x in (-X, 0, X)]+[((-X-.1, Y1-.12, 0), (X+.1, Y1+.12, zF)), ((.2, Y1-1.05, 0), (2.3, Y1-.1, .9)), ((X+.3, -.2, 0), (X+1., 1.4, .95)), ((-X-.75, -1.9, 0), (-X-.1, -.6, .75)), ((-X-.6, Y0-.8, zF-.25), (X+.6, 0, zF), zF-.25, 3.65), ((-X-.6, 0, zF-.25), (X+.6, Y1+.6, zF), 3.65, zF-.25)]
def forest_crane(R):
    """Gru a mano: palo squadrato con braccio e saetta, puleggia, gancio col fascio di tronchi, argano a manovella."""
    mb = MB(); Q = random.Random(2203); H = 4.7; A = 2.5; ar = lambda x: H-.35+(x+.75)*.25/3.25; beam = lambda a, b, w, t, s, c=0, e=1: _lg_beam(mb, Q, a, b, w, t, s, ('#B06A44', '#A05C3C', '#C07A4E')[c], e or C.lod < 2)
    beam((0, 0, -.6), (.03, .02, H+.05), .31, .31, (1, 0, 0), 1); [beam((-.75, sg*.215, ar(-.75)), (A, sg*.125, ar(A)), .24, .12, (0, 0, 1)) for sg in (-1, 1)]                  # braccio doppio: due travi stringono il palo e la puleggia
    beam((.13, 0, H-1.86), (A*.62, 0, ar(A*.62)-.02), .17, .15, (0, 1, 0), 2, 0)
    for a in (45, 135, 225, 315): p = polar(1.06, a); beam(p+Vector((0, 0, .16)), polar(.12, a, 1.32), .17, .15, polar(1, a+90), 2, 0)
    for a in (45, 135): d = polar(1.28, a); z = Vector((0, 0, .10 if a == 45 else .101)); beam(-d+z, d+z, .22, .20, polar(1, a+90))
    _lg_band(mb, .02, 0, H-1.70, .20, .20); _lg_band(mb, 0, 0, 1.24, .235, .235)                     # legature di corda
    m = L3(18, 10, 6); px, pz = A-.22, H-.52                                                      # puleggia fra le due travi, sul suo perno
    for y, q in ((-.05, -1), (.05, 1)):
        o = [Vector((px+math.cos(6.28319*i/m)*.19, y, pz+math.sin(6.28319*i/m)*.19)) for i in range(m)]; i2 = [Vector((px+math.cos(6.28319*i/m)*.15, 0, pz+math.sin(6.28319*i/m)*.15)) for i in range(m)]
        mb.add(o+i2, [tuple(range(m))[::q]]+[((i+1) % m, i, m+i, m+(i+1) % m)[::-q] for i in range(m)], [uv(ENDS[1], .514+.44*math.cos(6.28319*i/m), .467+.44*math.sin(6.28319*i/m)) for i in range(m)]*2, [LG_MID]*m+[.5]*m, smooth=False)
    for sg in (-1, 1): beam((px, sg*.085, pz-.09), (px, sg*.085, ar(px)+.10), .11, .045, (1, 0, 0), 2)
    log_iron(mb, R, (px, -.15, pz), (px, .15, pz)); zb = 1.55; x = A-.04; T_ = [Vector((px+math.cos(a)*.17, 0, pz+math.sin(a)*.17)) for a in (math.radians(z) for z in L3((0, 45, 90, 135, 160), (0, 45, 90, 135, 160), (0, 90, 160)))]; rr = L3(.026, .028, .034)
    cord(mb, [Vector((x, 0, zb+.98))]+T_+[Vector((.445, 0, 1.03))], rr)                           # una sola fune: gancio, gola della puleggia, tamburo
    mb_t = getattr(mb, 't', None); hk = [Vector((x+math.sin(a)*.075, 0, zb+.80-math.cos(a)*.075)) for a in (math.radians(z) for z in L3((200, 170, 130, 90, 50, 10, -40, -80), (180, 90, 30, -40, -80), (180, 80, -10, -80)))]
    lathe(mb, [(.012, .90, .7), (.045, .92, 1.), (.045, .97, 1.), (.02, 1.0, .8)], IRON, (x, 0, zb), n=L3(8, 6, 4)); cord(mb, [Vector((x, 0, zb+.92))]+hk, L3(.020, .022, .026), '#6A625C')
    S = ((-.255, -.165), (0., -.165), (.255, -.165), (-.128, .055), (.128, .055)); r = .127        # fascio: cinque tronchi corti stretti da due cappi che salgono al gancio
    for i, (a, b) in enumerate(S): dy = (-.05, .03, -.02, .04, -.04)[i]; _lg_log(mb, Q, (x+a, -.50+dy, zb+b), (x+a, .50+dy, zb+b), r, r*.97, ('#B4603E', '#A85638', '#BC6A44')[i % 3], 4, (.5, 1, 1), 3, back=-1)
    for y in (-.24, .24):
        lp = [(-.40, -.165), (-.36, -.27), (-.25, -.305), (.25, -.305), (.36, -.27), (.40, -.165), (.25, .11), (.02, .74), (-.02, .74), (-.25, .11), (-.40, -.165)]; lp = lp[::L3(1, 1, 2)] if C.lod < 2 else [lp[i] for i in (0, 2, 3, 5, 7, 0)]
        cord(mb, [Vector((x+a, y*(1 if b < .3 else .06), zb+b)) for a, b in lp], L3(.019, .021, .028))
    for y in (-.36, .36): beam((.32, y, -.2), (.32, y, 1.22), .16, .14, (1, 0, 0), 1)             # argano
    lathe_ = L3(12, 8, 6); D_ = [(math.cos(6.28319*i/lathe_)*L3(.115, .115, .15), math.sin(6.28319*i/lathe_)*L3(.115, .115, .15)) for i in range(lathe_)]; o = getattr(mb, 't', None); mb.t = None
    mb.add([Vector((.32+a, y, .98+b)) for y in (-.29, .29) for a, b in D_], [(i, (i+1) % lathe_, lathe_+(i+1) % lathe_, lathe_+i) for i in range(lathe_)], [uv(CLEAN, .2+.3*y_, .1+.6*tri_wave(2*i/lathe_)) for y_ in (0, 1) for i in range(lathe_)], [hx('#D0A878')]*2*lathe_); mb.t = o
    for j in range(L3(7, 3, 0)): y = -.18+L3(.06, .15, .32)*j; cord(mb, [Vector((.32+a*1.13, y+.05*i/lathe_, .98+b*1.13)) for i, (a, b) in enumerate(D_+D_[:1])], L3(.026, .05, .07))
    beam((.32, -.60, .98), (.32, .46, .98), .07, .07, (1, 0, 0), 2); beam((.32, -.585, 1.0), (.55, -.585, .72), .07, .045, (1, 0, 1), 2); beam((.55, -.56, .74), (.55, -.84, .74), .05, .05, (1, 0, 0), 2)
    _lg_coil(mb, Q, -.1, -1.45, 0, .27)
    for i, (a, z, r) in enumerate(((-1.08, .172, .172), (-1.43, .168, .168), (-1.255, .468, .165))): _lg_log(mb, Q, (a, -.30+.07*i, z), (a+.02, 1.12+.05*i, z), r, r*.96, ('#B4603E', '#BC6A44', '#A85638')[i], 6, (.5, 1.5, 1.5), 3, back=-1)
    _lg_flakes(mb, 21, -1.2, -.7, .7, .4, 8, .16); _lg_flakes(mb, 22, 1.6, .2, .9, .8, 4, .14); _lg_tufts(mb, 9, [polar(1.35, a)[:2] for a in (35, 100, 140, 220, 318)])
    return mb, [((-.22, -.22, 0), (.22, .22, H)), ((-.7, -.7, 0), (.7, .7, 1.1)), ((-1.6, -.3, 0), (-.85, 1.2, .6)), ((x-.38, -.38, zb-.3), (x+.38, .38, zb+.4))]
def forest_saw_trestle(R):
    """Cavalletto con un tronco da segare e il segone a due mani piantato a meta' taglio."""
    mb = MB(); L, r, z = 4.4, .36, 1.12; xs = .35; bark_log(mb, R, (-L/2, 0, z), (xs-.012, 0, z), r, r*.97, caps=(1, 1)); bark_log(mb, R, (xs+.012, 0, z), (L/2, 0, z), r*.97, r*.92, caps=(1, 1))
    with tint(mb, '#B87A4A'):
        for x in (-1.35, 1.35):
            for sg in (-1, 1): log(mb, R, (x+sg*.05, sg*.78, -.12), (x+sg*.05, -sg*.40, z+.42), .095, .08, wob=.15)
            log(mb, R, (x, -.52, .34), (x, .52, .34), .06, wob=.14)
        for y in (-.60, .60): log(mb, R, (-1.55, y, .22), (1.55, y, .22), .065, wob=.13)
    for x in (-1.35, 1.35): wrap(mb, x, 0, .72, .15, 4) if C.lod == 0 else None
    m = L3(14, 8, 5); [cord(mb, [Vector((x+dx, math.cos(a)*(r+.03), z+math.sin(a)*(r+.03))) for a in (2*math.pi*i/m for i in range(m+1))], .028) for x in (1.62,) for dx in L3((-.05, 0, .05), (0,), ())]
    with put(mb, xs, 0, z+.21, 90, 0, 5):
        saw_blade(mb, 2.3, .22, 30)
        for sg in (-1, 1): log(mb, R, (sg*1.16, 0, -.12), (sg*1.16, 0, .30), .028, wob=.12, seg=1)
    mound(mb, R, xs, 0, 1.25, .95, .17); mound(mb, R, xs+.3, -.5, 1.9, 1.5, .035, '#D89A58'); chips(mb, R, xs, -.1, 1.9, 60)
    for x, y, a in ((-2.0, -1.05, .5), (-1.6, -1.25, .2)): 
        with tint(mb, '#E0AE6C'): lay(mb, R, Vector((x, y, .05)), Vector((x+1.3*math.cos(a), y+1.3*math.sin(a)*.4, .06)), .20, .05, Vector((0, 1, 0)))
    sawlogs(mb, R, 2.35, -1.2, -.65, .30); log(mb, R, (1.9, -1.3, .05), (1.9, -1.3, .30), .05, wob=.1, seg=1)
    with put(mb, 1.6, -1.25, .05, 25): steel(mb, [(-.10, 0), (.10, 0), (.10, .10), (-.10, .10)], .09, '#8E969C')
    fern(mb, R, -1.6, .85, 0, .42); fern(mb, R, 1.75, .9, 0, .5)
    return mb, [((-L/2, -r, z-r), (L/2, r, z+r)), ((-1.6, -.65, 0), (1.6, .65, z)), ((2.05, -1.3, 0), (2.65, -.6, .6))]
def forest_log_pile(R):
    """Grande catasta di tronchi trattenuta dai pali, con le teste segate verso il davanti."""
    mb = MB(); rows = 4; L = 4.2; n0 = 6; r = .36; z = r
    for q in range(rows):
        n = n0-q
        for i in range(n): x = (i-(n-1)/2)*2*r*1.01; sawlogs(mb, R, x, -L/2, L/2, r*R.uniform(.92, 1.0), z)
        z += r*1.74
    with tint(mb, '#A87450'):
        for sg in (-1, 1):
            for y in (-1.45, 1.45): x = sg*(n0*r+.16); log(mb, R, (x, y, -.5), (x+sg*.10, y, 1.75), .10, .08, wob=.15)
    moss_run(mb, R, lambda t: Vector(((lambda i: (i-(n0-1)/2)*2*r)(int(t*n0*.999)), lerp(-L/2, L/2, (t*37) % 1), r*2-.02)) if t < .15 else Vector((lerp(-.8, .8, (t*13) % 1), lerp(-1.9, 1.9, (t*29) % 1), z-r*1.74+r-.04)), 16, (.08, .18)); chips(mb, R, 0, -L/2-.5, 1.3, 30)
    for x, y in ((-2.35, -1.9), (2.45, -1.7), (2.4, .6), (-2.4, 1.2)): fern(mb, R, x, y, 0, .5)
    w = n0*r+.05; return mb, [((-w, -L/2, 0), (w, L/2, r*2)), ((-w+r, -L/2, r*2), (w-r, L/2, r*3.75)), ((-w+2*r, -L/2, r*3.75), (w-2*r, L/2, r*5.5)), ((-w+3*r, -L/2, r*5.5), (w-3*r, L/2, r*7.2))]
def forest_log_giant(R):
    """Tronco gigante a terra, raggio 1,25 m: corteccia a solchi grossi, teste dorate con gli anelli e le crepe, monconi di ramo, zeppe e lembi di corteccia."""
    mb = MB(); Q = random.Random(1251); L, r = 9., 1.25; _lg_log(mb, Q, (-L/2, 0, r*.94), (L/2, 0, r*.90), r, r*.93, '#94482E', 20, (.34, 1.5, 3.), 6, (1, 1), 0, .75)
    for t, a in ((.17, 152), (.66, 24)):                                    # monconi tagliati a filo d'accetta, sempre gli stessi
        a = math.radians(a); d = Vector((.25, math.cos(a), math.sin(a))).normalized(); p = Vector((lerp(-L/2, L/2, t), math.cos(a)*r*.86, r*.92+math.sin(a)*r*.86)); _lg_log(mb, Q, p, p+d*.40, .155, .125, '#8E4A32', 4, (.2, .4, .4), 0, (0, 1), 0)
    for x in (-3.1, 2.9):                                                                         # zeppe a filo della curva
        for sg in (-1, 1): _cw_wedge(mb, Q, (x, sg*.62, 0), (0, sg, 0), .66, .36, .34, '#9C5E3A')
    _lg_flakes(mb, 31, L/2+.7, 0, .75, 1.1, 8, .26); _lg_flakes(mb, 32, -L/2-.6, 0, .6, 1.1, 6, .26); [_lg_flakes(mb, 33+i, x, y, .9, .22, 2, .55, ('#8E4A32', '#A8563A', '#7A4030'), .02) for i, (x, y) in enumerate(((-2.2, -1.45), (1.2, -1.5), (.4, 1.5), (3.6, 1.45)))]
    _lg_tufts(mb, 3, [(-3.8, -.95), (-1.2, -1.05), (2.1, -1.05), (4.75, .6), (-4.75, .55), (-1.2, 1.0), (1.9, .95), (4.72, -.55)], (.18, .42))
    q = 7
    return mb, [((-L/2, -r*math.sqrt(max(.05, 1-((i+.5)/q*2-1)**2)), 2*r*.94*i/q), (L/2, r*math.sqrt(max(.05, 1-((i+.5)/q*2-1)**2)), 2*r*.94*(i+1)/q)) for i in range(q)]
def forest_stump_axe(R):
    """Ceppo con l'accetta piantata, radici, schegge e legna spaccata."""
    mb = MB(); bark_log(mb, R, (0, 0, -.2), (.02, 0, .58), .50, .43, seg=3)
    for i in range(6): a = 60*i+R.uniform(-14, 14); root(mb, R, [polar(.40, a, .26), polar(.60, a+4, .10), polar(.85, a+R.uniform(-12, 12), .0), polar(1.10, a+R.uniform(-16, 16), -.10)], .13, .03, BARK)
    axe(mb, R, (-.05, -.03, .60), 25, -12, .9); chips(mb, R, 0, 0, 1.25, 46)
    for x, y, a in ((.95, -.55, .4), (1.15, -.35, .9), (.80, -.85, .1), (1.02, -.52, .6)):
        z = .09 if (x, y) != (1.02, -.52) else .24; log(mb, R, (x, y, z), (x+.42*math.cos(a), y+.42*math.sin(a), z), .095, wob=.28, seg=1)
    moss_run(mb, R, lambda t: polar(.52, 360*t, .06+.12*((t*7) % 1)), 9, (.07, .15)); fern(mb, R, -.62, .35, 0, .42); fern(mb, R, .1, .68, 0, .45)
    return mb, [((-.45, -.45, 0), (.45, .45, .58))]
def forest_fire_ring(R):
    """Falo' del cortile: anello di pietre, legna accesa, treppiede col paiolo e tre panche ricavate da mezzi tronchi."""
    mb = MB(); n = 13
    for i in range(n):
        a = 360*i/n; p = polar(.78, a, .10)
        with tint(mb, R.choice(('#7E8494', '#8C90A0', '#6E7486', '#9A9AA4'))), put(mb, p.x, p.y, 0, a+90): boulder(mb, R, (0, 0, .11), (R.uniform(.34, .42), .27, R.uniform(.24, .32)), rough=.10)
    mound(mb, R, 0, 0, .66, .66, .07, '#4A403C'); embers(mb, R, 0, 0, .06, .8, .8, 46, .62)
    for i in range(6): a = 60*i+10; log(mb, R, polar(.52, a, .08), polar(.06, a+20, .36), .062, .05, wob=.22, seg=2)
    with tint(mb, CEDAR): [log(mb, R, polar(.98, a, -.05), Vector((0, 0, 1.78))+polar(.08, a+180), .042, .034, wob=.14) for a in (30, 150, 270)]
    wrap(mb, 0, 0, 1.60, .085, 3); cord(mb, [Vector((0, 0, 1.66)), Vector((0, 0, 1.25)), Vector((0, 0, 1.0))], .012)
    with put(mb, 0, 0, .66): lathe(mb, [(0, 0, .6), (.13, .01, .7), (.20, .08, .9), (.21, .18, 1.), (.17, .27, .8), (.19, .30, 1.1), (.16, .30, .5), (.15, .22, .2), (0, .20, .3)], IRON, n=L3(16, 9, 6))
    for a, L in ((200, 1.9), (320, 1.7), (80, 1.8)):                                              # panche: mezzo tronco con la seduta spianata
        p = polar(2.05, a)
        with put(mb, p.x, p.y, 0, a+90):
            bark_log(mb, R, (-L/2, 0, .36), (L/2, 0, .36), .23, .22, top=.25)
            for sg in (-1, 1): sawlogs(mb, R, sg*L*.30, -.20, .20, .10, .09)
    p = polar(1.85, 262); bark_log(mb, R, (p.x, p.y, -.1), (p.x, p.y, .42), .22, .20, seg=2)
    with put(mb, p.x, p.y, .42):
        for dx, dy in ((-.07, .03), (.08, -.04)):
            with put(mb, dx, dy, 0): lathe(mb, [(0, 0, .6), (.05, 0, .7), (.055, .12, 1), (.045, .12, .4), (0, .10, .3)], W_NAT[0], n=8)
    chips(mb, R, 0, 0, 1.6, 20); moss_run(mb, R, lambda t: polar(1.0, 360*t, .02), 9, (.05, .10))
    for a in (150, 20, 265): p = polar(2.6, a); fern(mb, R, p.x, p.y, 0, .4)
    bx = [((-.9, -.9, 0), (.9, .9, .3))]
    for a, L in ((200, 1.9), (320, 1.7), (80, 1.8)): bx.append(((-L/2, -2.29, 0), (L/2, -1.81, .42), 'rot', a+90))
    return mb, bx
# ---- tetti curvi e facciate calde delle quattro case (tavola 02-cedar-boscaioli)
TEAL_CD = '#62AEAC'; RED_CD = '#C2734E'; BEAM_CD = '#B87A50'
ROOF_CD = ('#75603F', '#5E5736', '#826242', '#565432', '#8C6C47', '#67623A', '#79593C', '#5C5A34')
@contextmanager
def red_wood(col=RED_CD):
    """Dentro il blocco le pareti di tronchi (log_wall, log_box) prendono il rosso caldo della tavola."""
    global RED
    old, RED = RED, col
    try: yield
    finally: RED = old
def swoop(X, y0, z0, y1, z1, p=1.6, sag=.10, ends=.34, tip=.10, lift=.07):
    """Falda f(u, v) dalla gronda (v = 0) al colmo (v = 1): ripida in alto e dolce in basso, colmo insellato che risale alle due estremita', gronda girata all'insu'."""
    def f(u, v):
        k = abs(2*u-1); e = max(0, 1-v/.22); return Vector((lerp(-X, X, u), lerp(y0, y1, v), lerp(z0, z1, v**p)+(ends*k**3.2-sag*(1-k*k))*v**1.5+tip*k**5*(1-v)**2+lift*e*e))
    return f
def swoop_n(f, u, v):
    u, v, e = min(.99, max(.01, u)), min(.99, max(.01, v)), .01; n = (f(u+e, v)-f(u-e, v)).cross(f(u, v+e)-f(u, v-e)).normalized(); return n if n.z > 0 else -n
def curved_roof(mb, R, f, rows=4, wide=.27, t=.075, first=.62, moss=1., rafters=0):
    """Falda curva di assi lunghe, una per una: ogni fila sormonta quella sotto con testa spessa e in ombra dietro, gronda sfrangiata, muschio a cuscini in gronda.
    first = lunghezza della fila di gronda rispetto alle altre; rafters = puntoni che sporgono sotto la gronda.
    Assi, tinte e cuscini hanno un sorteggio loro, preso dalla forma della falda: i modelli lontani mostrano gli stessi pezzi nello stesso posto, solo piu' semplici."""
    R0, R = R, random.Random("%.2f %.2f %.2f %d" % (*(f(0, 0)+f(1, 1)*3), rows)); R0.random()
    W = (f(1, 0)-f(0, 0)).length; Lf = (f(.5, 1)-f(.5, 0)).length; n = max(4, round(W/(wide*1.22))); K = rows; q = [first]+[1.]*(K-1); V = [sum(q[:k])/sum(q) for k in range(K+1)]
    for fl, o_, sh in ((0, -.035, .30), (1, -.105, 1.)):                                             # tavolato: sopra chiude le fessure, sotto si vede dal portico
        g = lambda u, v, o_=o_: f(u, v)+swoop_n(f, u, v)*o_; b = (g(.6, .5)-g(.4, .5)).cross(g(.5, .6)-g(.5, .4)).z < 0; sheet(mb, g, L3(14, 9, 6), L3(8, 5, 4), W_NAT[1], sh*.78, lambda u, v: (tri_wave(v*Lf/2.2), .06+.88*tri_wave(u*L3(14, 9, 6))), flip=b != bool(fl))
    ou = lambda u: (f(u, 0)-f(u, .05)).normalized(); fa = lambda u, v: f(u, 0)+ou(u)*.012+swoop_n(f, u, 0)*lerp(-.15, .075, v); b = (fa(.6, .5)-fa(.4, .5)).cross(fa(.5, 1)-fa(.5, 0)).dot(ou(.5)) < 0
    with tint(mb, '#8A5A3C'): sheet(mb, fa, L3(14, 9, 6), 1, W_PAINT[0], .85, lambda u, v: (tri_wave(u*W/2.2), .1+.3*v), flip=b)   # asse di gronda che chiude il tavolato
    o = getattr(mb, 't', None)
    for k in range(K):
        S_ = L3((0, .45, .86, 1.), (0, .86, 1.), (0, 1.)); top = k == K-1
        for i in range(n):
            r = R.choice(W_PAINT); mb.t = hx(R.choice(ROOF_CD)); du = .5/n*R.uniform(.90, .985); uc = (i+.5)/n+R.uniform(-.04, .04)/n; sl = (R.uniform(.03, .20) if R.random() < .8 else R.uniform(.18, .27)) if k == 0 else R.uniform(-.03, .11); L_ = (f(uc, V[k+1])-f(uc, V[k])).length
            v0, v1 = V[k], min(1., V[k+1]+.035); h0 = (.115 if k else .075)+R.uniform(0, .040); e = R.uniform(.80, 1.10); u0, w0 = R.uniform(0, .4), R.uniform(0, .45); sk = [R.uniform(-.018, .018) for _ in range(2)]; green = R.uniform(0, 1) < .3; vs, us, cs = [], [], []; J = len(S_)
            if k: v0 -= sl/L_*(V[k+1]-V[k])
            for j, s_ in enumerate(S_):
                v = lerp(v0, v1, s_); vv = max(0, v); a, b = f(max(0, uc-du), vv), f(min(1, uc+du), vv); N = swoop_n(f, uc, vv); d = (f(uc, 0)-f(uc, .05)).normalized()*(sl if k == 0 and j == 0 else 0); h = lerp(h0, .022, s_); a, b = a+d+N*(h+sk[0]*(1-s_)), b+d+N*(h+sk[1]*(1-s_)); ed = (b-a)*.10; c = (1.10, 1., .90, .34)[j] if J == 4 else (1.10, .90, .34)[j] if J == 3 else (1.08, .74)[j]
                if top and j == J-1: c = .75
                gr = (1, 1, 1) if not green else (lerp(1, .86, s_), 1.04, lerp(1, .74, s_))        # qualche asse e' velata di verde verso l'alto, dove l'acqua ristagna
                P_ = [a-N*t, a-N*.012, a+ed, b-ed, b-N*.012, b-N*t] if C.lod == 0 else [a-N*t, a, b, b-N*t] if C.lod == 1 else [a, b]; D = (.34, .62, 1., 1., .62, .34) if C.lod == 0 else (.45, .95, 1., .45) if C.lod == 1 else (.95, 1.)
                vs += P_; cs += [tuple(e*c*q_*z for z in gr) for q_ in D]; us += [uv(r, u0+s_*L_/2.4, w0+.5*x) for x in ((0, .05, .1, .9, .95, 1) if C.lod == 0 else (0, .05, .95, 1) if C.lod == 1 else (.05, .95))]
            m = len(vs)//J; F = [(j*m+x, j*m+x+1, (j+1)*m+x+1, (j+1)*m+x) for j in range(J-1) for x in range(m-1)]
            if k == 0 and C.lod < 2: F += [(m-1, 0, m, 2*m-1)]                                        # la gronda sporge: si vede da sotto
            mid = F[(m-1)//2]; nn = (vs[mid[1]]-vs[mid[0]]).cross(vs[mid[2]]-vs[mid[0]]); up = nn.dot(swoop_n(f, uc, max(0, V[k]))) > 0; F = F if up else [g_[::-1] for g_ in F]; mb.add(vs, F, us, cs, smooth=False)
            B = vs[:m] if m > 2 else [vs[0]-N*t, vs[0], vs[1], vs[1]-N*t]; m = len(B); mb.add(B, [tuple(range(m))[::-1] if up else tuple(range(m))], [uv(ENDS[0], .35+.05*x, .3+.3*(x in (0, m-1))) for x in range(m)], [e*(.95 if 0 < x < m-1 else .55) for x in range(m)], smooth=False)
    mb.t = o
    if rafters and C.lod < 2:
        with tint(mb, BEAM_CD):
            for i in range(rafters): u = (i+.5)/rafters; log(mb, R, f(u, .02)+swoop_n(f, u, .02)*-.17+(f(u, 0)-f(u, .1)).normalized()*.05, f(u, .20)-swoop_n(f, u, .20)*.17, .055, .05, wob=.12, seg=1, ends=(1, 0))
    if moss:
        R = random.Random("muschio %.2f %.2f" % (f(0, 0).y, f(1, 1).x)); L_ = (f(.5, 1)-f(.5, 0)).length
        def at(x, y):                                                                              # sotto la gronda il muschio pende
            u, v = min(1, max(0, x/W)), y/L_
            if v >= 0: N = swoop_n(f, u, v); return f(u, v)+N*(.10 if v < .97 else .07), N
            N = swoop_n(f, u, 0); out = (f(u, 0)-f(u, .06)).normalized(); return f(u, 0)+N*.09+out*(.20+.05*min(1, -y*6))+Vector((0, 0, min(0, (y+.12)*.8))), (N+out*1.2).normalized()
        x = R.uniform(.2, .7)
        while x < W-.15:
            a = R.uniform(.32, .90); roof_moss(mb, R, at, x, R.uniform(.04, .16), a, R.uniform(.16, .30), .085); x += a+R.uniform(.35, 1.3)/moss
        for _ in range(round(W*L_*.11*moss)): k = R.randrange(1, K) if K > 1 else 0; roof_moss(mb, R, at, R.uniform(.4, W-.4), V[k]*L_+R.uniform(-.02, .12), R.uniform(.26, .62), R.uniform(.12, .26), .06)
def roof_moss(mb, R, at, x0, y0, a, b, h):
    """Chiazza di muschio posata su at(x, y) -> (punto, normale), in metri: gobba bassa dal bordo irregolare, chiara in cima, con ciuffi d'erba."""
    R = random.Random(R.random()); n, m = L3(15, 9, 7), L3(3, 2, 1); sd = R.uniform(0, 90); rs = S_PAINT[R.choice((0, 3, 4, 7))]; o = getattr(mb, 't', None); mb.t = None; dk, md, lt = hx('#3A4A20'), hx('#74883A'), hx('#B8B850'); vs, us, cs = [], [], []; g_ = R.uniform(.8, 1.1)
    def put_(x, y, t):
        p, N = at(x, y); l = .5+.5*n3((x*3.5, y*3.5, sd), 1.); vs.append(p+N*((h*(1-t**2.6)*(.65+.7*l)) if t < 1 else -.035)); us.append(uv(rs, tri_wave(x/.7), tri_wave(y/.7))); g = max(0, min(1, 1.05-.75*t**1.6+.5*(l-.5))); cs.append(tuple(g_*lerp(*(q[:2] if g < .5 else q[1:]), g*2 if g < .5 else g*2-1) for q in zip(dk, md, lt)))
    put_(x0, y0, 0)
    for j in range(1, m+1):
        for i in range(n): w = 2*math.pi*i/n; t = j/m; k = t*(1+.60*n3((math.cos(w)*1.3, math.sin(w)*1.3, sd), 1.)+.42*t*n3((math.cos(w)*4, math.sin(w)*4, sd+5), 1.)); put_(x0+a*k*math.cos(w), y0+b*k*math.sin(w), t)
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)]
    s_ = sum(((vs[g[1]]-vs[g[0]]).cross(vs[g[2]]-vs[g[0]]) for g in F[:n]), Vector()); F = F if s_.dot(at(x0, y0)[1]) > 0 else [g[::-1] for g in F]; mb.add(vs, F, us, cs); mb.t = o
    for _ in range(L3(round(4+14*a), 3, 0)): p = vs[R.randrange(0, 1+n*(m-1))]; blade(mb, R, (p.x, p.y, p.z-.015), R.uniform(.05, .15), L3(.02, .04, .09), R.uniform(.3, 1.3), R.uniform(0, 6.28), 2, R.uniform(.5, .85))
def ridge_moss(mb, R, f, g, W, keep=.62):
    """Muschio a cavallo del colmo tra la falda davanti f e quella dietro g, a tratti: il legno resta scoperto in mezzo."""
    R0, R = R, random.Random("colmo %.2f %.2f" % (f(0, 1).x, W)); R0.random(); Lf, Lg = (f(.5, 1)-f(.5, 0)).length, (g(.5, 1)-g(.5, 0)).length
    def at(x, y):
        u = min(.97, max(.03, x/W)); s_, L_ = (f, Lf) if y < 0 else (g, Lg); uu = u if s_ is f else (1-u if (g(0, 0)-g(1, 0)).x > 0 else u); v = 1-min(.5, abs(y)/L_); N = swoop_n(s_, uu, v); N = (N*min(1, abs(y)/.18)+Vector((0, 0, 1))*max(0, 1-abs(y)/.18)).normalized(); return s_(uu, v)+N*.10, N
    x = R.uniform(.5, .9)
    while x < W-.5:
        a = R.uniform(.30, .75)
        if R.random() < keep: roof_moss(mb, R, at, x, R.uniform(-.14, .04), a, R.uniform(.20, .42), .075)
        x += a*1.2
def gable_back(mb, x, z0, zt, y0, y1, sg):
    """Fodera scura dietro le assi di un timpano (piano x, da z0 alla curva zt(y)): tra un'asse e l'altra non passa il cielo."""
    m = L3(10, 6, 4); Q = [lerp(y0, y1, i/m) for i in range(m+1)]; F = [(i, i+1, m+2+i, m+1+i) for i in range(m)]
    with tint(mb, '#4A2A20'): mb.add([(x, q, z0) for q in Q]+[(x, q, max(z0+.01, zt(q))) for q in Q], F if sg > 0 else [f[::-1] for f in F], [uv(W_NAT[0], .2+.02*i, .4) for i in range(2*m+2)], [.62]*(2*m+2), smooth=False)
def scroll_beam(mb, R, P_, d, r=.13, k=.20, col=BEAM_CD):
    """Trave lungo i punti P_ con la testa arricciata: in fondo prosegue verso d e si avvolge all'insu' in un ricciolo scolpito."""
    P_ = [Vector(p) for p in P_]; d = Vector(d).normalized(); up = Vector((0, 0, 1)); e = P_[-1]; c = e+d*k*.55+up*k; Q = [c+(d*math.sin(a)-up*math.cos(a))*k*lerp(1., .42, a/5.2) for a in ((.3, 1.2, 2.2, 3.3, 4.4, 5.2) if C.lod < 2 else (.5, 1.8, 3.2))]
    root(mb, R, P_+Q, r, r*.62, col, .10)
def horn_ridge(mb, R, f, out=.55, rise=.62, r=.16, col=BEAM_CD, dz=.10):
    """Trave di colmo che segue l'insellatura di f(u, 1) e prosegue alle due estremita' in un corno grosso, con la testa scolpita a becco."""
    dz -= .06*(C.lod == 2)
    for sg in (-1, 1):
        P_ = [f(.5+sg*t*.5, 1)+Vector((0, 0, dz)) for t in ((-.02, .35, .65, .88, 1.) if C.lod < 2 else (-.02, .6, 1.))]; e = P_[-1]; X_ = Vector((sg, 0, 0)); up = Vector((0, 0, 1)); q = [e+X_*out*.45+up*rise*.16, e+X_*out*.85+up*rise*.52, e+X_*out*.92+up*rise*.86, e+X_*out*.62+up*rise]
        root(mb, R, P_+q, r, r*.62, col, .12)
        if C.lod < 2: root(mb, R, [e+X_*out*.55+up*rise*.18, e+X_*out*.98+up*rise*.18, e+X_*out*1.12+up*rise*.40], r*.62, r*.36, col, .10)   # dente sotto il corno
    if C.lod < 2:                                                                                  # legatura di corda dove i due tronchi del colmo si incontrano
        c = f(.5, 1)+Vector((0, 0, dz)); cord(mb, [c+Vector((-.13+.26*i/L3(40, 12, 1), math.cos(i*2*math.pi/L3(10, 6, 1))*(r+.035), math.sin(i*2*math.pi/L3(10, 6, 1))*(r+.035))) for i in range(L3(41, 13, 2))], .032)
def lamplight(mb, v0, L, r=1.5, k=1.):
    """Luce di lanterne e finestre dipinta nei colori: schiarisce e scalda i vertici da v0 in poi attorno ai punti L."""
    L = [mb.M @ Vector(p) for p in L]
    for i in range(v0, len(mb.v)):
        p = mb.v[i]; g = k*min(1.15, sum(math.exp(-(p-l).length_squared/(r*r)) for l in L)); c = mb.c[i]; mb.c[i] = (min(1.5, c[0]*(1+1.05*g)), min(1.4, c[1]*(1+.72*g)), min(1.3, c[2]*(1+.28*g)))
def porch_lantern(mb, R, x, y, z, drop=.30, s=1.):
    """Lanterna grande a gabbia appesa con un gancio alla trave: z = sotto della trave."""
    zt = z-drop; b = .115*s; h = .30*s
    with tint(mb, '#3E342C'): log(mb, R, (x, y, z+.06), (x, y, zt), .014, wob=.02, seg=1, ends=(0, 0))
    with put(mb, x, y, zt-h-.10*s):
        mb.t, o = hx('#F6B04E'), getattr(mb, 't', None); lathe(mb, [(b*.72, .03*s, 1.), (b*.80, h*.5, 1.1), (b*.62, h, 1.)], FIRE, n=L3(8, 6, 4)); mb.t = o
        lathe(mb, [(0, -.03*s, .7), (b*1.12, -.02*s, .8), (b*1.12, .035*s, 1.)], IRON, n=L3(8, 6, 4)); lathe(mb, [(b*1.25, h-.01*s, .8), (b*1.1, h+.03*s, 1.), (b*.34, h+.11*s, 1.1), (0, h+.13*s, 1.)], IRON, n=L3(8, 6, 4))
        if C.lod == 0: [log(mb, R, (b*.98*math.cos(a), b*.98*math.sin(a), 0), (b*.98*math.cos(a), b*.98*math.sin(a), h), .010, wob=.02, seg=1, ends=(0, 0)) for a in (math.pi*(j/2+.25) for j in range(4))]
def teal_leaf(mb, R, x0, w, h, hinge=-1, brace=True, col=TEAL_CD, y=0.):
    """Anta di assi verde acqua da x0 a x0+w, faccia verso -Y: due traverse, saetta e bandelle di ferro dal lato dei cardini."""
    k = L3(max(3, round(w/.16)), 2 if w < .6 else 3, 1)
    with tint(mb, col):
        for i in range(k): plank(mb, R, (x0+(i+.5)*w/k, y, h/2+R.uniform(-.006, .006)), (w/k-.012, .045, h), long=2, bev=.008)
        if C.lod == 2: return
        for z in (h*.17, h*.80): plank(mb, R, (x0+w/2, y-.038, z), (w*.96, .034, max(.07, h*.055)), bev=.006)
        if brace and C.lod == 0: a, b = Vector((x0+(.10 if hinge < 0 else .90)*w, y-.036, h*.21)), Vector((x0+(.90 if hinge < 0 else .10)*w, y-.036, h*.76)); lay(mb, R, a, b, max(.06, w*.11), .030, Vector((1, 0, 0)), .005)
    if C.lod == 0:
        o, mb.t = getattr(mb, 't', None), None; e = x0+.01 if hinge < 0 else x0+w-.01; [iron_strap(mb, e, e-hinge*w*.74, z, y-.058, max(.035, min(.07, h*.034)), 3) for z in (h*.17, h*.80)]; mb.t = o
def teal_door(mb, R, w=.96, h=1.98, peep=True, opens=True):
    """Porta a filo muro: anta verde acqua con bandelle, anello, spioncino acceso e soglia. Centrata in x = 0, piano y = 0.
    Con opens l'anta e' un file a parte col perno a sinistra (DOORS), da vicino si apre; nei livelli lontani resta nel corpo."""
    opening(mb, w+.5, h+.35); quad(mb, [(-w/2-.12, .06, -.02), (w/2+.12, .06, -.02), (w/2+.12, .06, h+.12), (-w/2-.12, .06, h+.12)], PLASTER, (.10, .07, .05))
    body = mb
    if opens and C.lod == 0: mb = MB(); mb.t = getattr(body, 't', None); mb.M = Matrix.Translation((w/2, .045, 0))
    teal_leaf(mb, R, -w/2, w, h, -1, y=-.03)
    if peep:                                                                                       # finestrella accesa con la croce di ferro
        z = h*.56; s_ = .12
        with tint(mb, '#8E5A3E'): plank(mb, R, (0, -.075, z+s_), (s_*2+.10, .05, s_*2+.10), bev=.01)
        o, mb.t = getattr(mb, 't', None), hx('#F2B04E'); quad(mb, [(-s_, -.103, z), (s_, -.103, z), (s_, -.103, z+2*s_), (-s_, -.103, z+2*s_)], LITC, 1., [(.4, .3), (.8, .3), (.9, .6), (.5, .6)]); mb.t = o
        if C.lod == 0:
            with tint(mb, '#3A3430'): plank(mb, R, (0, -.108, z+s_), (.022, .014, 2*s_), long=2, bev=.002); plank(mb, R, (0, -.109, z+s_), (2*s_, .014, .022), bev=.002)
    if C.lod < 2:
        with put(mb, w*.36, -.075, h*.44, 0, 90): lathe(mb, [(.05, 0, .8), (.065, .012, 1.2), (.03, .026, .9), (0, .03, .9)], IRON, n=8)
        with put(body, 0, -.30, 0, 0, -90): stone(body, R, -w*.60, -.30, w*1.2, .58, .10)
    if mb is not body:
        blade(mb, R, (w/2, .03, .4), .05, .01, .1, 0, 0); q = body.M @ Vector((-w/2, -.045, 0)); X_ = body.M.to_3x3() @ Vector((1, 0, 0))
        DOORS.append((mb, tuple(round(k, 3) for k in q), round(math.degrees(math.atan2(X_.y, X_.x)), 1), round(w, 2), round(h, 2)))
def teal_window(mb, R, x, y, z, w, h, sw=.40, open_=16, frame='#9A5A3A'):
    """Finestra accesa con davanzale e due imposte verde acqua spalancate contro il muro, ognuna sui suoi cardini."""
    with put(mb, x, y, z):
        win(mb, R, w, h, frame=frame, lit=True)
        with tint(mb, frame): plank(mb, R, (0, -.11, -.05), (w+.26, .22, .08))
        for sg in (-1, 1):
            with put(mb, sg*(w/2+.055), -.09, -.01, -sg*open_): teal_leaf(mb, R, 0 if sg > 0 else -sw, sw, h+.05, -sg)
def log_bench(mb, R, x, y, z, w=1.6, h=.46):
    """Panca: mezzo tronco spianato su due ceppi."""
    with tint(mb, '#C07A48'): plank(mb, R, (x, y, z+h-.05), (w, .36, .10), bev=.02)
    with tint(mb, BEAM_CD): [log(mb, R, (x+sg*(w/2-.24), y, z-.03), (x+sg*(w/2-.24), y, z+h-.09), .12, .11, wob=.1, seg=1) for sg in (-1, 1)]
# ---- case di Cedar Deep
RED = '#B05A3E'; TEAL = '#4E8F86'
def log_wall(mb, R, x0, x1, y, H, r=.16, gaps=(), z0=0., over=.34):
    """Parete di tronchi rossi sovrapposti lungo X; gaps = vani (xa, xb, za, zb) lasciati liberi."""
    n = round(H/(r*1.86)); st = H/n
    with tint(mb, RED):
        for k in range(n):
            z = z0+(k+.5)*st; cut = sorted((a, b) for a, b, c, d in gaps if c < z < d); xs = [x0-over]+[q for c in cut for q in c]+[x1+over]
            for a, b in zip(xs[::2], xs[1::2]): log(mb, R, (a, y, z), (b, y, z), r, r*R.uniform(.93, 1.), wob=.11, ends=(1, 1), seg=L3(max(2, round((b-a)/1.1)), 2, 1))
def log_box(mb, R, X, Y, H, r=.16, front=(), z0=0., sides=()):
    log_wall(mb, R, -X, X, -Y, H, r, front, z0); log_wall(mb, R, -X, X, Y, H, r, (), z0)
    for sg in (-1, 1):
        with put(mb, sg*X, 0, r*.93, 90): log_wall(mb, R, -Y, Y, 0, H, r, sides, z0)
    with tint(mb, '#4A332A'):                                                                     # impasto scuro tra i tronchi
        for a, b in (((-X, -Y+.05), (X, -Y+.05)), ((X, Y-.05), (-X, Y-.05)), ((X-.05, -Y), (X-.05, Y)), ((-X+.05, Y), (-X+.05, -Y))): quad(mb, [(*a, z0), (*b, z0), (*b, z0+H), (*a, z0+H)], PLASTER, .7) if not (front and a[1] == b[1] == -Y+.05) else None
def wall_boards(mb, R, x0, x1, y, zb, zt, col=('#A8754C', '#96663F', '#B58354'), w=.24, gaps=()):
    """Assi verticali tra zb e zt(x), con i vani (xa, xb, za, zb) lasciati liberi."""
    n = max(2, round((x1-x0)/L3(w, w*1.7, w*3))); zt = zt if callable(zt) else (lambda x, q=zt: q)
    for i in range(n):
        x = lerp(x0, x1, (i+.5)/n); W = (x1-x0)/n; Z = [zb]+[q for a, b, c, d in sorted(gaps, key=lambda g: g[2]) if a-W*.35 < x < b+W*.35 for q in (c, d)]+[zt(x)]
        with tint(mb, R.choice(col)): [plank(mb, R, (x, y-R.uniform(0, .012), (a+b)/2), (W*.955, .055, b-a), long=2, bev=.01) for a, b in zip(Z[::2], Z[1::2]) if b-a > .05]
def glow(mb, R, x, y, z, w, h, sill=True):
    """Finestra accesa con telaio grosso di cedro e davanzale."""
    with put(mb, x, y, z): win(mb, R, w, h, frame='#8A5A3C', lit=True)
    with tint(mb, '#8E5A3E'):
        if sill: plank(mb, R, (x, y-.10, z-.05), (w+.30, .22, .08))
# ---- parti della casa della loggia: ogni oggetto ha un seme suo, quindi nei tre livelli sta nello stesso posto con la stessa forma, solo piu' semplice
_GL = dict(wall='#A8432B', post='#B9552F', beam='#A9522F', trim='#8F3D26', floor='#96583A', stone='#938C8E', end='#EDB79C')
def _gl_R(k): return random.Random("loggia "+k)
def _gl_log(mb, R, p0, p1, r0, r1=None, col='#B9552F', n=(12, 6, 4), step=(.7, 2.2, 2.2), ends=(1, 1), out=None, arc=82, wob=.015, shell=True):
    """Tronco: vena in scala vera (si specchia oltre i 2,2 m e attorno al fusto), lato di sotto in ombra, teste coi loro anelli.
    out = verso in cui guarda un tronco di parete: si costruisce solo lo spicchio visibile, scuro nelle fughe."""
    p0, p1 = Vector(p0), Vector(p1); r1 = r1 or r0*R.uniform(.90, .98); ax = p1-p0; L = ax.length; ax.normalize(); sd = R.uniform(0, 90); tone = R.uniform(.86, 1.06); rw = R.choice((W_PAINT[1], W_PAINT[2], W_PAINT[3])); u0 = R.uniform(0, max(0, 1-L/2.2))
    e1 = Vector(out) if out else (Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((0, -1, 0))); e1 = (e1-ax*e1.dot(ax)).normalized(); e2 = ax.cross(e1); q = C.lod; N = n[q]; T = max(1, math.ceil(L/2.2-.02)); m = T*max(1, round(L/T/step[q])); K = 4 if r0 > .12 and N % 4 == 0 else 2
    A = [math.radians(arc)*k for k in ((-1, -.72, -.36, 0, .36, .72, 1), (-1, -.62, 0, .62, 1), (-1, -.6, .6, 1))[q]] if out else [2*math.pi*(i/N+.5/N) for i in range(N+1)]; V = [tri_wave(k) for k in ((0, .28, .64, 1, 1.36, 1.72, 2), (0, .38, 1, 1.62, 2), (0, .3, .7, 1))[q]] if out else [tri_wave(K*i/N) for i in range(N+1)]
    D = [(L*i/m, 1.) for i in range(m+1)]; big = 1.10 if N == 4 and not out else 1.                 # il quadrato riprende la larghezza del tondo
    if q == 0 and not out: D = ([(0, .86)] if ends[0] else [])+[(min(L-.02, max(.02, d)), k) if any(ends) else (d, k) for d, k in D]+([(L, .86)] if ends[1] else [])
    vs, us, cs, w = [], [], [], len(A)
    for d, k in D:
        t = d/L; c = p0+ax*d+(e1*n3((d*.6, sd, 0), 1.)+e2*n3((d*.6, sd, 9), 1.))*wob*2*(0 < t < 1); u = tri_wave(t*T) if T > 1 else u0+d/2.2
        for i, a in enumerate(A):
            a_ = a if out else 2*math.pi*((i % N)/N+.5/N); o = e1*math.cos(a_)+e2*math.sin(a_); r = lerp(r0, r1, t)*k*big*(1+.13*n3((math.cos(a_)*1.2, math.sin(a_)*1.2, d*.5+sd), 1.)); g = lerp(.60, 1.04, .5+.5*o.z) if not out else 1.05-.62*abs(a/A[-1])**3.2; vs.append(c+o*r); us.append(uv(rw, u, .04+.92*V[i])); cs.append(tone*g*(.72 if k < 1 else 1))
    if shell:
        with tint(mb, col): mb.add(vs, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(len(D)-1) for i in range(w-1)], us, cs)
    for e, on in ((0, ends[0]), (1, ends[1])):
        if not on or out: continue
        g = vs[(len(D)-1)*w*e:(len(D)-1)*w*e+N]; s_ = [uv(ENDS[int(sd) % 2], .5+.44*math.cos(2*math.pi*i/N), .5+.44*math.sin(2*math.pi*i/N)) for i in range(N)]; F = tuple(range(N))
        with tint(mb, _GL['end']): mb.add(g, [F[::-1] if not e else F], s_, [tone]*N, smooth=False)
def _gl_board(mb, R, x, z, w, h, y=0., d=.04, long=0, sides='lrtb', far='', bev=.010, top=None, col=None, back=False, tone=None):
    """Asse con la faccia a y-d verso -Y, centrata in (x, z): faccia e smussi, piu' i fianchi elencati (far = fianchi tenuti nel modello lontano). top = quote dei due spigoli alti."""
    r = R.choice(W_PAINT); u0, v0, k = R.uniform(0, max(0, 1-(h if long else w)/2.15)), R.uniform(0, max(0, .92-(w if long else h)/.29)), tone or R.uniform(.84, 1.06); q = C.lod; b = bev if q == 0 else 0; zl, zr = top or (z+h/2, z+h/2)
    O = [(x-w/2, z-h/2), (x+w/2, z-h/2), (x+w/2, zr), (x-w/2, zl)]; I = [(O[0][0]+b, O[0][1]+b), (O[1][0]-b, O[1][1]+b), (O[2][0]-b, O[2][1]-b), (O[3][0]+b, O[3][1]-b)]
    U = lambda p: uv(r, *((u0+(p[1]-O[0][1])/2.15, v0+(p[0]-O[0][0])/.29) if long else (u0+(p[0]-O[0][0])/2.15, v0+(p[1]-O[0][1])/.29))); S = far if q == 2 else sides; vs = [(a, y-d, c) for a, c in I]+[(a, y-d+b, c) for a, c in O]+[(a, y, c) for a, c in O]; F, cs = [(0, 1, 2, 3)], [k*1.02, k*1.02, k, k]+[k*.70]*4+[k*.55]*4; us = [U(p) for p in I+O+O]
    if b: F += [(4+i, 4+(i+1) % 4, (i+1) % 4, i) for i in range(4)]
    for i, s_ in enumerate('brtl'):                                                                # fianchi con la vena che gira lo spigolo
        if s_ not in S: continue
        j = (i+1) % 4; e = len(vs); o = ((0, -d), (d, 0), (0, d), (-d, 0))[i]; vs += [vs[8+i], vs[8+j], vs[4+j], vs[4+i]]; us += [U((O[i][0]+o[0], O[i][1]+o[1])), U((O[j][0]+o[0], O[j][1]+o[1])), U(O[j]), U(O[i])]; cs += [k*.62, k*.62, k*.86, k*.86]; F.append((e, e+1, e+2, e+3))
    if back: F.append((11, 10, 9, 8))
    if col:
        with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)
    else: mb.add(vs, F, us, cs, smooth=False)
def _gl_floor(mb, R, x0, x1, ys, z, d=.07, col='#96583A'):
    """Assito a tavole sfalsate lungo X, in piano alla quota z: la prima fila mostra il bordo verso -Y."""
    with put(mb, 0, 0, z-d, 0, -90):
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            x = x0
            while x < x1-.01:
                e = x+R.uniform(1.25, 2.1); e = x1 if x1-e < .7 else e; e = min(e, x+2.14); _gl_board(mb, R, (x+e)/2, (a+b)/2, e-x-.008, b-a-.010, 0, d, 0, ('b' if j == 0 else '')+('l' if x == x0 else '')+('r' if e == x1 else ''), 'b' if j == 0 else '', col=col); x = e
def _gl_stone(mb, R, x, z, w, h, d=.12, clip=None, full=False):
    """Pietra a cuscino sul piano XZ che sporge verso -Y. Il contorno e' una funzione dell'angolo: con meno lati resta la stessa pietra."""
    sd = R.uniform(0, 90); sq = R.uniform(3.6, 7.); r = S_PAINT[R.choice((0, 2, 3, 4, 6, 7, 0, 3, 5))]; fu, fv = R.choice((-1, 1)), R.choice((-1, 1)); tone = R.uniform(.70, 1.06); wa = R.uniform(-.05, .05); d *= R.uniform(.85, 1.1); a, b = w/2, h/2; q = C.lod; A = [math.radians(k) for k in ((18, 42, 66, 114, 138, 162, 198, 222, 246, 294, 318, 342), (40, 90, 140, 220, 270, 320), (45, 135, 225, 315))[q]]; N = len(A)   # spigoli sempre presi: pietre squadrate, non punte
    P_ = ([(1., 0, .20), (.985, .55, .66), (.82, .96, 1.)], [(1., 0, .30), (.90, .93, .96)], [(1., 0, .30), (.93, .93, .93)] if full else [(.985, .93, .86)])[q]; vs, us, cs = [], [], []
    for s_, y, sh in P_:
        for i in range(N):
            ct, st = math.cos(A[i]), math.sin(A[i]); k = (abs(ct)**sq+abs(st)**sq)**(-1/sq)*(1.+.10*n3((ct*1.3, st*1.3, sd), 1.))*s_; X_, Z_ = a*ct*k, b*st*k
            p = clip(x+X_, z+Z_) if clip else (x+X_, z+Z_); vs.append((p[0], -d*y, p[1])); c = .48*(1+d*(1-y)/max(a, b))/(1+d/max(a, b)); us.append(uv(r, .5+fu*c*X_/s_/max(a, b), .5+fv*c*Z_/s_/max(a, b))); g = tone*sh*lerp(.80, 1.08, .5+.5*st); cs.append((g*(1+wa), g, g*(1-wa)))   # la trama gira sul fianco invece di stirarsi
    Q = len(P_); F = [(j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i) for j in range(Q-1) for i in range(N)]
    if q == 0: vs.append((sum(v[0] for v in vs[-N:])/N, -d*1.05, sum(v[2] for v in vs[-N:])/N)); us.append(uv(r, .5, .5)); cs.append((tone*1.05,)*3); F += [((Q-1)*N+i, (Q-1)*N+(i+1) % N, Q*N) for i in range(N)]
    else: F.append(tuple(range((Q-1)*N, Q*N)))
    mb.add(vs, F, us, cs)
def _gl_courses(mb, R, x0, x1, Z, wd=(.42, .74), d=.12, clip=None, lim=None, hole=None):
    """Muro a corsi di altezze Z: pietre di larghezza varia, qualcuna spaccata in due. lim(z) = tratto da riempire a quella quota, hole = vano (xa, xb, za, zb)."""
    for z0, z1 in zip(Z, Z[1:]):
        a, b = lim(z0) if lim else (x0, x1); T_ = [(a, b)] if not hole or z1 <= hole[2]+.02 or z0 >= hole[3]-.02 else [(a, hole[0]), (hole[1], b)]
        for a, b in T_:
            if b-a < .14: continue
            n = max(1, round((b-a)/R.uniform(*wd))); c = [0.]
            for _ in range(n): c.append(c[-1]+R.uniform(.7, 1.3))
            c = [lerp(a, b, q/c[-1]) for q in c]
            for p, q in zip(c, c[1:]):
                if z1-z0 > .27 and R.random() < .22: k = lerp(z0, z1, R.uniform(.42, .6)); [_gl_stone(mb, R, (p+q)/2, (e+f)/2, q-p, f-e, d, clip) for e, f in ((z0, k), (k, z1))]
                else: _gl_stone(mb, R, (p+q)/2, (z0+z1)/2+R.uniform(-.008, .008), q-p, z1-z0, d, clip)
def _gl_tube(mb, R, P_, r0, r1, col, sub=(3, 2, 1), n=(8, 6, 4)):
    """Legno curvo lungo i punti P_ (Catmull-Rom), nodoso; nei livelli lontani passa per gli stessi punti."""
    P_ = [Vector(p) for p in P_]; q = C.lod; M_ = len(P_)-1; m = M_*sub[q]; N = n[q]; sd = R.uniform(0, 90); Q = []; vs, us, cs = [], [], []; s_ = None; run = 0.; big = 1.10 if N == 4 else 1.; rw = W_PAINT[R.choice((1, 2, 3))]
    for i in range(m+1):
        t = i/m*M_; a = min(int(t), M_-1); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(M_, a+2)]; Q.append(.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    for i, p in enumerate(Q):
        run += (p-Q[i-1]).length/2.2 if i else 0; d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else (Vector((0, 0, 1))-d*d.z).normalized(); t = d.cross(s_); rr = big*lerp(r0, r1, (i/m)**.8)*(1+.14*n3((i/m*M_*.9, sd, 1), 1.))
        for k in range(N+1): a = 2*math.pi*((k % N)+.5)/N; o = s_*math.cos(a)+t*math.sin(a); vs.append(p+o*rr*(1+.07*n3((math.cos(a)*1.3, math.sin(a)*1.3, i/m*M_*.6+sd), 1.))); us.append(uv(rw, tri_wave(run), .05+.9*tri_wave(2*k/N))); cs.append(lerp(.58, 1.06, .5+.5*o.z))
    e = m*(N+1)
    with tint(mb, col): mb.add(vs, [(i*(N+1)+k, i*(N+1)+k+1, (i+1)*(N+1)+k+1, (i+1)*(N+1)+k) for i in range(m) for k in range(N)]+[tuple(range(N))[::-1], tuple(range(e, e+N))], us, cs)
def _gl_spin(mb, prof, r, n, col=None, rep=1):
    """Solido tornito col profilo intero a ogni livello (lathe da lontano ne salta meta')."""
    vs, us, cs, Q = [], [], [], len(prof); o = getattr(mb, 't', None); mb.t = hx(col) if col else o
    for j, (rr, z, sh) in enumerate(prof):
        for i in range(n+1): a = 2*math.pi*(i % n)/n; vs.append((rr*math.cos(a), rr*math.sin(a), z)); us.append(uv(r, tri_wave(i/n*rep), j/(Q-1))); cs.append(sh)
    mb.add(vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(Q-1) for i in range(n)], us, cs); mb.t = o
def _gl_leaf(mb, R, x0, w, h, hinge=-1, y=0., irons=False, back=False):
    """Anta verde acqua: assi accostate e due traverse, le stesse a ogni distanza."""
    k = max(2, round(w/.17)); c = [0.]
    for _ in range(k): c.append(c[-1]+R.uniform(.85, 1.15))
    for a, b in zip(c, c[1:]): a, b = x0+w*a/c[-1], x0+w*b/c[-1]; _gl_board(mb, R, (a+b)/2, h/2, b-a-.006, h, y, .045, 2, ('l' if a == x0 else '')+('r' if b > x0+w-.01 else '')+'tb', '', col=R.choice(('#4FA79B', '#5BB3A6', '#479A90')), back=back)
    for z in (h*.17, h*.82): _gl_board(mb, R, x0+w/2, z, w*.95, max(.07, h*.06), y-.045, .03, 0, 'tb', '', .008, col='#418F86')
    if irons:
        e = x0+.01 if hinge < 0 else x0+w-.01
        for z in (h*.17, h*.82): _gl_board(mb, R, e-hinge*w*.36, z, w*.72, .042, y-.075, .010, 0, 'tb', '', .004, col='#4A3E38')
def _gl_window(mb, R, x, y, z, w, h, sw=.38, open_=14, d=.13):
    """Finestra accesa incassata nel telaio di cedro, croce di listelli, davanzale e due imposte aperte sui cardini."""
    with put(mb, x, y, z):
        with tint(mb, '#F0A848'): mb.add([(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5))], [.62, .8, 1., .9], smooth=False)
        c = _GL['trim']; _gl_board(mb, R, 0, h/2, .045, h, 0, .035, 2, 'lr', '', .006, col=c); [_gl_board(mb, R, 0, h*k, w, .04, 0, .03, 0, 'tb', '', .006, col=c) for k in ((.36, .68) if h > .6 else (.5,))]
        for sg in (-1, 1): _gl_board(mb, R, sg*w/2, h/2, .10, h+.10, .03, d+.03, 2, 'lr', '', col=c)
        _gl_board(mb, R, 0, h+.04, w+.24, .13, .03, d+.05, 0, 'lrtb', 'b', col=c); _gl_board(mb, R, 0, -.05, w+.28, .09, .03, d+.12, 0, 'lrtb', 't', col=c)
        for sg in (-1, 1):
            with put(mb, sg*(w/2+.055), -d+.01, 0, -sg*open_): _gl_leaf(mb, R, 0 if sg > 0 else -sw, sw, h+.02, -sg)
def _gl_door(mb, R, w, h, opens):
    """Porta come teal_door (stesse misure, stesso perno e stesso file d'anta), con l'anta uguale a ogni distanza."""
    opening(mb, w+.5, h+.35); quad(mb, [(-w/2-.12, .06, -.02), (w/2+.12, .06, -.02), (w/2+.12, .06, h+.12), (-w/2-.12, .06, h+.12)], PLASTER, (.10, .07, .05)); body = mb
    if opens and C.lod == 0: mb = MB(); mb.t = getattr(body, 't', None); mb.M = Matrix.Translation((w/2, .045, 0))
    _gl_leaf(mb, R, -w/2, w, h, -1, -.005, True, mb is not body); s_, z = .12, h*.56
    if opens:                                                                                      # finestrella accesa con la croce
        _gl_board(mb, R, 0, z+s_, 2*s_+.10, 2*s_+.10, -.045, .05, 0, 'lrtb', '', col='#8E4A30'); o, mb.t = getattr(mb, 't', None), hx('#F2B04E'); quad(mb, [(-s_, -.099, z), (s_, -.099, z), (s_, -.099, z+2*s_), (-s_, -.099, z+2*s_)], LITC, 1., [(.4, .3), (.8, .3), (.9, .6), (.5, .6)]); mb.t = o
        _gl_board(mb, R, 0, z+s_, .024, 2*s_, -.099, .010, 2, '', '', .003, col='#3A3430'); _gl_board(mb, R, 0, z+s_, 2*s_, .024, -.099, .012, 0, '', '', .003, col='#3A3430')
    if C.lod < 2:
        with put(mb, w*.36, -.050, h*.44, 0, 90): _gl_spin(mb, [(.05, 0, .8), (.065, .012, 1.2), (.03, .026, .9), (0, .03, .9)], IRON, L3(8, 5, 4))
    with put(body, 0, -.16, 0, 0, -90): _gl_board(body, R, 0, 0, w*1.14, .26, 0, .045, 0, 'lrb', 'b', .012, col=_GL['trim'])   # soglia
    if mb is not body:
        blade(mb, R, (w/2, .03, .4), .05, .01, .1, 0, 0); q = body.M @ Vector((-w/2, -.045, 0)); X_ = body.M.to_3x3() @ Vector((1, 0, 0))
        DOORS.append((mb, tuple(round(k, 3) for k in q), round(math.degrees(math.atan2(X_.y, X_.x)), 1), round(w, 2), round(h, 2)))
def _gl_lantern(mb, R, x, y, z, drop=.16, s=1.15):
    """Lanterna a gabbia appesa alla trave (z = sotto della trave), con stecche, piatto e cappello uguali da vicino e da lontano."""
    b, h, zt = .115*s, .30*s, z-drop-.10*s; n = L3(8, 6, 4)
    with put(mb, x, y, zt-.30*s):
        _gl_log(mb, R, (0, 0, h+.12*s), (0, 0, h+.16+.10*s+.08), .014, .014, '#3E342C', (4, 3, 3), ends=(0, 0), wob=0); _gl_spin(mb, [(b*.78, .03*s, 1.), (b*.84, h*.5, 1.1), (b*.68, h, 1.)] if C.lod < 2 else [(b*.85, .03*s, 1.05), (b*.76, h, 1.05)], FIRE, n, '#F6A845')
        _gl_spin(mb, [(0, -.03*s, .6), (b*1.12, -.02*s, .8), (b*1.08, .035*s, 1.)], IRON, n, '#C8B8A8'); _gl_spin(mb, [(b*.70, h, .5), (b*1.30, h-.015*s, .8), (b*.36, h+.11*s, 1.1), (0, h+.14*s, 1.)], IRON, n, '#C8B8A8')
        if C.lod < 2: [_gl_log(mb, R, (b*.96*math.cos(a), b*.96*math.sin(a), 0), (b*.96*math.cos(a), b*.96*math.sin(a), h), .011, .011, '#3E342C', (4, 3, 3), ends=(0, 0), wob=0) for a in (math.pi*(j/2+.25) for j in range(4))]
def _gl_bunch(mb, R, x, y, z):
    """Mazzo d'erbe a seccare: poche foglie grandi legate a un filo, le stesse a ogni livello."""
    _gl_log(mb, R, (x, y, z-.12), (x, y, z+.05), .014, .010, '#8A6A3A', (4, 4, 3), ends=(0, 0), wob=0); g = R.choice((0, 2))
    for i in range(10):
        a = 6.28*i/10*2.4+R.uniform(-.3, .3); t = i/9; r = .03+.075*t; p = Vector((x+r*.5*math.cos(a), y+r*.4*math.sin(a), z-.09-.10*(1-t))); l = lerp(.34, .20, t)*R.uniform(.9, 1.1); d = Vector((math.cos(a)*.34, math.sin(a)*.30, -1)).normalized(); s_ = Vector((-math.sin(a), math.cos(a), 0))*.034; r_ = BLADES[g if i % 3 else 1]
        mb.add([p, p+d*l*.5+s_, p+d*l, p+d*l*.5-s_], [(0, 1, 2, 3)], [uv(r_, .5, .05), uv(r_, 1, .4), uv(r_, .5, .95), uv(r_, 0, .4)], [.42, .74, .88, .74], mat=1)
def _gl_fern(mb, R, x, y, s=.55):
    """Felce ai piedi del muro, presente a ogni distanza: fronde ad arco, piu' o meno frastagliate."""
    m = L3(6, 3, 2)
    for i in range(5):
        a = 6.28*i/5+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); l = s*R.uniform(.75, 1.15); g = R.choice((0, 2, 2)); q_ = R.uniform(.55, .85); P_ = [Vector((x, y, 0))+d*l*t+Vector((0, 0, l*(1.1*t-1.05*t*t))) for t in (j/m for j in range(m+1))]
        for j in range(m):
            b, c = P_[j], P_[j+1]; q = l*.21*math.sin(math.pi*min(1, (j+.8)/m))+.01
            for sg in (-1, 1): frond(mb, [b, c, b.lerp(c, .8)+w*sg*q-Vector((0, 0, q*.35)), b.lerp(c, .2)+w*sg*q*.8-Vector((0, 0, q*.2))][::sg], g, tuple(q_*z for z in ((.6, .7, 1.05, .9) if sg > 0 else (.9, 1.05, .7, .6))))
def _gl_chimney(mb, R, x, y, z0, z1, r0=.42, r1=.34):
    """Comignolo tondo di sassi, solo dal tetto in su, con collare e lastra di pietra."""
    Z = [lerp(z0, z1, k/6) for k in range(7)]; n = 7
    with put(mb, x, y, 0), tint(mb, _GL['stone']):
        with tint(mb, '#4A4440'): _gl_spin(mb, [(r0-.03, z0, .8), (r1-.03, z1, .9)], PLASTER, n)
        for k, (a, b) in enumerate(zip(Z, Z[1:])):
            r = lerp(r0, r1, k/5)-.035; W = 2*math.pi*r/n*1.10; off = 25.7*(k % 2)+R.uniform(-6, 6)
            for i in range(n):
                q = off+360*i/n
                with put(mb, r*math.cos(math.radians(q)), r*math.sin(math.radians(q)), (a+b)/2, q+90): _gl_stone(mb, R, 0, 0, W, b-a, .085)
        with tint(mb, '#8E8A8C'): _gl_spin(mb, [(r1*.9, z1-.02, .5), (r1*1.42, z1+.01, .75), (r1*1.38, z1+.12, 1.), (r1*.95, z1+.17, 1.05), (r1*.62, z1+.18, .9), (r1*.60, z1+.12, .25), (0, z1+.10, .12)], S_PAINT[0], L3(12, 9, 6), rep=4)
def forest_gallery_house(R):
    """Casa della loggia: tronchi rosso cupo su un basamento di pietra grigia, galleria davanti con porte e imposte verde acqua e lanterne calde,
    testata di pietra a destra, tetto curvo d'assi col colmo a corna. Sul retro finestre e la scala a pioli appesa."""
    mb = MB(); X, Y, H, r, F, G = 4.4, 2.2, 2.5, .165, .55, 1.75; zE, zR = F+H-.18, F+H+2.30; yf = -Y-G; S = _gl_R; st = H/8; K_ = _GL
    f = swoop(X+.90, yf-.55, zE-.12, 0, zR, 1.75, .16, .42, .12, .10); g = swoop(X+.90, Y+.65, zE+.14, 0, zR, 1.45, .16, .42, .10); roof = lambda q, u=.08: (f(u, 1-q/(yf-.55)) if q < 0 else g(u, 1-q/(Y+.65))).z
    with tint(mb, K_['stone']):                                                                    # basamento: un corso grosso sotto terra, due in vista
        for i, (x, y, rz, w) in enumerate(((-X-.25, yf-.05, 0, 2*X+.5), (X+.25, yf-.05, 90, 2*Y+G+.3), (X+.25, Y+.25, 180, 2*X+.5), (-X-.25, Y+.25, -90, 2*Y+G+.3))):
            with put(mb, x, y, 0, rz): quad(mb, [(0, 0, -.4), (w, 0, -.4), (w, 0, F-.05), (0, 0, F-.05)], PLASTER, (.30, .25, .22)); _gl_courses(mb, S("base %d" % i), -.05, w+.05, (-.4, -.06, .22, F-.05), (.55, .85), .11)
    v0 = len(mb.v); d0, d1 = -2.5, 1.35; W_ = ((-1.22, .12, .40), (2.55, 3.55, .40), (-4.10, -3.60, .25)); zw = (F+3*st, F+6*st); B_ = ((-3.12, -2.18), (2.18, 3.12)); lp = [(-2.95, yf+.12), (-.60, yf+.12), (3.20, yf+.12)]
    quad(mb, [(-X-.2, yf-.1, F-.03), (X+.2, yf-.1, F-.03), (X+.2, -Y, F-.03), (-X-.2, -Y, F-.03)], PLASTER, (.16, .10, .07)); _gl_floor(mb, S("assito"), -X-.30, X+.30, [lerp(yf-.12, -Y+.02, j/7) for j in range(8)], F+.035, col=K_['floor'])
    for rz, w, o_ in ((180, X+.31, Y), (90, Y+.05, X), (-90, Y+.05, X)):                            # banchina di legno fra il basamento e i tronchi
        with put(mb, 0, 0, 0, rz): _gl_floor(mb, S("banchina %d" % rz), -w, w, [-o_-.31, -o_+.05], F+.04, .10, K_['floor'])
    with tint(mb, '#3A1A12'):                                                                      # impasto scuro tra i tronchi
        for a, b in (((-X, -Y+.04), (X, -Y+.04)), ((X, Y-.04), (-X, Y-.04)), ((-X+.04, Y), (-X+.04, -Y))): quad(mb, [(*a, F), (*b, F), (*b, F+H), (*a, F+H)], PLASTER, .7)
    T_ = S("tronchi"); near = (.55, 1.1, 2.2)
    for k in range(9):                                                                             # il nono corso chiude il fronte fin sotto il tetto del portico
        z = F+(k+.5)*st; cut = sorted([(d-.56, d+.56) for d in (d0, d1) if k < 7]+[(a, b) for a, b, _ in W_ if 3 <= k < 6]); xs = [-X-.02]+[q for c in cut for q in c]+[X-.10]
        for a, b in zip(xs[::2], xs[1::2]): _gl_log(mb, T_, (a, -Y, z), (b, -Y, z), .172, .172, K_['wall'], step=(.55, 1.1, 1.7), out=(0, -1, 0), wob=.006)
        if k == 8: continue
        xs = [-X-.02]+([q for c in B_ for q in c] if 3 <= k < 6 else [])+[X-.10]
        for a, b in zip(xs[::2], xs[1::2]): _gl_log(mb, T_, (b, Y, z), (a, Y, z), .172, .172, K_['wall'], step=(.9, 2.2, 2.2), out=(0, 1, 0), wob=.006)
        for y in (-Y, Y): _gl_log(mb, T_, (-X-T_.uniform(.29, .36), y, z), (-X, y, z), r*.97, r, K_['wall'], ends=(1, 0), step=(1, 1, 1))
    for k in range(9):                                                                             # fianco sinistro, sfalsato di mezzo corso come negli incastri veri
        z = F+k*st; _gl_log(mb, T_, (-X, Y, z), (-X, -Y, z), .172, .172, K_['wall'], step=(.9, 2.2, 2.2), out=(-1, 0, 0), wob=.006)
        if k: [_gl_log(mb, T_, (-X, sg*(Y+T_.uniform(.29, .36)), z), (-X, sg*Y, z), r*.97, r, K_['wall'], ends=(1, 0), step=(1, 1, 1)) for sg in (-1, 1)]
    for d in (d0, d1):
        D_ = S("porta %.1f" % d)
        with put(mb, d, -Y-.12, F+.02): _gl_door(mb, D_, .96, 1.98, d == d1)                      # quella di sinistra e' sbarrata da dentro
        [_gl_log(mb, D_, (d+sg*.60, -Y-.14, F), (d+sg*.60, -Y-.14, F+2.1), .10, .095, K_['trim'], ends=(0, 0), step=near) for sg in (-1, 1)]; _gl_log(mb, D_, (d-.80, -Y-.16, F+2.14), (d+.80, -Y-.16, F+2.14), .125, .12, K_['trim'], step=near)
    for i, (a, b, sw) in enumerate(W_): _gl_window(mb, S("finestra %d" % i), (a+b)/2, -Y-.07, zw[0]+.05, b-a-.05, zw[1]-zw[0]-.09, sw)
    for i, (a, b) in enumerate(B_):
        with put(mb, 0, 0, 0, 180): _gl_window(mb, S("finestra dietro %d" % i), (a+b)/2, -Y-.07, zw[0]+.05, b-a-.05, zw[1]-zw[0]-.09, .38)
    Q_ = S("retro"); [_gl_log(mb, Q_, (x, Y+.10, F), (x, Y+.10, F+H+.05), .12, .11, K_['beam'], ends=(0, 0)) for x in (-1.45, 1.45)]   # montanti che legano la parete lunga
    for z in (F+1.02, F+1.46): _gl_log(mb, Q_, (-1.18, Y+.235, z), (1.18, Y+.235, z+.01), .034, .030, '#BE8456', (6, 4, 3), step=(1.2, 1.2, 1.2))
    for i in range(7): x = -1.02+i*.34; _gl_log(mb, Q_, (x, Y+.235, F+1.03), (x, Y+.235, F+1.46), .020, .020, '#BE8456', (6, 4, 3), ends=(0, 0), wob=.004)
    for x in (-.68, .68): _gl_log(mb, Q_, (x, Y+.12, F+1.405), (x, Y+.32, F+1.43), .022, .020, K_['trim'], (6, 4, 3), ends=(0, 1), wob=0)     # pioli che reggono la scala
    # testata di pietra a destra: muro fino alla curva del tetto, con i due risvolti che chiudono i tronchi
    P_ = S("testata"); top = lambda q: roof(q)-.13; hz = (-.42, .42, F+H+.34, F+H+1.12); Z = [F-.02, F+.30, F+.62, F+.90, F+1.24, F+1.54, F+1.88, F+2.18, F+2.50, hz[2], F+H+.72, hz[3], F+H+1.46, F+H+1.80, F+H+2.12]
    def lim(z):
        q = [y for y in (-Y-.2+(2*Y+.4)*i/60 for i in range(61)) if top(y) > z+.10]; return (q[0], q[-1]) if q else (0, 0)
    q = [lerp(-Y-.10, Y+.10, i/8) for i in range(9)]
    with tint(mb, K_['stone']):
        mb.add([(X+.08, y, F) for y in q]+[(X+.08, y, top(y)) for y in q], [(i, i+1, 10+i, 9+i) for i in range(8)], [uv(PLASTER, .1+.09*(i % 9), .3+.6*(i > 8)) for i in range(18)], [(.30, .25, .22)]*18, smooth=False)
        with put(mb, X+.08, 0, 0, 90): _gl_courses(mb, P_, 0, 0, Z, (.46, .86), .125, lambda x, z: (x, min(z, top(x))), lim, hz)
        for rz, y in ((0, -Y-.10), (180, Y+.10)):
            sg = 1 if rz == 0 else -1; a, b = sorted((sg*(X-.30), sg*(X+.13))); zt = top(sg*y if rz == 0 else y)
            with put(mb, 0, y, 0, rz):
                quad(mb, [(a, 0, F), (b, 0, F), (b, 0, zt), (a, 0, zt)], PLASTER, (.30, .25, .22)); _gl_courses(mb, P_, a-.02, b+.03, [F-.02]+[F+(zt-F)*q for q in (.13, .24, .37, .5, .61, .74, .87, 1.)], (.30, .52), .12)
        quad(mb, [(X-.30, -Y+.04, F), (X-.30, -Y-.12, F), (X-.30, -Y-.12, F+H), (X-.30, -Y+.04, F+H)], PLASTER, (.34, .28, .25)); quad(mb, [(X-.30, Y+.12, F), (X-.30, Y-.04, F), (X-.30, Y-.04, F+H), (X-.30, Y+.12, F+H)], PLASTER, (.34, .28, .25))
    with put(mb, X, 0, 0, 90): _gl_window(mb, S("timpano d"), 0, -.12, F+H+.42, .60, .60, .30, 14, .11)
    with put(mb, X+.225, -.10, F+1.72, 90):                                                        # segone da tronchi appeso a due pioli: lama coi denti e un manico per capo
        k = 14; q = [(-.75+1.5*i/k, -.115+.028*math.sin(math.pi*i/k)*-1) for i in range(k+1)]; T = [(x, 0, z) for x, z in q]+[(x, 0, .05-.02*abs(x)) for x, _ in q]+[(x+.75/k, 0, z-.045) for x, z in q[:-1]]
        with tint(mb, '#8E8B98'): mb.add(T, [(i, i+1, k+2+i, k+1+i) for i in range(k)]+[(i, 2*k+2+i, i+1) for i in range(k)], [uv(PLASTER, .3+.3*(p[0]+.75)/1.5, .5+p[2]) for p in T], [1.05]*(k+1)+[.72]*(k+1)+[1.2]*k, smooth=False)
        for x in (-.72, .72): _gl_log(mb, P_, (x, -.005, -.10), (x, -.005, .20), .020, .018, K_['trim'], (6, 4, 3), ends=(0, 1), wob=0)
        for x in (-.45, .45): _gl_log(mb, P_, (x, .06, -.015), (x, -.05, .0), .018, .016, K_['trim'], (6, 4, 3), ends=(0, 1), wob=0)
    A_ = S("timpano"); m = 16; roof_l = lambda x: max(F+H+.02, roof(-x)-.14)                        # timpano d'assi a sinistra
    with put(mb, -X, 0, 0, -90):
        for i in range(m): a, b = lerp(-Y-.05, Y+.05, i/m), lerp(-Y-.05, Y+.05, (i+1)/m); _gl_board(mb, A_, (a+b)/2, F+H, b-a-.008, .1, .02, .055, 2, '', '', top=(roof_l(a), roof_l(b)), col=A_.choice(('#B0502F', '#9C4229', '#BE5C36')))
        _gl_window(mb, A_, 0, -.05, F+H+.42, .60, .60, .30, 14, .09); _gl_log(mb, A_, (-Y-.2, -.05, F+H+.02), (Y+.2, -.05, F+H+.02), .10, .10, K_['beam'])
    gable_back(mb, -X+.10, F+H-.05, lambda q: roof(q)-.15, -Y, Y, -1)
    px = (-X-.05, -1.75, 0.55, 2.15, X+.05); L_ = S("portico")
    for x in px: _gl_log(mb, L_, (x, yf+.12, F), (x, yf+.12, zE-.27), .172, .138, K_['post'], (12, 8, 4), near, (0, 0), wob=.02)
    for x in px[1:-1]: [_gl_log(mb, L_, (x+sg*.06, yf+.12, zE-.98), (x+sg*.62, yf+.12, zE-.27), .078, .062, K_['post'], (6, 4, 4), near, (0, 0)) for sg in (-1, 1)]
    _gl_log(mb, L_, (-X-.75, yf+.12, zE-.25), (X+.75, yf+.12, zE-.25), .165, .16, K_['beam'], (12, 8, 4), (.8, 1.2, 1.2)); [_gl_log(mb, L_, (sg*(X+.05), yf-.05, zE-.27), (sg*(X+.05), -Y+.1, zE+.18), .10, .10, K_['beam'], ends=(1, 0)) for sg in (-1, 1)]
    for a, b in ((-X-.05, -1.75), (-1.75, .55), (2.15, X+.05)):                                     # parapetto: due correnti fra i pali e un ritto in mezzo
        for h, q in ((.85, .056), (.40, .038)): _gl_log(mb, L_, (a+.1, yf+.12, F+h), (b-.1, yf+.12, F+h+.01), q, q, K_['beam'], (6, 4, 3), near, (0, 0), wob=.012)
        _gl_log(mb, L_, ((a+b)/2, yf+.12, F), ((a+b)/2, yf+.12, F+.94), .056, .050, K_['beam'], (6, 6, 3), ends=(0, 1))
    N_ = S("lanterne"); [_gl_lantern(mb, N_, x, y, zE-.40) for x, y in lp]; E_ = S("erbe"); [_gl_bunch(mb, E_, x, yf+.16, zE-.40) for x in (-3.70, -3.42, -1.18, 2.72, 3.95)]
    with put(mb, -.55, -Y-.46, F+.035):                                                            # panca: mezzo tronco spianato su due ceppi
        O_ = S("panca"); [_gl_log(mb, O_, (sg*.51, 0, 0), (sg*.51, 0, .36), .12, .11, K_['trim'], ends=(0, 0)) for sg in (-1, 1)]
        with put(mb, 0, 0, .34, 0, -90): _gl_board(mb, O_, 0, 0, 1.5, .36, 0, .10, 0, 'lrb', 'b', .02, col='#B8683C')
    C_ = S("legna")
    with put(mb, 3.02, -Y-.22, F+.035):                                                            # catasta a piramide: ogni ceppo poggia su due
        for q in range(4):
            for i in range(6-q): x = (i-(5-q)/2)*.178+C_.uniform(-.006, .006); _gl_log(mb, C_, (x, -.62+C_.uniform(-.04, .04), .087+q*.152), (x, -.02, .087+q*.152), .088*C_.uniform(.93, 1.03), None, '#A8623C', ends=(1, 0), step=(1, 1, 1), wob=0, shell=C.lod == 0 or i in (0, 5-q))   # da lontano dei ceppi interni restano le teste
    for x in (-3.86, X-.25):
        with put(mb, x, -Y-.55, F+.035):
            q, h = .27, .68; n = L3(12, 8, 6); _gl_spin(mb, [(q*.82, 0, .6), (q*1.02, h*.5, 1.), (q*.86, h, 1.05), (q*.74, h, .8), (q*.72, h*.86, .4), (0, h*.87, .3)], W_PAINT[1], n, '#8A4A2A', 3)
            for t in (.18, .80): e = q*lerp(.82 if t < .5 else .86, 1.02, 1-abs(2*t-1))+.012; _gl_spin(mb, [(e, h*t-.03, .8), (e+.004, h*t+.03, .95)], IRON, n, '#A89C94')
    with put(mb, d1, 0, 0), tint(mb, K_['stone']):                                                 # tre gradini di lastre vere, spesse fino a quello sotto
        G_ = S("gradini")
        for i in range(3):
            c = (-.75, -.75+1.5*(.42, .60, .36)[i], .75)
            with put(mb, 0, yf-.08-.32*(i+.5), .18*(3-i)-.24, 0, -90): [_gl_stone(mb, G_, (a+b)/2, 0, b-a, .36, .24, None, True) for a, b in zip(c, c[1:])]
    lamplight(mb, v0, [(x, y+.05, zE-.75) for x, y in lp]+[((a+b)/2, -Y-.35, F+1.4) for a, b, _ in W_]+[(d1, -Y-.5, F+1.5), (d0, -Y-.5, F+1.5)]+[(-(a+b)/2, Y+.4, F+1.4) for a, b in B_], 1.25, .55)
    curved_roof(mb, R, f, 3, .32, moss=1.05); curved_roof(mb, R, g, 2, .32, moss=1.); U_ = S("puntoni")
    for h, k in ((f, 12), (g, 9)):                                                                 # puntoni sotto la gronda, a tutte le distanze
        for i in range(k): u = (i+.5)/k; e = (h(u, 0)-h(u, .1)).normalized(); _gl_log(mb, U_, h(u, .02)-swoop_n(h, u, .02)*.17+e*.05, h(u, .20)-swoop_n(h, u, .20)*.17, .055, .05, K_['beam'], (6, 5, 3), ends=(1, 0), wob=0)
    M_ = S("colmo"); up = Vector((0, 0, 1)); o_, ri = .72, .72
    for sg in (-1, 1):                                                                             # trave di colmo insellata, con corno e dente alle due teste
        q = [f(.5+sg*t*.5, 1)+up*.10 for t in (-.02, .35, .65, .88, 1.)]; e = q[-1]; x = Vector((sg, 0, 0)); _gl_tube(mb, M_, q+[e+x*o_*.45+up*ri*.16, e+x*o_*.85+up*ri*.52, e+x*o_*.92+up*ri*.86, e+x*o_*.62+up*ri], .19, .12, K_['beam']); _gl_tube(mb, M_, [e+x*o_*.50+up*ri*.18, e+x*o_*.98+up*ri*.18, e+x*o_*1.12+up*ri*.40], .12, .07, K_['beam'], (2, 1, 1), (6, 4, 3))
    c = f(.5, 1)+up*.10; _gl_log(mb, M_, c-Vector((.13, 0, 0)), c+Vector((.13, 0, 0)), .225, .225, '#B08A58', step=(1, 1, 1), ends=(0, 0), wob=0); ridge_moss(mb, R, f, g, 2*X+1.8, .7)   # legatura al centro
    for u, sg in ((0, -1), (1, 1)):
        for h, s_ in ((f, -1), (g, 1)):                                                            # travi di bordo col ricciolo scolpito in fondo
            q = [h(u, v)+Vector((sg*.09, 0, .01)) for v in (.97, .66, .34, .10, 0)]; k = .23; c = q[-1]+Vector((0, s_*k*.55, k)); q += [c+(Vector((0, s_, 0))*math.sin(a)-up*math.cos(a))*k*lerp(1., .42, a/5.2) for a in (.4, 1.4, 2.5, 3.7, 5.0)]; _gl_tube(mb, M_, q, .145, .10, K_['beam'])
    _gl_chimney(mb, S("comignolo"), -X+1.0, .75, roof(1.17, .19)-.12, zR+.70)
    V_ = S("verde"); [_gl_fern(mb, V_, x, y) for x, y in ((-X-.5, yf), (X+.55, yf+.1), (-1.2, yf-.35), (3.1, yf-.35), (-X-.5, 1.4))]
    def at(x, y): return Vector((x, yf-.15+max(0, y), F-.055+min(0, y))), Vector((0, -1, .35) if y < 0 else (0, -.3, 1)).normalized()   # muschio sul ciglio del basamento, scende sulle pietre
    for x in (-4.1, -2.9, -1.5, -.35, 2.75, 3.6, 4.35): roof_moss(mb, V_, at, x+V_.uniform(-.15, .15), V_.uniform(-.05, .01), V_.uniform(.18, .38), V_.uniform(.08, .13), .05)
    b = [((-X-.2, -Y-.2, 0), (X+.2, Y+.2, F+H)), ((-X-.3, yf-.12, 0), (X+.3, -Y, F)), ((d1-.8, yf-1.15, -.2), (d1+.8, yf-.1, 0), 0., F)]+[((x-.16, yf-.04, F), (x+.16, yf+.28, zE)) for x in px]+[((a, yf+.06, F), (c, yf+.18, F+.9)) for a, c in ((-X-.05, -1.75), (-1.75, .55), (2.15, X+.05))]
    return mb, b+[((-X-.75, yf-.55, zE-.5), (X+.75, 0, zE), zE-.32, 5.20), ((-X-.75, 0, zE-.5), (X+.75, Y+.65, zE), 5.20, zE)]
def forest_bell_house(R):
    """Casa alta col tetto a campana: base di pietra, piano di assi sporgente, due balconi, colmo e gronde a corna."""
    mb = MB(); X, Y, S = 1.95, 2.5, 2.85; X2, H2 = 2.2, 2.6; Z2 = S+.18; zT = Z2+H2; XE, zE, zR = 3.35, Z2+1.45, Z2+7.9; YF, YB = -Y-.95, Y+.7
    prof = lambda v: (XE*(1-v)**1.0, zE+(zR-zE)*(.20*v+.80*v**1.9))                               # falda concava: quasi piatta in gronda, ripida al colmo
    def ztop(x):
        v = 1-min(1, abs(x)/XE); return prof(v)[1]-.14
    with rough():
        for x, y, rz, w, k in ((-X, -Y, 0, 2*X, 1), (X, -Y, 90, 2*Y, 0), (X, Y, 180, 2*X, 0), (-X, Y, -90, 2*Y, 0)):
            with put(mb, x, y, 0, rz), tint(mb, R.choice(('#A9A6AE', '#A09EA8'))): stone_wall(mb, R, w, S, hole=(w/2-.62, w/2+.62, -1, 2.18) if k else None, row=(.26, .42), wd=(.36, .85), d=.14)
        for sx in (-1, 1):
            for sy in (-1, 1): [chunk(mb, R, (sx*X, sy*Y, z), (.34, .34, .24), False, False) for z in (.1, .55, 1.0, 1.45, 1.9, 2.35)[::L3(1, 2, 3)]]
    with put(mb, 0, -Y-.10, .02): door(mb, R, 1.05, 2.02, arch=True, col=TEAL)
    with put(mb, X+.10, .3, 1.15, 90): win(mb, R, .5, .7, lit=True)
    with tint(mb, CEDAR):                                                                         # travi del piano sporgente
        for y in [lerp(-Y-.1, Y+.1, i/6) for i in range(7)][::L3(1, 1, 3)]: log(mb, R, (-X2-.35, y, S+.05), (X2+.35, y, S+.05), .115, wob=.13)
        for sx in (-1, 1): log(mb, R, (sx*X2, -Y-1.3, S+.22), (sx*X2, Y+.25, S+.22), .13, wob=.12); [log(mb, R, (sx*(X+.1), y, S-.85), (sx*(X2+.25), y, S-.02), .075, wob=.14, seg=2) for y in (-Y+.35, 0, Y-.35)]
        for x in (-1.7, 0, 1.7): log(mb, R, (x, -Y-.12, S-.95) if x else (x, -Y-.1, S+.2), (x, -Y-1.15, S+.08), .085, wob=.14)
    y2 = -Y-.05; w2 = [(-.55, .55, Z2, Z2+2.0), (-1.74, -1.02, Z2+.88, Z2+1.70), (1.02, 1.74, Z2+.88, Z2+1.70), (-.5, .5, zT+.40, zT+1.42)]
    wall_boards(mb, R, -X2, X2, y2, Z2-.1, ztop, gaps=w2); wall_boards(mb, R, -X2, X2, Y+.1, Z2-.1, ztop)
    for sg in (-1, 1):
        with put(mb, sg*X2, 0, 0, 90*sg): wall_boards(mb, R, -Y-.05, Y+.1, 0, Z2-.1, ztop(X2)+.05, gaps=[(-1.5, -.6, Z2+.55, Z2+1.35)]); glow(mb, R, -1.05, -.05, Z2+.60, .78, .68)
    quad(mb, [(-X2, y2+.35, Z2), (X2, y2+.35, Z2), (X2, y2+.35, zT), (.9, y2+.35, zT+1.9), (-.9, y2+.35, zT+1.9), (-X2, y2+.35, zT)], PLASTER, (.16, .10, .07), [(.3+.05*i, .4) for i in range(6)])
    with put(mb, 0, y2-.05, Z2+.02): door(mb, R, .92, 1.9, arch=False, col='#9A6440', stones=False, step=False)
    for x in (-1.38, 1.38): glow(mb, R, x, y2-.05, Z2+.9, .76, .78)
    glow(mb, R, 0, y2-.05, zT+.45, .84, .9, False)
    with tint(mb, '#7E4C36'):                                                                     # ossatura a vista
        for x in (-X2, -.68, .68, X2): log(mb, R, (x, y2-.06, Z2-.1), (x, y2-.06, ztop(x)-.02), .095, wob=.14)
        log(mb, R, (-X2-.12, y2-.07, zT+.12), (X2+.12, y2-.07, zT+.12), .11, wob=.12) if ztop(X2) > zT else log(mb, R, (-1.7, y2-.07, zT+.12), (1.7, y2-.07, zT+.12), .11, wob=.12)
        for sg in (-1, 1): log(mb, R, (sg*X2, y2-.06, Z2+.1), (sg*1.0, y2-.05, Z2+.75), .06, wob=.14, seg=2)
    deck(mb, R, -X2-.1, X2+.1, -Y-1.2, -Y, Z2, 'x'); yr = -Y-1.12                                  # balcone grande
    rail(mb, R, (-X2, yr, Z2), (X2, yr, Z2), .92); [rail(mb, R, (sg*X2, yr, Z2), (sg*X2, -Y-.1, Z2), .92) for sg in (-1, 1)]
    zb = zT+.32; deck(mb, R, -.95, .95, -Y-.80, -Y, zb, 'x'); rail(mb, R, (-.9, -Y-.74, zb), (.9, -Y-.74, zb), .8); [rail(mb, R, (sg*.9, -Y-.74, zb), (sg*.9, -Y-.1, zb), .8) for sg in (-1, 1)]
    with tint(mb, CEDAR): [log(mb, R, (sg*.75, -Y-.08, zb-.75), (sg*.75, -Y-.74, zb-.10), .07, wob=.14, seg=2) for sg in (-1, 1)]
    for sg in (-1, 1):                                                                            # falde
        f = lambda u, v, sg=sg: Vector((sg*prof(v)[0], lerp(YB, YF, u) if sg < 0 else lerp(YF, YB, u), prof(v)[1]-.10*math.sin(math.pi*u)*(v)))
        plank_roof(mb, R, f, YB-YF, 7, .34, 1.7, over=.06)
        for y in (YF-.04, YB+.04):                                                                # tavole di bordo sagomate
            P_ = [Vector((sg*prof(v)[0], y, prof(v)[1]+.02)) for v in (i/8 for i in range(9))]
            with tint(mb, '#8A5238'):
                for a, b in zip(P_, P_[1:]): lay(mb, R, a-(b-a)*.02, b+(b-a)*.02, .13, .30, Vector((0, 1, 0)), .02)
            e = P_[0]; root(mb, R, [e+Vector((-sg*.15, 0, .02)), e+Vector((sg*.22, 0, -.02)), e+Vector((sg*.48, 0, .14)), e+Vector((sg*.55, 0, .40)), e+Vector((sg*.38, 0, .52))], .15, .07, '#9A5A3C', .15)
    with tint(mb, '#8A5238'): log(mb, R, (0, YF-.1, zR+.02), (0, YB+.1, zR+.02), .16, wob=.1)
    for y, d in ((YF-.05, -1), (YB+.05, 1)): root(mb, R, [Vector((0, y-d*.3, zR)), Vector((0, y+d*.15, zR+.10)), Vector((0, y+d*.42, zR+.42)), Vector((0, y+d*.40, zR+.86)), Vector((0, y+d*.18, zR+1.10))], .19, .075, '#9A5A3C', .15)
    if C.lod < 2:
        lantern(mb, R, -.95, -Y-.42, 2.10); lantern(mb, R, .95, -Y-.42, 2.10); [herbs(mb, R, x, Z2+2.05, y=y2-.16) for x in (-.95, .95)]
        with put(mb, 1.7, -Y-.6, Z2): barrel(mb, R, .24, .55)
        with put(mb, -1.75, -Y-.55, Z2), tint(mb, '#A2673F'): plank(mb, R, (0, 0, .42), (.9, .32, .06)); [plank(mb, R, (sg*.35, 0, .2), (.07, .28, .4), long=2) for sg in (-1, 1)]
        ivy = lambda t: Vector((X+.18, lerp(-2.2, 2.2, (t*11) % 1), lerp(.1, 1.9, t))); moss_run(mb, R, ivy, 22, (.06, .15))
    with put(mb, -1.45, -Y-.15, 0): merge(mb, woodpile(R, 1.05, 6), 0, 0, 0)
    with put(mb, 1.55, -Y-.5, 0): barrel(mb, R, .31, .8)
    moss_run(mb, R, lambda t: Vector((lerp(-X, X, t), -Y-.2, .06)), 12, (.08, .18))
    for x, y in ((-X-.45, -Y-.2), (X+.45, -Y), (X+.45, 1.6), (-X-.45, .8), (-X-.4, Y+.2), (X+.3, Y+.3)): fern(mb, R, x, y, 0, .6)
    for x, y, s_ in ((-X-.75, -1.7, 1.5), (-X-1.0, .1, 2.0), (-X-.8, 1.9, 1.8), (-1.2, Y+.75, 1.9), (.9, Y+.8, 1.7), (X+.8, 2.0, 1.9), (X+1.0, .2, 1.7), (X+.75, -1.6, 1.3)):  # sperone di roccia a cui la casa e' appoggiata
        with tint(mb, R.choice(('#8E8A92', '#7F7C88', '#9A948F'))): [chunk(mb, R, (x+R.gauss(0, .15), y+R.gauss(0, .15), s_*q), (s_*(1.05-.35*q), s_*(1.15-.3*q), s_*.9), True, C.lod == 0) for q in (.12, .55)]
        moss_run(mb, R, lambda t, x=x, y=y, s_=s_: polar(.42*s_, 360*t, s_*.80)+Vector((x, y, 0)), 5, (.14, .30)); fern(mb, R, x+R.gauss(0, .2), y+R.gauss(0, .2), s_*.95, .45)
    P2 = lambda v: prof(v)[1]
    return mb, [((-X-1.5, -2.2, 0), (-X, Y+1.2, 1.7)), ((X, -2.1, 0), (X+1.5, Y+1.2, 1.6)), ((-X, Y, 0), (X, Y+1.4, 1.7)), ((-X-.15, -Y-.15, 0), (X+.15, Y+.15, S)), ((-X2-.1, -Y-.1, S), (X2+.1, Y+.15, zE+.4)), ((-X2-.1, -Y-1.2, S), (X2+.1, -Y, Z2)), ((-X2, yr-.06, Z2), (X2, yr+.06, Z2+.95)), ((-.95, -Y-.8, zb-.2), (.95, -Y, zb))]+[((sg*XE*(1-b) if sg > 0 else -XE*(1-a), YF, min(P2(a), P2(b))-.5), (sg*XE*(1-a) if sg > 0 else -XE*(1-b), YB, 0), P2(b) if sg > 0 else P2(a), P2(a) if sg > 0 else P2(b), 'x') for sg in (-1, 1) for a, b in ((0, .35), (.35, .65), (.65, 1.))]
def forest_ring_house(R):
    """Casa tonda appesa al fianco di un tronco: casa al centro del modulo, asse del tronco (raggio 3,5 m) in +Y a 5,7 m, quota 0 = piano della balconata."""
    mb = MB(); r, rd, H, T = 2.15, 3.35, 2.1, 5.7; inT = lambda p, m=0.: math.hypot(p.x, p.y-T) < 3.45+m
    n = L3(68, 38, 18)
    for i in range(n):                                                                            # balconata tagliata sul tronco
        a = 360*(i+.5)/n; q = rd
        while inT(polar(q, a)) and q > r: q -= .05
        if q-r > .12: ring_deck(mb, R, r-.12, q, 360*i/n, 360*(i+1)/n, 0, 9)
    with tint(mb, CEDAR):
        for a in range(0, 360, 24):
            p = polar(rd+.12, a)
            if not inT(p): log(mb, R, polar(.4, a, -.18), p+Vector((0, 0, -.17)), .11, .095, wob=.14)
        for x in (-2.5, -1.25, 0, 1.25, 2.5):                                                     # puntoni che scaricano sul tronco
            t = T-math.sqrt(3.45**2-(x*.62)**2)+.12; e = Vector((x, -math.sqrt(max(.1, (rd-.25)**2-x*x))*.82, -.28)); log(mb, R, (x*.62, t, -3.3+.18*abs(x)), e, .16, .125, wob=.16); log(mb, R, (x*.62, t, -1.75+.1*abs(x)), (x*.85, e.y*.15+.3, -.28), .11, wob=.15) if C.lod < 2 else None
        for y in (-1.1, .9): log(mb, R, (-3.05, y, -.33), (3.05, y, -.33), .13, wob=.12)
    if C.lod < 2: m = L3(22, 12, 0); [cord(mb, [Vector((math.cos(a)*3.56, T+math.sin(a)*3.56, z+.05*math.sin(i*1.3))) for i, a in enumerate(math.radians(lerp(195, 345, i/m)) for i in range(m+1))], .05) for z in (-3.05, -2.93, -2.81)]
    for z, fl in ((.01, 0), (-.09, 1)):                                                           # solaio sotto la casa
        k = L3(24, 16, 10); c = [polar(r-.05, 360*i/k, z) for i in range(k)]
        with tint(mb, DECK_): mb.add(c, [tuple(range(k))[::-1] if fl else tuple(range(k))], [uv(W_NAT[2], .5+p.x/2.6*.5, .5+p.y/2.6*.5) for p in c], [.55]*k, smooth=False)
    da, dw = 270, 27; W_ = [(205, 17), (335, 17), (150, 13), (30, 13)]                             # porta e finestre: angolo e mezza apertura
    n = L3(46, 28, 16); hit = lambda a, c, h: abs((a-c+180) % 360-180) < h
    for i in range(n):
        a = 360*(i+.5)/n; W = 2*math.pi*r/n; Z = [0]
        if hit(a, da, dw/2+1): Z += [0, 1.98]
        for c, h in W_:
            if hit(a, c, h): Z += [.78, 1.66]
        Z.append(H)
        with on_drum(mb, r, a), tint(mb, R.choice(('#B4875A', '#A47A50', '#C2966A', '#9C7048'))): [plank(mb, R, (0, 0, (p+q)/2), (W*.97, .06, q-p), long=2, bev=.01) for p, q in zip(Z[::2], Z[1::2]) if q-p > .05]
    with tint(mb, '#3A2820'): sheet(mb, lambda u, v: polar(r-.42, 360*u, H*v), L3(24, 16, 10), 1, PLASTER, .5)
    with on_drum(mb, r+.10, da, .02): door(mb, R, .92, 1.9, arch=False, col=TEAL, stones=False, step=False)
    for c, h in W_:
        w = 2*r*math.sin(math.radians(h))
        with on_drum(mb, r+.06, c, .82): glow(mb, R, 0, 0, 0, w-.10, .80)
    with tint(mb, '#7E4C36'):
        for a in (da-17, da+17, 180, 228, 312, 0, 52, 128, 90): 
            with on_drum(mb, r+.06, a): log(mb, R, (0, 0, 0), (0, 0, H+.05), .085, wob=.14)
        for z in (.10, H-.02):
            k = L3(18, 12, 8); [log(mb, R, polar(r+.05, 360*i/k, z), polar(r+.05, 360*(i+1)/k, z), .06, wob=.1, seg=1, ends=(0, 0)) for i in range(k) if z > 1 or not hit(360*(i+.5)/k, da, 22)]
    R0, zT = 3.05, H+2.75; pr = lambda v: (R0*(1-v)**1.08+.05, H-.42+(zT-H+.42)*(v*.80+.20*v*v))   # tetto a cono, un poco svasato in gronda
    K = L3(6, 5, 3)
    for flip, o_ in ((False, 0), (True, -.08)): sheet(mb, lambda u, v, o_=o_: polar(pr(v)[0]-.03, 360*u, pr(v)[1]+o_-.03), L3(30, 18, 10), L3(6, 4, 3), W_NAT[1], .45, lambda u, v: (tri_wave(u*6), v), flip=flip)
    for k in range(K):
        v0, v1 = max(0, k/K-.035), min(.985, (k+1)/K); m = max(6, round(2*math.pi*pr(v0)[0]/L3(.34, .55, 1.0)))
        for i in range(m):
            a = 360*(i+.5*(k % 2))/m+R.uniform(-1, 1); p, q = polar(pr(v0)[0]+.06, a, pr(v0)[1]+.05+R.uniform(0, .03)), polar(pr(v1)[0]+.01, a, pr(v1)[1]+.02); w0, w1 = 2*math.pi*pr(v0)[0]/m, max(.035, 2*math.pi*pr(v1)[0]/m); t = Vector((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0)); nn = t.cross(q-p).normalized(); nn = nn if nn.z > 0 else -nn; p = p-(q-p).normalized()*R.uniform(0, .10); T4 = [p-t*w0*.485, p+t*w0*.485, q+t*w1*.485, q-t*w1*.485]; B4 = [c-nn*.06 for c in T4]; rg = R.choice(W_PAINT); u0, vv = R.uniform(0, .5), R.uniform(0, .5); sh = R.uniform(.74, 1.08)
            with tint(mb, R.choice(('#746A48', '#665C42', '#80754E', '#5C5A40'))): mb.add(T4+B4, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)], [uv(rg, u0+(j in (2, 3, 6, 7))*.4, vv+(j in (1, 2, 5, 6))*.4) for j in range(8)], [sh*.86, sh*.86, sh, sh]+[sh*.5]*4, smooth=False)
    moss_mat(mb, R, lambda u, v: polar(pr(v)[0], 90+360*u, pr(v)[1]), 1.15, .30, .40, .10, 2*math.pi*pr(.3)[0])   # la cucitura cade verso il tronco
    with tint(mb, '#8A5238'): log(mb, R, (0, 0, zT-.35), (.02, 0, zT+.55), .11, .05, wob=.14)
    wrap(mb, 0, 0, zT+.05, .10, 3)
    A = [a for a in range(-168, 170, 14)]; seg = [None if inT(polar(rd, a), .05) else a for a in A]; seg = [None if a is not None and (abs(a) < 13 or abs(a) > 167) else a for a in seg]   # varchi a +X e -X
    ring_rail(mb, R, rd-.10, seg)
    for a in (15, -14, 166, -166):
        p = polar(rd-.10, a)
        if not inT(p): log(mb, R, p-Vector((0, 0, .35)), p+Vector((0, 0, 1.5)), .11, .09, wob=.15); wrap(mb, p.x, p.y, .98, .12, 3)
    if C.lod < 2:
        with on_drum(mb, r+.42, da+22, 0): lantern(mb, R, 0, 0, 1.92)
        with on_drum(mb, r+.42, da-22, 0): lantern(mb, R, 0, 0, 1.92)
        p = polar(2.68, 300)
        with put(mb, p.x, p.y, 0): barrel(mb, R, .24, .6)
        p = polar(2.6, 236); merge(mb, basket(R, .24, .22), p.x, p.y, 0); [herbs(mb, R, x, H-.30, y=-math.sqrt((r+.16)**2-x*x)) for x in (-1.05, 1.1)]
    moss_run(mb, R, lambda t: polar(rd-.02, 180+180*t, .0), 16, (.07, .16))
    k = 14; rot = [((r-.15, -.52, 0), (r+.12, .52, H), 'rot', 360*i/k) for i in range(k)]
    return mb, rot+[((0, -.80, -.3), (rd, .80, 0), 'rot', 360*i/14) for i in range(14)]+[((rd-.16, -.42, 0), (rd-.04, .42, .98), 'rot', a+7) for a, b in zip(seg, seg[1:]) if a is not None and b is not None]
_CH_PIETRE = ('#A0928A', '#8E8078', '#AE9E92', '#84766E', '#9C9088', '#A39480')
def _ch_stones(mb, key, x0, x1, z0, z1, hole=None, d=.15, row=(.30, .46), wd=(.36, .74), skip=None, lap=.10):
    """Muro di pietre di fiume a corsi ondulati (piano XZ, sporgono verso -Y): tonde, tutte diverse, le stesse nei tre livelli; dietro la malta scura.
    hole = (xa, xb, za, zb): le pietre si stringono contro gli stipiti. skip(x, z) = pietra coperta da altro, non si costruisce."""
    S = _ts_S(key, 'pietre'); Z = [z0]; o = getattr(mb, 't', None); mb.t = None
    while Z[-1] < z1-.05: h = S.uniform(*row); Z.append(z1 if z1-Z[-1]-h < .20 else Z[-1]+h)
    wv = [(0, 0) if j in (0, len(Z)-1) else (S.uniform(-.045, .045), S.uniform(0, 6)) for j in range(len(Z))]; zz = lambda j, x: Z[j]+wv[j][0]*math.sin(x*2.1+wv[j][1])+.02*math.sin(x*5+wv[j][1]*2)*(wv[j][0] != 0)
    m_ = hx('#5E4C44')
    for a, b, c, e in ([(x0, x1, z0, z1)] if not hole else [(x0, hole[0], z0, z1), (hole[1], x1, z0, z1), (hole[0], hole[1], hole[3], z1)]): mb.t = m_; quad(mb, [(a, -.035, c), (b, -.035, c), (b, -.035, e), (a, -.035, e)], PLASTER, .8)
    mb.t = None
    for j in range(len(Z)-1):
        for a, b in ([(x0-lap, x1+lap)] if not hole or Z[j] > hole[3]-.12 else [(x0-lap, hole[0]), (hole[1], x1+lap)]):
            X_ = [a]
            while X_[-1] < b-.05: w = S.uniform(*wd); X_.append(b if b-X_[-1]-w < .24 else X_[-1]+w)
            for i in range(len(X_)-1):
                c_, sq, ph, e, r, k0, fl, tl, br = S.choice(_CH_PIETRE), S.uniform(3.2, 7.), S.uniform(0, 1), S.uniform(.86, 1.10), S.choice(S_PAINT), S.uniform(.80, 1.18), S.uniform(-.05, .05), S.uniform(-.10, .10), S.random()
                xa, xb = X_[i], X_[i+1]; xm, zm = (xa+xb)/2, (Z[j]+Z[j+1])/2; J = [S.uniform(.90, 1.05) for _ in range(12)]
                if skip and skip(xm, zm): continue
                za, zb = zz(j, xm), zz(j+1, xm); w, h, zm = (xb-xa)/2-.002, (zb-za)/2-.001, (za+zb)/2; n = L3(12, 8, 6); c0 = hx(c_); gr = max(0, min(.55, (.75-zm)*.45+(br < .16)*.35)); c0 = tuple(lerp(p, q, gr) for p, q in zip(c0, hx('#7C8A54')))   # muschio vicino a terra e su qualche pietra
                out = []
                for q in range(n):
                    t = 2*math.pi*(q+(.5 if n == 8 else 0)+ph*.4)/n; c, s = math.cos(t), math.sin(t); k = (abs(c)**sq+abs(s)**sq)**(-1/sq)*(J[q*12//n]); out.append((w*k*c, h*k*s))
                vs, us, cs = [], [], []
                for s_, dy, sh in (((1.0, .02, .40), (.97, .66, .80), (.80, .97, 1.02)) if C.lod == 0 else ((1.0, .10, .55), (.84, .92, 1.02)) if C.lod == 1 else ((.97, .80, .93),)):
                    for x, z in out:
                        lx = xm+x*s_; vs.append((lx, -(d*k0*dy)*(1+tl*z/h)-.012*n3((lx*3, zm+z, 1), 1.)*(dy > .3), zm+z*s_+fl*x*s_)); lt = 1+.16*max(-1, min(1, z/h)); cs.append(tuple(e*sh*lt*q_ for q_ in c0)); us.append(uv(r, .5+.42*x*s_/max(w, h), .5+.42*z*s_/max(w, h)))
                N = len(vs)//n; F = [(p*n+q, p*n+(q+1) % n, (p+1)*n+(q+1) % n, (p+1)*n+q) for p in range(N-1) for q in range(n)]
                if C.lod == 0: vs.append((xm, -d*k0*1.04, zm)); cs.append(tuple(e*1.10*q for q in c0)); us.append(uv(r, .5, .5)); F += [((N-1)*n+q, (N-1)*n+(q+1) % n, N*n) for q in range(n)]
                else: F.append(tuple(range((N-1)*n, N*n)))
                mb.add(vs, F, us, cs)
    mb.t = o
def _ch_rocks(mb, L):
    """Rupe: lastroni verticali spaccati, con gli stessi sette spigoli in tutti i livelli; da vicino si aggiungono crepe e scheggiature. L = (x, y, larghezza, spessore, altezza)."""
    for i, (x, y, a, b, h) in enumerate(L):
        S = _ts_S('rupe', i); r = S.choice(S_PAINT); c_ = hx(S.choice(('#A8957F', '#9A8873', '#B09D88', '#A0907C'))); ph, sq, sd = S.uniform(0, 6.28), S.uniform(4., 7.), S.uniform(0, 90); A = [(6.283*k/7+S.uniform(-.25, .25)+ph, S.uniform(.90, 1.08)) for k in range(7)]; tl = [S.uniform(-.16, .16) for _ in range(2)]; st = [(S.uniform(-.09, .09), S.uniform(-.10, .10)) for _ in range(6)]; lx, ly = S.uniform(-.06, .06), S.uniform(.02, .10)
        T_ = L3((-.08, .22, .45, .68, .90, 1.), (-.08, .55, .90, 1.), (-.08, 1.)); P_ = []
        for t in T_:
            g = lerp(1.04, .92, max(0, t))*(.80 if t == 1 and C.lod < 2 else 1); W_ = []
            for w, k in A: c, s = math.cos(w), math.sin(w); q = k*(abs(c)**sq+abs(s)**sq)**(-1/sq)*g; W_.append((c*q*a/2+st[T_.index(t)*5//(len(T_)-1)][0]*(0 < t < 1), s*q*b/2+st[T_.index(t)*5//(len(T_)-1)][1]*(0 < t < 1)))
            if C.lod == 0: W_ = [p for k in range(7) for u, v in ((W_[k], W_[(k+1) % 7]),) for p in (u, (lerp(u[0], v[0], .52)*(.93+.05*math.sin(k*3+t*4)), lerp(u[1], v[1], .52)*(.93+.05*math.sin(k*3+t*4))))]
            P_.append([Vector((x+px+lx*h*t+(.05*n3((px*2, py*2, t*3+sd), 1.) if C.lod == 0 else 0), y+py+ly*h*t, max(-.3, h*t+(t > .8)*(tl[0]*px+tl[1]*py)))) for px, py in W_])
        n = len(P_[0]); U_ = [0.]; [U_.append(U_[-1]+(P_[0][(k+1) % n]-P_[0][k]).length/2.3) for k in range(n)]; F = [[P_[j][k], P_[j][(k+1) % n], P_[j+1][(k+1) % n], P_[j+1][k]] for j in range(len(T_)-1) for k in range(n)]+[P_[-1]]
        for i_, f in enumerate(F):                                                                # trama continua attorno al lastrone, in metri
            N = (f[1]-f[0]).cross(f[2]-f[0]).normalized(); k = i_ % n; Q_ = [(tri_wave(sd+U_[k+z_]), p.z/4.3) for p, z_ in zip(f, (0, 1, 1, 0))] if len(f) == 4 else [(.5+(p.x-x)/2.3, .5+(p.y-y)/2.3) for p in f]
            e = .94+.10*N.z+.09*n3((N.x*2, N.y*2, sd), 1.); mb.add(f, [tuple(range(len(f)))], [uv(r, .06+.88*u, .06+.88*v) for u, v in Q_], [tuple(e*lerp(.62, 1.05, min(1, max(0, p.z/1.6)))*z_*w_ for z_, w_ in zip(c_, weather(p))) for p in f], smooth=False)
def forest_cliff_house(R):
    """Dispensa di pietra e legno addossata alla roccia: una sola falda di assi larghe col muschio, muri di pietre tonde, porta verde acqua, legnaia coperta. La parete di roccia sta in +Y."""
    mb = MB(); X, Y, H = 2.5, 1.5, 2.45; zB = 3.95; dx = .75
    f_ = swoop(3.76, -Y-1.2, 2.34, Y+.45, zB, 1.28, .07, .20, .10, .09); f = lambda u, v: f_(u, v)+Vector((-.525, 0, 0)); roof = lambda q: f(.5, (q+Y+1.2)/(2*Y+1.65)).z
    with put(mb, -X, -Y): _ch_stones(mb, 'fronte', 0, 2*X, -.10, H, (X+dx-.60, X+dx+.60, -1, 2.12))
    with put(mb, X, -Y, 0, 90): _ch_stones(mb, 'destra', 0, 2*Y, -.10, H, lap=.02)
    with put(mb, -X, Y, 0, -90): _ch_stones(mb, 'sinistra', 0, 2*Y, -.10, H, lap=.02, skip=lambda x, z: z < 1.0 and .1 < x < 2.2)
    for sg in (-1, 1):                                                                            # fianchi sopra la pietra
        with put(mb, sg*X, 0, 0, 90*sg): _ts_wall(mb, ('fianco', sg), -Y, Y, 0, H-.05, lambda x, sg=sg: max(H+.02, roof(x*sg)-.12))
        for k in ((-1, 1) if C.lod < 2 else (sg,)): gable_back(mb, sg*X-k*.004, H-.05, lambda q: roof(q)-.13, -Y, Y, k)
    quad(mb, [(X, Y, -.3), (-X, Y, -.3), (-X, Y, roof(Y)-.13), (X, Y, roof(Y)-.13)], PLASTER, (.20, .16, .14))   # fondo chiuso contro la roccia
    _ts_wall(mb, 'sopra', -X, X, -Y-.02, H-.05, roof(-Y)-.10, w=.72)
    with put(mb, dx, -Y-.14, .02): teal_door(mb, _ts_S('porta'), 1.02, 1.98)
    with put(mb, -.80, -Y-.16, 1.08):
        _ts_win(mb, 'finestra', .62, .66)
        for sg in (-1, 1):
            with put(mb, sg*.365, -.09, -.01, -sg*14): teal_leaf(mb, _ts_S('anta', sg), 0 if sg > 0 else -.32, .32, .71, -sg)
    for sg in (-1, 1): _ts_beam(mb, ('stipite', sg), (dx+sg*.64, -Y-.17, 0), (dx+sg*.64, -Y-.17, 2.08), .20, .24, ends=(0, 0))   # cornice rossa della porta con l'architrave curvo
    _ts_beam(mb, 'architrave', (dx-.92, -Y-.20, 2.13), (dx+.92, -Y-.20, 2.13), .28, .22, arch=.075)
    for i, x in enumerate((-X-1.25, -X+.05, X+.1)): _ts_beam(mb, ('palo', i), (x, -Y-.72, -.4), (x, -Y-.72, H-.46), .26, ends=(0, 0))
    _ts_beam(mb, 'gronda', (-X-1.6, -Y-.72, H-.34), (X+.5, -Y-.72, H-.34), .25, .27, bow=.004)
    for x in (-X-1.25, X+.1): _ts_beam(mb, ('puntone', x), (x, -Y-.95, roof(-Y-.95)-.26), (x, Y+.1, roof(Y+.1)-.28), .17, .19, _TS_DARK, (1, 0))
    _ts_beam(mb, 'dietro', (-X-1.25, Y, -.3), (-X-1.25, Y, roof(Y)-.36), .22, ends=(0, 0))
    for i, (x, sg) in enumerate(((-X+.05, -1), (-X+.05, 1), (-X-1.25, 1), (X+.1, -1))): _ts_beam(mb, ('saetta', i), (x+sg*.09, -Y-.72, 1.50), (x+sg*.66, -Y-.72, H-.44), .12, .14, ends=(0, 0), arch=-.03)
    _ch_rocks(mb, ((-3.55, 2.34, 1.35, 1.25, 3.70), (-2.55, 2.46, 1.25, 1.10, 3.92), (-1.45, 2.50, 1.30, 1.05, 3.90), (-.30, 2.50, 1.30, 1.05, 3.94), (.85, 2.50, 1.30, 1.05, 3.88), (1.90, 2.48, 1.20, 1.10, 3.94), (2.80, 2.34, 1.05, 1.25, 3.66)))
    with put(mb, 0, -.98, 0): _ts_billets(mb, 'legnaia', -X-1.12, -X-.17, 0, 1.12, .60, .088)      # legnaia: una catasta bassa davanti e una piu' alta dietro
    with put(mb, 0, -.34, 0): _ts_billets(mb, 'legnaia2', -X-1.12, -X-.17, 0, 1.78, 1.45, .092, 1.0)
    for x, y, h in ((-1.52, -Y-.55, .80), (-1.02, -Y-.60, .62), (2.02, -Y-.50, .80)):
        with put(mb, x, y, 0): barrel(mb, R, .22+h*.11, h)
    with put(mb, 1.95, -Y-1.25, 0, 14):                                                           # cassa piena di ciocchi spaccati
        if C.lod < 2: crate(mb, _ts_S('cassa'), .58, .42)
        else:
            with tint(mb, '#9A5E3A'): [quad(mb, [(.29*c-.29*s, .29*s+.29*c, 0), (.29*c+.29*s, .29*s-.29*c, 0), (.29*c+.29*s, .29*s-.29*c, .41), (.29*c-.29*s, .29*s+.29*c, .41)][::-1], W_PAINT[0], .85) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))]; quad(mb, [(-.28, -.28, .26), (.28, -.28, .26), (.28, .28, .26), (-.28, .28, .26)], PLASTER, .3)
        with put(mb, 0, -.24, .20): _ts_billets(mb, 'cassa', -.25, .25, 0, .38, .46, .072, .13)
    lp = ((-.72, -Y-.72), (dx+.98, -Y-.72)); [porch_lantern(mb, _ts_S('lume', x), x, y, H-.47, .14, 1.05) for x, y in lp]
    for i, (x, L) in enumerate(((-.16, 1.75), (.02, 1.45))): _ts_board(mb, ('tavola', i), (x, -Y-.36, L/2+.02), (.13, .035, L), Matrix.Rotation(-.12, 4, 'X'), 2, '#B87444')
    lamplight(mb, 0, [(x, y+.15, H-.85) for x, y in lp]+[(-.8, -Y-.4, 1.4)], 1.25, .62)
    for i, x in enumerate((-2.12, -1.80, -.22, .08)): _ts_herb(mb, ('disp', i), x, -Y-.72, H-.52, .44, ('#738F46', '#5F7E44', '#8A8E48')[i % 3])
    curved_roof(mb, R, f, 2, .38, first=1.05, moss=1.1, rafters=9)
    _ts_moss(mb, 'falda', f, ((.04, 1.3, .22, .9, .07), (.03, 3.2, .20, .8, .07), (.30, 2.4, .20, .75, .07), (.52, 1.5, .22, .50, .06), (.72, 2.9, .24, .85, .07), (.20, 4.3, .65, .28, .10), (.45, 4.4, .75, .30, .11), (.68, 4.35, .70, .32, .10), (.90, 4.4, .55, .26, .10)))
    horn_ridge(mb, _ts_S('colmo2'), f, .30, .34, .13, '#A8683F')
    for i, (u, sg) in enumerate(((0, -1), (1, 1))): scroll_beam(mb, _ts_S('cimasa2', i), [f(u, v)+Vector((sg*.09, 0, .01)) for v in (1, .75, .5, .25, .08, 0)], (0, -1, 0), .13, .16, '#A8683F')
    at = lambda x, y: (Vector((x, Y+.98+y, 4.0-.25*max(0, abs(x+.45)-2.6)-.35*max(0, abs(y)-.25))), Vector((0, -.1, 1)).normalized())   # ciglio della rupe: muschio a cavallo tra roccia e colmo
    for i, (x, a) in enumerate(((-3.3, .60), (-2.2, .75), (-1.0, .70), (.2, .80), (1.4, .70), (2.5, .55))): roof_moss(mb, _ts_S('ciglio', i), at, x, 0, a, .42, .16)
    _ts_stump(mb, 'ceppo2', -X-.55, -Y-1.55, .29, .54)
    with put(mb, -X-.53, -Y-1.55, .58, 160, 0, 118): _ts_axe(mb, 'ceppo2', .75)
    return mb, [((-X-.15, -Y-.15, 0), (X+.15, Y+.3, H)), ((-X-1.25, -.95, 0), (-X-.1, Y+.3, 1.9)), ((-X-1.65, Y+.3, 0), (X+.8, Y+1.2, 3.9)), ((-X-1.65, -Y-1.2, H-.6), (X+.6, Y+.45, H-.1), H-.3, 3.85)]+[((x-.14, -Y-.86, 0), (x+.14, -Y-.58, H-.3)) for x in (-X-1.25, -X+.05, X+.1)]+[((-1.85, -Y-.9, 0), (-.7, -Y-.2, .75)), ((1.65, -Y-1.55, 0), (2.3, -Y-.2, .75))]
CEDAR_DEEP = {"forest_log_bridge": forest_log_bridge, "forest_rope_bridge_18": forest_rope_bridge(18., 1.4, 1.), "forest_root_stairs": forest_root_stairs, "forest_log_slide": forest_log_slide, "forest_trunk_ring": forest_trunk_ring, "forest_spiral_stair": forest_spiral_stair,
              "forest_tool_shed": forest_tool_shed, "forest_crane": forest_crane, "forest_saw_trestle": forest_saw_trestle, "forest_log_pile": forest_log_pile, "forest_log_giant": forest_log_giant, "forest_stump_axe": forest_stump_axe, "forest_fire_ring": forest_fire_ring,
              "forest_ring_house": forest_ring_house, "forest_bell_house": forest_bell_house, "forest_gallery_house": forest_gallery_house, "forest_cliff_house": forest_cliff_house}
