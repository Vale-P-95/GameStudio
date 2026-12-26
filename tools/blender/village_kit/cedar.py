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
    vs, cs, us, c = [], [], [], hx(col); o = getattr(mb, 't', None); mb.t = None; s_ = None
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_); rr = lerp(r0, r1, (i/m)**.8)*(1+.22*n3((i*.55, sd, 1), 1.))
        for k in range(n+1): a = 2*math.pi*(k % n)/n; g = 1+.16*math.sin(3*a+i*.4+sd); vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr*g); cs.append(tuple(max(.05, (.62+.40*(g-.84)/.32))*z for z in c)); us.append(uv(CLEAN, tri_wave(i*.12), .1+.8*k/n))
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
def forest_log_slide(R):
    """Scivolo in un mezzo tronco scavato: dislivello 6 m, lungo 12 m, canale largo 1,3 m."""
    mb = MB(); H, L, ri, ro = 6., 12., .66, .84; k = lambda y: (lambda t: .22+(H-.22)*(t**1.55*.62+t*.38))(max(0, y/L)); m = L3(34, 16, 8); q = L3(18, 10, 6); a0, a1 = math.radians(188), math.radians(352); bk, ct = hx('#7E4A32'), hx('#A8744A'); mb.t = None
    def ring(r, A, wob):
        out = []
        for j in range(m+1):
            y = -.35+(L+.35)*j/m; d = Vector((0, .2, k(y+.1)-k(y-.1))).normalized(); up = Vector((0, -d.z, d.y)); c = Vector((.10*math.sin(y*.6), y, k(y)))+up*ri; out.append([c+Vector((1, 0, 0))*math.cos(a)*r*(1+wob*n3((a*3, y*1.2, 7), 1.4))+up*math.sin(a)*r*(1+wob*n3((a*3, y*1.2, 7), 1.4)) for a in A])
        return out
    A = [lerp(a0, a1, i/q) for i in range(q+1)]; I, O = ring(ri, A, .012), ring(ro, A, .07); w = q+1
    for G, cl, fl, r_ in ((I, ct, 0, CLEAN), (O, bk, 1, CLEAN)):
        vs = [p for g in G for p in g]; F = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(q)]; F = [f[::-1] for f in F] if fl else F
        cs = [tuple(z*((.70+.42*abs(math.sin(i*2.1))) if fl else (1.06-.46*abs(2*i/q-1)**2-.20*(i % 3 == 1))*(.86+.34*n3((i*1.1, j*.16, 4), 1.)+(.30 if abs(2*i/q-1) < .22 and not fl else 0)*(.6+.8*n3((i, j*.3, 8), 1.)))) for z in cl) for j in range(m+1) for i in range(w)]; mb.add(vs, F, [uv(r_, tri_wave(j*L/m/2.2), tri_wave(i/q*1.6)) for j in range(m+1) for i in range(w)], cs, smooth=not fl)
    for i, fl in ((0, 0), (q, 1)):                                                                # orli e teste
        vs = [g[i] for g in I]+[g[i] for g in O]; F = [(j, j+1, m+2+j, m+1+j) for j in range(m)]; mb.add(vs, [f[::-1] for f in F] if fl else F, [uv(CLEAN, tri_wave(j*L/m/2.2), .3+.3*s_) for s_ in (0, 1) for j in range(m+1)], [tuple(z*(1.05+.35*n3((j*.5, s_*3, i), 1.)) for z in ct) for s_ in (0, 1) for j in range(m+1)], smooth=False)
    for j, fl in ((0, 0), (m, 1)): F = [(i, i+1, w+i+1, w+i) for i in range(q)]; mb.add(I[j]+O[j], F if fl else [f[::-1] for f in F], [uv(ENDS[0], .5+.33*s_*math.cos(a), .5+.33*s_*math.sin(a)) for s_ in (1, 1.4) for a in A], [1.]*2*w, smooth=False)
    for y in (1.3, 3.9, 6.5, 9.1, 11.5):                                                          # cavalletti
        z = k(y)-.12
        if z < .45:
            log(mb, R, (-.8, y, .10), (.8, y, .10), .14, wob=.14); continue
        sp = .85+z*.10
        with tint(mb, CEDAR):
            for sg in (-1, 1): log(mb, R, (sg*sp, y, -.45), (sg*.80, y, z+.62), .125, .105, wob=.15)
            log(mb, R, (-1.05, y, z), (1.05, y, z), .11, wob=.12)
            if z > 1.7: log(mb, R, (-sp*.98, y-.10, .35), (sp*.90, y-.10, z-.35), .065, wob=.12); log(mb, R, (sp*.98, y+.10, .35), (-sp*.90, y+.10, z-.35), .065, wob=.12)
        if C.lod == 0: [wrap(mb, sg*.84, y, z-.05, .15, 3) for sg in (-1, 1)]
        for sg in (-1, 1): fern(mb, R, sg*(sp+.2), y-.15, -.05, .45)
    for sg in (-1, 1):
        moss_run(mb, R, lambda t, sg=sg: (lambda g: g[0 if sg < 0 else q]+Vector((sg*.05, 0, -.03)))(O[int(t*m*.999)]), 26, (.06, .16)); log(mb, R, (sg*1.0, L-.1, H-1.2), (sg*1.0, L-.1, H+1.25), .13, .11, wob=.15); wrap(mb, sg*1.0, L-.1, H+.92, .14, 4)
    for y in (.35, 2.6, 5.2, 7.8, 10.4):                                                          # staffe di ferro battuto che stringono il canale, coi chiodi
        j = round((y+.35)/(L+.35)*m); o_ = O[min(m-1, j)]; o2 = O[min(m, j+1)]; t_ = (o2[q//2]-o_[q//2]).normalized(); c = (I[j][0]+I[j][q])/2; n_ = [((p-c).normalized()) for p in o_]
        for w_, lift, cc in ((.075, .022, '#5A5450'),):
            V_ = [p+n*lift+t_*s_ for s_ in (-w_, w_) for p, n in zip(o_, n_)]
            with tint(mb, cc): mb.add(V_, [(i+1, i, w+i, w+i+1) for i in range(q)], [uv(PLASTER, .3+.02*i, .4+.1*k) for k in range(2) for i in range(w)], [.8+.35*(i % 3 == 0) for _ in range(2) for i in range(w)], smooth=False)
            for e_ in (0, q):
                p = o_[e_]; u_ = Vector((0, -t_.z, t_.y)); s_ = -1 if e_ == 0 else 1; V_ = [p+Vector((s_*.03, 0, 0))-t_*w_+u_*.03, p+Vector((s_*.03, 0, 0))+t_*w_+u_*.03, p-Vector((s_*.24, 0, 0))+t_*w_+u_*.03, p-Vector((s_*.24, 0, 0))-t_*w_+u_*.03]
                with tint(mb, cc): mb.add(V_, [(0, 1, 2, 3) if s_ < 0 else (3, 2, 1, 0)], [uv(PLASTER, .3, .4)]*4, [1.05]*4, smooth=False)
    for sg in (-1, 1):                                                                            # fune di ritegno lungo il bordo e matassa al piede
        e_ = 0 if sg < 0 else q; J = [round((y+.35)/(L+.35)*m) for y in (2.6, 5.2, 7.8, 10.4, 11.9)]
        if sg > 0: [hang_rope(mb, O[a][e_]+Vector((sg*.06, 0, .10)), O[b][e_]+Vector((sg*.06, 0, .10)), .026) for a, b in zip(J, J[1:])]; [wrap(mb, O[a][e_].x+sg*.02, O[a][e_].y, O[a][e_].z+.06, .075, 3) for a in J[:-1]] if C.lod == 0 else None
    if C.lod < 2: rope_coil(mb, R, 1.35, .55, .03, .30, 4); [chips(mb, R, x, -.6, .7, 12) for x in (-.6, .7)]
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
def forest_tool_shed(R):
    """Tettoia degli attrezzi: segoni e lame appesi contro la finestra accesa, banco, erbe a seccare, botti."""
    mb = MB(); X, Y0, Y1 = 2.6, -1.6, 1.5; zF, zR, zB = 2.35, 4.12, 2.35; yr = .0; y = Y1-.10
    f = swoop(X+.70, Y0-.85, 2.36, yr, zR, 1.6, .12, .34, .08); g = swoop(X+.70, Y1+.65, 2.44, yr, zR, 1.6, .12, .34, .08); roof = lambda q, u=.10: (f(u, 1-q/(Y0-.85)) if q < 0 else g(u, 1-q/(Y1+.65))).z
    with tint(mb, BEAM_CD):
        for x in (-X, 0, X):
            log(mb, R, (x, Y0, -.4), (x, Y0, zF), .14, .12, wob=.16)
            if x: log(mb, R, (x, Y1, -.4), (x, Y1, zB), .13, .115, wob=.16); log(mb, R, (x, yr, zF-.05), (x, yr, zR+.02), .09, wob=.14)
        for x in (-X, X): log(mb, R, (x, Y0-.05, zF-.16), (x, Y1+.05, zF-.16), .11, wob=.12); log(mb, R, (x, Y0, 1.55), (x, Y0+.75, zF-.1), .07, wob=.14); log(mb, R, (x*.98, Y0, 1.55), (x*.98-math.copysign(.75, x), Y0, zF-.02), .07, wob=.14)
        for sg in (-1, 1): log(mb, R, (0, Y0, 1.6), (sg*.7, Y0, zF-.02), .065, wob=.14)
        for q, z in ((Y0, zF-.03), (Y1, zB-.03)): log(mb, R, (-X-.45, q, z), (X+.45, q, z), .13, wob=.12)
    vano = (-2.12, -.42, 1.12, 2.06)                                                              # finestra bassa e larga di carta oliata: controluce per le lame
    wall_boards(mb, R, -X, X, Y1+.09, -.02, 2.42, ('#C07E4C', '#A96A40', '#CC8E56'), .24, (vano,) if C.lod < 2 else ())
    wa, wb, z0, z1 = vano; xc, ww = (wa+wb)/2, wb-wa
    with put(mb, xc, Y1+.05, z0): win(mb, R, ww, z1-z0, frame='#8E5236', lit=True)
    if C.lod < 2:
        with put(mb, xc, Y1+.10, z0, 180): win(mb, R, ww, z1-z0, frame='#8E5236', lit=True)
    for sg in (-1, 1) if C.lod == 0 else ():
        with put(mb, xc+sg*(ww/2+.05), Y1+.17, z0, 180+sg*14): teal_leaf(mb, R, 0 if sg < 0 else -.42, .42, z1-z0, sg)
    if C.lod < 2:                                                                                 # fodera a mezzo spessore: dalle fessure non passa il cielo
        with tint(mb, '#5A3626'):
            for a, b, c, d in ((-X, wa, 0, 2.38), (wb, X, 0, 2.38), (wa, wb, 0, z0), (wa, wb, z1, 2.38)): q = [(a, Y1+.09, c), (b, Y1+.09, c), (b, Y1+.09, d), (a, Y1+.09, d)]; quad(mb, q, PLASTER, .7); quad(mb, q[::-1], PLASTER, .7)
    if C.lod == 0:
        with tint(mb, '#8E5A3C'): [plank(mb, R, (0, Y1+.03, z), (2*X, .05, .12)) for z in (.45, 1.02)]
    for sg in (-1, 1):                                                                            # timpani di assi sopra le travi di fianco
        with put(mb, sg*X, 0, 0, 90*sg): wall_boards(mb, R, -1.72, 1.62, .0, zF-.10, lambda x, sg=sg: roof(x*sg)-.13, ('#B06A44', '#9A5A3C', '#C07A50'), .26)
        gable_back(mb, sg*(X-.04), zF-.10, lambda q: roof(q)-.15, -1.70, 1.60, sg)
    with tint(mb, BEAM_CD): log(mb, R, (-X, Y1-.38, 2.17), (.06, Y1-.38, 2.17), .055, wob=.12); log(mb, R, (.02, Y1-.38, 2.17), (.02, Y1+.06, 2.17), .05, wob=.1, seg=1)
    for i, (x, L) in enumerate(((-2.18, 1.12), (-1.90, 1.30), (-1.60, 1.02), (-1.28, 1.24), (-.98, 1.10), (-.66, 1.28), (-.38, .98))):   # lame appese in fila: manico in alto, denti di lato
        with put(mb, x, Y1-.42, 2.11-L/2-.06, R.uniform(-8, 8), 0, 90+R.uniform(-3, 3)): saw_blade(mb, L, .15+.03*(i % 2), 12); log(mb, R, (-L/2-.05, 0, -.02), (-L/2-.05, 0, .16), .028, wob=.1, seg=1) if not C.lod else None
        if not C.lod: cord(mb, [Vector((x, Y1-.42, 2.06)), Vector((x, Y1-.45, 2.15)), Vector((x, Y1-.38, 2.235))], .014)
    with put(mb, 1.42, y-.02, 1.95, 0, 0, 2): saw_blade(mb, 1.7, .17); [log(mb, R, (sg*.87, 0, -.10), (sg*.87, 0, .20), .024, wob=.1, seg=1) for sg in (-1, 1)]
    for x in (.72, 1.25):
        with put(mb, x, y-.03, 1.36, 0, 0, 0): axe(mb, R, (0, 0, 0), 0, -58+R.uniform(-6, 6), .6)
    if C.lod < 2:
        [herbs(mb, R, x, zF-.17, y=Y0+.05) for x in (-2.05, -.72, .78, 1.80)]; [herbs(mb, R, x, 2.08, y=Y1-.28) for x in (2.15,)]
    porch_lantern(mb, R, -1.22, Y0+.02, zF-.16, .16, 1.05); porch_lantern(mb, R, 1.24, Y0+.02, zF-.16, .16, 1.05)
    with put(mb, 1.25, Y1-.65, 0):                                                                # banco con morsa, pialla e trucioli
        with tint(mb, '#D09458'): [plank(mb, R, (0, dy, .84), (2.1, .22, .08)) for dy in (-.24, 0, .24)]
        with tint(mb, BEAM_CD): [log(mb, R, (sx*.88, sy*.24, 0), (sx*.88, sy*.24, .82), .065, wob=.15) for sx in (-1, 1) for sy in (-1, 1)]; log(mb, R, (-.88, -.24, .25), (.88, -.24, .25), .045, wob=.12)
        with tint(mb, '#C98A4C'): plank(mb, R, (-.35, -.05, .93), (.34, .09, .09)); plank(mb, R, (.45, .05, .90), (.75, .16, .04), Matrix.Rotation(.12, 4, 'Z'))
        chips(mb, R, -.2, -.05, .3, 14, .885); chips(mb, R, 0, -.5, .6, 22)
    for x, yb in ((-X+.35, Y1-.45), (-X-.45, -.9)):
        with put(mb, x, yb, 0): barrel(mb, R, .29, .74)
    merge(mb, basket(R, .26, .26), -1.55, Y1-.55, 0); rope_coil(mb, R, -.95, Y1-.6, 0); rope_coil(mb, R, X+.45, -1.2, 0, .22)
    with put(mb, X+.32, .6, 0, 90): merge(mb, woodpile(R, 1.5, 6), 0, 0, 0)
    with tint(mb, '#A8703F'): [plank(mb, R, (X+.29, .6, z), (.04, 1.55, .27), long=1) for z in (.15, .45, .75)]
    for x, h in ((-.20, 2.0), (-.02, 1.7)):
        with tint(mb, '#D9A864'): lay(mb, R, Vector((x, Y1-.45, .02)), Vector((x+.05, Y1-.05, h)), .15, .035, Vector((1, 0, 0)))
    lamplight(mb, 0, ((-1.22, Y0, 1.9), (1.24, Y0, 1.9), (xc, Y1-.2, 1.6), (1.3, Y1-.5, 1.7)), 1.45, .95)
    curved_roof(mb, R, f, 3, .32, moss=.75, rafters=7); curved_roof(mb, R, g, 3, .34, moss=.7)
    horn_ridge(mb, R, f, .52, .50, .15); ridge_moss(mb, R, f, g, 2*X+1.4)
    for u, sg in ((0, -1), (1, 1)): [scroll_beam(mb, R, [h(u, v)+Vector((sg*.08, 0, .01)) for v in (.97, .66, .36, .12, 0)], (0, s_, 0), .115, .17) for h, s_ in ((f, -1), (g, 1))]
    axe(mb, R, (-X-.25, -1.62, .62), 200, -18); bark_log(mb, R, (-X-.35, -1.62, -.15), (-X-.35, -1.62, .60), .26, .23, seg=2); mound(mb, R, .9, -.3, 1.1, .8, .05)
    for x, y in ((-X-.1, Y0-.35), (X+.2, Y0-.2), (X+.3, Y1+.3), (-X-.3, Y1+.2)): fern(mb, R, x, y, 0, .5)
    return mb, [((x-.14, Y0-.14, 0), (x+.14, Y0+.14, zF)) for x in (-X, 0, X)]+[((-X-.1, Y1-.12, 0), (X+.1, Y1+.12, zF)), ((.2, Y1-1.05, 0), (2.3, Y1-.1, .9)), ((X+.3, -.2, 0), (X+1., 1.4, .95)), ((-X-.75, -1.9, 0), (-X-.1, -.6, .75)), ((-X-.6, Y0-.8, zF-.25), (X+.6, 0, zF), zF-.25, 3.65), ((-X-.6, 0, zF-.25), (X+.6, Y1+.6, zF), 3.65, zF-.25)]
def forest_crane(R):
    """Gru a mano: palo con braccio e puntone, puleggia, rete di corda con i ceppi, argano a manovella."""
    mb = MB(); H = 4.7; A = 2.5
    with tint(mb, CEDAR):
        log(mb, R, (0, 0, -.6), (0, 0, H), .19, .15, wob=.16); log(mb, R, (-.75, 0, H-.35), (A, 0, H-.10), .13, .11, wob=.14); log(mb, R, (.05, 0, H-1.75), (A*.62, 0, H-.28), .09, wob=.14)
        for a in (45, 135, 225, 315): p = polar(1.0, a); log(mb, R, p-Vector((0, 0, .1)), (0, 0, 1.25), .095, .08, wob=.15)
        for a in (0, 90): d = polar(1.15, a+45); log(mb, R, -d+Vector((0, 0, .1)), d+Vector((0, 0, .1)), .12, wob=.14)
    for z in (H-.36, H-1.62, 1.2): wrap(mb, 0, 0, z, .19, 5)
    m = L3(14, 8, 5)
    for y in (-.055, .055):                                                                       # puleggia: due dischi e le staffe
        c = Vector((A-.22, y, H-.42)); q = 1 if y > 0 else -1; o = [c+Vector((math.cos(2*math.pi*i/m)*.19, 0, math.sin(2*math.pi*i/m)*.19)) for i in range(m)]; e = ENDS[1]; u = [uv(e, .5+.45*math.cos(2*math.pi*i/m), .5+.45*math.sin(2*math.pi*i/m)) for i in range(m)]; i2 = [p-Vector((0, q*.05, 0)) for p in o]; mb.add(o+i2, [tuple(range(m))[::-1] if q > 0 else tuple(range(m))]+[((i+1) % m, i, m+i, m+(i+1) % m)[::q] for i in range(m)], u+u, [1.]*m+[.5]*m, smooth=False)
    for y in (-.11, .11): plank(mb, R, (A-.22, y, H-.28), (.09, .03, .42), long=2)
    log_iron(mb, R, (A-.22, -.16, H-.42), (A-.22, .16, H-.42)); zb = 1.55; x = A-.04
    cord(mb, [Vector((x, 0, H-.42)), Vector((x, 0, 3.0)), Vector((x, 0, zb+.55))], .026); cord(mb, [Vector((A-.40, 0, H-.38)), Vector((.9, 0, 2.5)), Vector((.30, 0, 1.02))], .026)
    with put(mb, x, 0, zb):                                                                       # rete con i ceppi
        for i in range(L3(9, 5, 3)): a = i*2.4; r = .16*math.sqrt(i/3); log(mb, R, (math.cos(a)*r-.16, math.sin(a)*r-.05, -.02+.06*(i % 3)), (math.cos(a)*r+.18, math.sin(a)*r+.06, .03+.07*(i % 3)), .085, wob=.2, seg=1)
        k = L3(9, 6, 4); g = lambda a, t: Vector((math.cos(a)*(.36*math.sin(math.pi*min(1, t*.92+.08))**.8+.01), math.sin(a)*(.36*math.sin(math.pi*min(1, t*.92+.08))**.8+.01), -.30+.85*t))
        for i in range(k):
            a = 2*math.pi*i/k
            for s_ in ((-1, 1) if C.lod == 0 else (1,)): cord(mb, [g(a+s_*t*1.5, t) for t in (j/L3(7, 4, 3) for j in range(L3(7, 4, 3)+1))], .013)
        cord(mb, [g(2*math.pi*i/12, .62) for i in range(13)], .017)
    with tint(mb, CEDAR):                                                                         # argano
        for y in (-.36, .36): log(mb, R, (.32, y, -.2), (.32, y, 1.22), .075, wob=.14)
    log(mb, R, (.32, -.52, .98), (.32, .52, .98), .10, wob=.1); [cord(mb, [Vector((.32+math.cos(a)*.125, -.16+.05*j+.05*a/6.28, .98+math.sin(a)*.125)) for a in (2*math.pi*i/8 for i in range(9))], .024) for j in range(L3(6, 3, 0))]
    log(mb, R, (.32, -.55, .98), (.55, -.55, .74), .03, wob=.1, seg=1); log(mb, R, (.55, -.52, .74), (.55, -.80, .74), .026, wob=.1, seg=1)
    rope_coil(mb, R, -.1, -1.45, 0, .27); sawlogs(mb, R, -1.05, -.2, 1.1, .17); sawlogs(mb, R, -1.40, -.2, 1.1, .17); sawlogs(mb, R, -1.22, -.2, 1.1, .16, .46)
    for a in (200, 60, 300): p = polar(1.15, a); fern(mb, R, p.x, p.y, 0, .42)
    moss_run(mb, R, lambda t: polar(.95, 360*t, .06), 10, (.06, .13))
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
    """Tronco gigante a terra, raggio 1,25 m, con le zeppe, i rami tagliati e la corteccia caduta."""
    mb = MB(); L, r = 9., 1.25; bark_log(mb, R, (-L/2, 0, r*.94), (L/2, 0, r*.90), r, r*.90, stubs=6)
    with tint(mb, '#C08A56'):
        for x in (-3.1, 2.9):
            for sg in (-1, 1): log(mb, R, (x-.25, sg*1.02, .10), (x+.30, sg*1.02, .10), .17, wob=.2, seg=1)
    moss_run(mb, R, lambda t: (lambda a, x: Vector((x, math.cos(a)*r*.93, r*.92+math.sin(a)*r*.93)))(math.radians(60+70*((t*17) % 1)), lerp(-L/2+.4, L/2-1.4, t)), 34, (.12, .34))
    for x, y in ((-3.7, -1.25), (-1.1, -1.35), (1.6, -1.3), (3.9, -1.2), (-2.4, 1.3), (.6, 1.35), (3.3, 1.25)): fern(mb, R, x, y, 0, .62)
    for i in range(L3(12, 5, 0)):                                                                 # lembi di corteccia a terra
        x, y = R.uniform(-L/2, L/2), R.choice((-1, 1))*R.uniform(1.25, 1.75); a = R.uniform(-.5, .5)
        with tint(mb, BARK): lay(mb, R, Vector((x, y, .03)), Vector((x+math.cos(a)*R.uniform(.3, .7), y+math.sin(a)*.3, .05)), R.uniform(.10, .2), .03, Vector((0, 1, .2)))
    chips(mb, R, L/2+.6, 0, 1.0, 40); chips(mb, R, -L/2-.6, 0, .9, 30); q = 7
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
ROOF_CD = ('#55482F', '#464529', '#624C33', '#3E4129', '#6A5236', '#4D4E2E', '#5A432E', '#434729')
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
    """Falda curva di assi scure lunghe, una per una: ogni fila sormonta quella sotto con testa spessa e in ombra dietro, gronda sfrangiata, muschio solo a chiazze in gronda.
    first = lunghezza della fila di gronda rispetto alle altre; rafters = puntoni che sporgono sotto la gronda."""
    W = (f(1, 0)-f(0, 0)).length; n = max(4, round(W/L3(wide, wide*1.75, wide*3.4))); K = rows if C.lod < 2 else min(rows, 3); q = [first]+[1.]*(K-1); V = [sum(q[:k])/sum(q) for k in range(K+1)]
    for fl, o_, sh in ((0, -.035, .30), (1, -.105, 1.)):                                             # tavolato: sopra chiude le fessure, sotto si vede dal portico
        g = lambda u, v, o_=o_: f(u, v)+swoop_n(f, u, v)*o_; b = (g(.6, .5)-g(.4, .5)).cross(g(.5, .6)-g(.5, .4)).z < 0; sheet(mb, g, L3(14, 9, 6), L3(8, 5, 4), W_NAT[1], sh*.78, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=b != bool(fl))
    ou = lambda u: (f(u, 0)-f(u, .05)).normalized(); fa = lambda u, v: f(u, 0)+ou(u)*.012+swoop_n(f, u, 0)*lerp(-.15, .075, v); b = (fa(.6, .5)-fa(.4, .5)).cross(fa(.5, 1)-fa(.5, 0)).dot(ou(.5)) < 0
    with tint(mb, '#8A5A3C'): sheet(mb, fa, L3(14, 9, 6), 1, W_PAINT[0], .85, lambda u, v: (tri_wave(u*W/2.2), .1+.3*v), flip=b)   # asse di gronda che chiude il tavolato
    o = getattr(mb, 't', None)
    for k in range(K):
        S_ = L3((0, .45, .86, 1.), (0, .88, 1.), (0, 1.)); top = k == K-1
        for i in range(n):
            r = R.choice(W_PAINT); mb.t = hx(R.choice(ROOF_CD)); du = .5/n*R.uniform(.90, .985); uc = (i+.5)/n+R.uniform(-.04, .04)/n; sl = (R.uniform(.03, .20) if R.random() < .8 else R.uniform(.18, .27)) if k == 0 else R.uniform(-.03, .11); L_ = (f(uc, V[k+1])-f(uc, V[k])).length
            v0, v1 = V[k], min(1., V[k+1]+.035); h0 = (.115 if k else .075)+R.uniform(0, .028); e = R.uniform(.80, 1.10); u0, w0 = R.uniform(0, .4), R.uniform(0, .45); vs, us, cs = [], [], []; J = len(S_)
            if k: v0 -= sl/L_*(V[k+1]-V[k])
            for j, s_ in enumerate(S_):
                v = lerp(v0, v1, s_); vv = max(0, v); a, b = f(max(0, uc-du), vv), f(min(1, uc+du), vv); N = swoop_n(f, uc, vv); d = (f(uc, 0)-f(uc, .05)).normalized()*(sl if k == 0 and j == 0 else 0); h = lerp(h0, .022, s_); a, b = a+d+N*h, b+d+N*h; ed = (b-a)*.10; c = (1.10, 1., .92, .26)[j] if J == 4 else (1.06, .92, .28)[j] if J == 3 else (1.05, .62)[j]
                if top and j == J-1: c = .75
                P_ = [a-N*t, a-N*.012, a+ed, b-ed, b-N*.012, b-N*t] if C.lod == 0 else [a-N*t, a, b, b-N*t]; D = (.34, .62, 1., 1., .62, .34) if C.lod == 0 else (.45, .95, 1., .45)
                vs += P_; cs += [e*c*q_ for q_ in D]; us += [uv(r, u0+s_*L_/2.4, w0+.5*x) for x in ((0, .05, .1, .9, .95, 1) if C.lod == 0 else (0, .05, .95, 1))]
            m = len(vs)//J; F = [(j*m+x, j*m+x+1, (j+1)*m+x+1, (j+1)*m+x) for j in range(J-1) for x in range(m-1)]
            if k == 0 and C.lod < 2: F += [(m-1, 0, m, 2*m-1)]                                        # la gronda sporge: si vede da sotto
            mid = F[(m-1)//2]; nn = (vs[mid[1]]-vs[mid[0]]).cross(vs[mid[2]]-vs[mid[0]]); up = nn.dot(swoop_n(f, uc, max(0, V[k]))) > 0; F = F if up else [g_[::-1] for g_ in F]; mb.add(vs, F, us, cs, smooth=False)
            B = vs[:m]; mb.add(B, [tuple(range(m))[::-1] if up else tuple(range(m))], [uv(ENDS[0], .35+.05*x, .3+.3*(x in (0, m-1))) for x in range(m)], [e*(.95 if 0 < x < m-1 else .55) for x in range(m)], smooth=False)
    mb.t = o
    if rafters and not C.lod:
        with tint(mb, BEAM_CD):
            for i in range(rafters): u = (i+.5)/rafters; log(mb, R, f(u, .02)+swoop_n(f, u, .02)*-.17+(f(u, 0)-f(u, .1)).normalized()*.05, f(u, .20)-swoop_n(f, u, .20)*.17, .055, .05, wob=.12, seg=1, ends=(1, 0))
    if moss:
        L_ = (f(.5, 1)-f(.5, 0)).length
        def at(x, y):                                                                              # sotto la gronda il muschio pende
            u, v = min(1, max(0, x/W)), y/L_
            if v >= 0: N = swoop_n(f, u, v); return f(u, v)+N*(.10 if v < .97 else .07), N
            N = swoop_n(f, u, 0); out = (f(u, 0)-f(u, .06)).normalized(); return f(u, 0)+N*.09+out*(.20+.05*min(1, -y*6))+Vector((0, 0, min(0, (y+.12)*.8))), (N+out*1.2).normalized()
        x = R.uniform(.2, .7)
        while x < W-.15:
            a = R.uniform(.28, .80); roof_moss(mb, R, at, x, R.uniform(.04, .16), a, R.uniform(.14, .27), .075); x += a+R.uniform(.35, 1.5)/moss
        for _ in range(L3(round(W*L_*.13*moss), round(W*L_*.08*moss), 1)): k = R.randrange(1, K) if K > 1 else 0; roof_moss(mb, R, at, R.uniform(.4, W-.4), V[k]*L_+R.uniform(-.02, .12), R.uniform(.22, .55), R.uniform(.10, .22), .05)
def roof_moss(mb, R, at, x0, y0, a, b, h):
    """Chiazza di muschio posata su at(x, y) -> (punto, normale), in metri: gobba bassa dal bordo irregolare, chiara in cima, con ciuffi d'erba."""
    n, m = L3(17, 8, 5), L3(3, 2, 1); sd = R.uniform(0, 90); rs = S_PAINT[R.choice((0, 3, 4, 7))]; o = getattr(mb, 't', None); mb.t = None; dk, md, lt = hx('#2C381A'), hx('#5C7030'), hx('#A2A648'); vs, us, cs = [], [], []; g_ = R.uniform(.8, 1.1)
    def put_(x, y, t):
        p, N = at(x, y); l = .5+.5*n3((x*3.5, y*3.5, sd), 1.); vs.append(p+N*((h*(1-t**2.6)*(.65+.7*l)) if t < 1 else -.035)); us.append(uv(rs, tri_wave(x/.7), tri_wave(y/.7))); g = max(0, min(1, 1.05-.75*t**1.6+.5*(l-.5))); cs.append(tuple(g_*lerp(*(q[:2] if g < .5 else q[1:]), g*2 if g < .5 else g*2-1) for q in zip(dk, md, lt)))
    put_(x0, y0, 0)
    for j in range(1, m+1):
        for i in range(n): w = 2*math.pi*i/n; t = j/m; k = t*(1+.60*n3((math.cos(w)*1.3, math.sin(w)*1.3, sd), 1.)+.42*t*n3((math.cos(w)*4, math.sin(w)*4, sd+5), 1.)); put_(x0+a*k*math.cos(w), y0+b*k*math.sin(w), t)
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)]
    s_ = sum(((vs[g[1]]-vs[g[0]]).cross(vs[g[2]]-vs[g[0]]) for g in F[:n]), Vector()); F = F if s_.dot(at(x0, y0)[1]) > 0 else [g[::-1] for g in F]; mb.add(vs, F, us, cs); mb.t = o
    for _ in range(L3(round(8+26*a), 3, 0)): p = vs[R.randrange(0, 1+n*(m-1))]; blade(mb, R, (p.x, p.y, p.z-.015), R.uniform(.05, .15), L3(.02, .04, .09), R.uniform(.3, 1.3), R.uniform(0, 6.28), 2, R.uniform(.5, .85))
def ridge_moss(mb, R, f, g, W, keep=.62):
    """Muschio a cavallo del colmo tra la falda davanti f e quella dietro g, a tratti: il legno resta scoperto in mezzo."""
    Lf, Lg = (f(.5, 1)-f(.5, 0)).length, (g(.5, 1)-g(.5, 0)).length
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
def forest_gallery_house(R):
    """Casa della loggia: tronchi rossi su un basamento di pietra, galleria davanti con porte e imposte verde acqua, tetto curvo d'assi scure col colmo a corna."""
    mb = MB(); X, Y, H, r, F, G = 4.4, 2.2, 2.5, .165, .55, 1.75; zE, zR = F+H-.18, F+H+2.30; yf = -Y-G
    f = swoop(X+.90, yf-.55, zE-.12, 0, zR, 1.75, .16, .42, .12, .10); g = swoop(X+.90, Y+.65, zE+.14, 0, zR, 1.45, .16, .42, .10); roof = lambda q, u=.08: (f(u, 1-q/(yf-.55)) if q < 0 else g(u, 1-q/(Y+.65))).z
    with rough():                                                                                 # basamento
        for x, y, rz, w in ((-X-.25, yf-.05, 0, 2*X+.5), (X+.25, yf-.05, 90, 2*Y+G+.3), (X+.25, Y+.25, 180, 2*X+.5), (-X-.25, Y+.25, -90, 2*Y+G+.3)):
            with put(mb, x, y, 0, rz), tint(mb, '#B9B4B6'): stone_wall(mb, R, w, F-.06, row=(.22, .32), wd=(.32, .75))
    v0 = len(mb.v); deck(mb, R, -X-.3, X+.3, yf-.12, -Y+.1, F, 'x'); d0, d1 = -2.5, 1.35; W_ = ((-1.22, .12, F+.92, F+1.92), (2.55, 3.55, F+.92, F+1.92), (-4.10, -3.60, F+1.0, F+1.8))
    with red_wood(): log_box(mb, R, X, Y, H, r, [(d-.56, d+.56, 0, F+2.12) for d in (d0, d1)]+list(W_), F)
    quad(mb, [(-X, -Y+.62, F), (X, -Y+.62, F), (X, -Y+.62, F+H), (-X, -Y+.62, F+H)], PLASTER, (.16, .10, .07))
    quad(mb, [(-X-.28, -Y-.1, F-.04), (X+.28, -Y-.1, F-.04), (X+.28, Y+.28, F-.04), (-X-.28, Y+.28, F-.04)], PLASTER, (.20, .14, .10))
    with tint(mb, '#A87850'):                                                                     # banchina di legno fra il basamento e i tronchi
        plank(mb, R, (0, Y+.10, F-.01), (2*X+.62, .42, .10)); [plank(mb, R, (sg*(X+.10), 0, F-.01), (.42, 2*Y-.1, .10), long=1) for sg in (-1, 1)]
    for d in (d0, d1):
        with put(mb, d, -Y-.12, F+.02): teal_door(mb, R, .96, 1.98, d == d1, d == d1)   # quella di sinistra e' sbarrata da dentro
        with tint(mb, BEAM_CD): [log(mb, R, (d+sg*.60, -Y-.14, F), (d+sg*.60, -Y-.14, F+2.1), .10, wob=.14) for sg in (-1, 1)]; log(mb, R, (d-.78, -Y-.16, F+2.14), (d+.78, -Y-.16, F+2.14), .12, wob=.14)
    for (a, b, c, e), sw in zip(W_, (.40, .40, .25)): teal_window(mb, R, (a+b)/2, -Y-.12, c+.05, b-a-.12, e-c-.12, sw)
    px = (-X-.05, -1.75, 0.55, 2.15, X+.05)
    with tint(mb, BEAM_CD):
        for x in px: log(mb, R, (x, yf+.12, F-.1), (x, yf+.12, zE-.28), .165, .15, wob=.13)
        for x in px[1:-1]: [log(mb, R, (x, yf+.12, zE-.95), (x+sg*.55, yf+.12, zE-.34), .07, wob=.14, seg=2) for sg in (-1, 1)]
        log(mb, R, (-X-.75, yf+.12, zE-.25), (X+.75, yf+.12, zE-.25), .165, wob=.1); [log(mb, R, (sg*(X+.05), yf-.05, zE-.27), (sg*(X+.05), -Y+.1, zE+.18), .10, wob=.12) for sg in (-1, 1)]
    for sg in (-1, 1):                                                                            # timpani d'assi sotto la curva del tetto
        with put(mb, sg*X, 0, 0, 90*sg): wall_boards(mb, R, -Y-.05, Y+.05, .02, F+H-.05, lambda x, sg=sg: max(F+H+.02, roof(x*sg)-.14), ('#B5613F', '#A05338', '#C87450')); teal_window(mb, R, 0, -.06, F+H+.42, .60, .66, .30, 14)
        gable_back(mb, sg*(X-.10), F+H-.05, lambda q: roof(q)-.15, -Y, Y, sg)
        with put(mb, sg*X, 0, 0, 90*sg), tint(mb, BEAM_CD): log(mb, R, (-Y-.2, -.05, F+H+.02), (Y+.2, -.05, F+H+.02), .10, wob=.12)
    with put(mb, d1, 0, 0), tint(mb, '#B4B0B2'): steps_stone(mb, R, yf-.08, 1.5, 3, .18, .32)
    for a, b in ((-X-.05, -1.75), (-1.75, .55), (2.15, X+.05)): rail(mb, R, (a, yf+.12, F), (b, yf+.12, F), .85)
    if C.lod < 2: [herbs(mb, R, x, zE-.40, y=yf+.16) for x in (-3.55, -3.25, -1.25, .05, 2.65, 3.75, 4.05)]
    lp = [(-2.95, yf+.12), (-.60, yf+.12), (3.20, yf+.12)]; [porch_lantern(mb, R, x, y, zE-.40, .16, 1.15) for x, y in lp]
    log_bench(mb, R, -.55, -Y-.46, F+.03, 1.5, .44)
    with put(mb, 3.05, -Y-.22, F): merge(mb, woodpile(R, 1.15, 4), 0, 0, 0)
    for x in (-3.86, X-.25):
        with put(mb, x, -Y-.55, F): barrel(mb, R, .27, .68)
    with put(mb, X+.17, -.55, F+1.5, 90): saw_blade(mb, 1.5, .15)
    lamplight(mb, v0, [(x, y+.05, zE-.75) for x, y in lp]+[((a+b)/2, -Y-.35, F+1.4) for a, b, *_ in W_]+[(d1, -Y-.5, F+1.5), (d0, -Y-.5, F+1.5)], 1.35, .72)
    curved_roof(mb, R, f, 4, .28, moss=1.05, rafters=12); curved_roof(mb, R, g, 3, .28, moss=1., rafters=9)
    horn_ridge(mb, R, f, .72, .72, .19); ridge_moss(mb, R, f, g, 2*X+1.8, .7)
    for u, sg in ((0, -1), (1, 1)): [scroll_beam(mb, R, [h(u, v)+Vector((sg*.09, 0, .01)) for v in (.97, .70, .44, .20, .06, 0)], (0, s_, 0), .14, .22) for h, s_ in ((f, -1), (g, 1))]
    with put(mb, -X+1.0, .75, zR-1.9), tint(mb, '#C4BEBC'): round_chimney(mb, R, .42, 2.60, .34)
    for x, y in ((-X-.5, yf), (X+.55, yf+.1), (-1.2, yf-.35), (3.1, yf-.35), (X+.5, 1.2), (-X-.5, 1.4), (-3.2, yf-.3)): fern(mb, R, x, y, 0, .55)
    moss_run(mb, R, lambda t: Vector((lerp(-X, X, t), yf-.16, F-.08-.2*((t*31) % 1))), 26, (.07, .17))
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
def forest_cliff_house(R):
    """Dispensa di pietra e legno addossata alla roccia: una sola falda curva d'assi scure, porta verde acqua, legnaia coperta. La parete di roccia sta in +Y."""
    mb = MB(); X, Y, H = 2.5, 1.5, 2.45; zB = 3.95; dx = .75
    f_ = swoop(3.76, -Y-1.2, 2.34, Y+.45, zB, 1.28, .07, .20, .10, .09); f = lambda u, v: f_(u, v)+Vector((-.525, 0, 0)); roof = lambda q: f(.5, (q+Y+1.2)/(2*Y+1.65)).z
    with rough():
        for x, y, rz, w, k in ((-X, -Y, 0, 2*X, 1), (X, -Y, 90, 2*Y, 0), (-X, Y, -90, 2*Y, 0)):
            with put(mb, x, y, 0, rz), tint(mb, '#B7B4BA'): stone_wall(mb, R, w, H, hole=(X+dx-.60, X+dx+.60, -1, 2.12) if k else None, row=(.26, .42), wd=(.36, .85), d=.15)
    for sg in (-1, 1):                                                                            # fianchi sopra la pietra
        with put(mb, sg*X, 0, 0, 90*sg): wall_boards(mb, R, -Y, Y, 0, H-.05, (lambda x, sg=sg: max(H+.02, roof(x*sg)-.12)), ('#B5613F', '#A05338', '#C87450'))
        gable_back(mb, sg*(X-.05), H-.05, lambda q: roof(q)-.13, -Y, Y, sg)
    quad(mb, [(X, Y, -.3), (-X, Y, -.3), (-X, Y, roof(Y)-.13), (X, Y, roof(Y)-.13)], PLASTER, (.20, .16, .14))   # fondo chiuso contro la roccia
    wall_boards(mb, R, -X, X, -Y-.02, H-.05, roof(-Y)-.10, ('#B5613F', '#A05338', '#C87450'))
    with put(mb, dx, -Y-.14, .02): teal_door(mb, R, 1.02, 1.98)
    teal_window(mb, R, -.80, -Y-.16, 1.08, .62, .66, .32, 14)
    with tint(mb, BEAM_CD):
        for sg in (-1, 1): log(mb, R, (dx+sg*.63, -Y-.18, 0), (dx+sg*.63, -Y-.18, 2.12), .11, wob=.14)
        log(mb, R, (dx-.88, -Y-.20, 2.16), (dx+.88, -Y-.20, 2.16), .14, wob=.14)
        for x in (-X-1.25, -X+.05, X+.1): log(mb, R, (x, -Y-.72, -.4), (x, -Y-.72, H-.38), .14, .125, wob=.15)
        log(mb, R, (-X-1.6, -Y-.72, H-.34), (X+.5, -Y-.72, H-.34), .14, wob=.12)
        for x in (-X-1.25, X+.1): log(mb, R, (x, -Y-.95, roof(-Y-.95)-.24), (x, Y+.1, roof(Y+.1)-.26), .10, wob=.12)
        log(mb, R, (-X-1.25, Y, -.3), (-X-1.25, Y, roof(Y)-.2), .12, wob=.14)
        for sg in (-1, 1): log(mb, R, (-X+.05, -Y-.72, 1.55), (-X+.05+sg*.6, -Y-.72, H-.38), .065, wob=.12, seg=2)
    for sg in (-1, 1):                                                                            # roccia: due spalle che partono da terra, e il ciglio dietro la falda
        for i in range(L3(9, 6, 3)):
            m = L3(3, 3, 1); j, k = i//m if m > 1 else i, i % m; s_ = R.uniform(1.0, 1.25)
            with tint(mb, R.choice(('#6A6070', '#746A78', '#5E5566', '#7A707C'))): chunk(mb, R, (sg*(X+.72)-(.85 if sg < 0 else .32)+R.uniform(-.10, .10), Y+.95-.42*(k == 0)*(j < 2)+R.uniform(-.08, .08)+(k-1)*.35, .45+j*L3(1.15, 1.5, 1.2)), (s_, s_, s_*L3(1.5, 1.9, 1.3)), C.lod == 0)
    for i in range(L3(10, 7, 3)):
        k = L3(10, 7, 3)
        for j in range(L3(4, 3, 2)):
            q = 3.9/L3(4, 3, 2)
            with tint(mb, R.choice(('#6A6070', '#746A78', '#7A707C'))): chunk(mb, R, (lerp(-X-1.4, X+.5, (i+.5)/k), Y+.95+R.uniform(-.05, .05), (j+.5)*q+R.uniform(-.1, .1)), (4.5/k*L3(1.7, 1.7, 1.75), .85, q*L3(1.45, 1.35, 1.2)), C.lod == 0, False)
    with put(mb, -X-.62, .55, 0): merge(mb, woodpile(R, 1.15, 12), 0, 0, 0)
    with put(mb, -X-.62, -.35, 0): merge(mb, woodpile(R, 1.15, 7), 0, 0, 0)
    for x, y, h in ((-1.55, -Y-.55, .78), (-1.0, -Y-.62, .6), (2.0, -Y-.5, .8)):
        with put(mb, x, y, 0): barrel(mb, R, .22+h*.11, h)
    with put(mb, 1.95, -Y-1.25, 0, 14): crate(mb, R, .58, .42)
    lp = ((-.72, -Y-.72), (dx+.98, -Y-.72)); [porch_lantern(mb, R, x, y, H-.46, .14, 1.05) for x, y in lp]
    if C.lod < 2: [herbs(mb, R, x, H-.48, y=-Y-.68) for x in (-2.05, -1.75, -.18, .10, 2.2)]
    for x, L in ((-.12, 1.8), (.02, 1.5)):
        with tint(mb, '#D9A864'): lay(mb, R, Vector((x, -Y-.50, .02)), Vector((x+.04, -Y-.20, L)), .12, .035, Vector((1, 0, 0)))
    lamplight(mb, 0, [(x, y+.15, H-.85) for x, y in lp]+[(-.8, -Y-.4, 1.4)], 1.35, .80)
    curved_roof(mb, R, f, 4, .30, first=.8, moss=1.25, rafters=9); horn_ridge(mb, R, f, .30, .34, .13)
    for u, sg in ((0, -1), (1, 1)): scroll_beam(mb, R, [f(u, v)+Vector((sg*.09, 0, .01)) for v in (1, .75, .5, .25, .08, 0)], (0, -1, 0), .13, .19)
    moss_run(mb, R, lambda t: Vector((lerp(-X-1.7, X+.6, t), Y+.62, 3.98+.1*math.sin(t*9))), 16, (.16, .34)); [fern(mb, R, x, Y+.62, 4.0, .6) for x in (-3.2, -1.2, .9, 2.4)]
    axe(mb, R, (-X-.55, -Y-1.55, .56), 160, -14, .8); bark_log(mb, R, (-X-.55, -Y-1.55, -.15), (-X-.55, -Y-1.55, .54), .29, .26, seg=2); chips(mb, R, -X-.5, -Y-1.5, .9, 26)
    for x, y in ((-X-1.7, -Y-.6), (X+.5, -Y-.7), (X+.55, .1), (-X+.4, -Y-1.0)): fern(mb, R, x, y, 0, .5)
    return mb, [((-X-.15, -Y-.15, 0), (X+.15, Y+.3, H)), ((-X-1.25, -.95, 0), (-X-.1, Y+.3, 1.9)), ((-X-1.65, Y+.3, 0), (X+.8, Y+1.2, 3.9)), ((-X-1.65, -Y-1.2, H-.6), (X+.6, Y+.45, H-.1), H-.3, 3.85)]+[((x-.14, -Y-.86, 0), (x+.14, -Y-.58, H-.3)) for x in (-X-1.25, -X+.05, X+.1)]+[((-1.85, -Y-.9, 0), (-.7, -Y-.2, .75)), ((1.65, -Y-1.55, 0), (2.3, -Y-.2, .75))]
CEDAR_DEEP = {"forest_log_bridge": forest_log_bridge, "forest_rope_bridge_18": forest_rope_bridge(18., 1.4, 1.), "forest_root_stairs": forest_root_stairs, "forest_log_slide": forest_log_slide, "forest_trunk_ring": forest_trunk_ring, "forest_spiral_stair": forest_spiral_stair,
              "forest_tool_shed": forest_tool_shed, "forest_crane": forest_crane, "forest_saw_trestle": forest_saw_trestle, "forest_log_pile": forest_log_pile, "forest_log_giant": forest_log_giant, "forest_stump_axe": forest_stump_axe, "forest_fire_ring": forest_fire_ring,
              "forest_ring_house": forest_ring_house, "forest_bell_house": forest_bell_house, "forest_gallery_house": forest_gallery_house, "forest_cliff_house": forest_cliff_house}
