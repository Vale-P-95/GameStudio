# ---------- pezzi in piu' per case dalle forme diverse e strutture
def rows_wall(mb, R, spans, z0, z1, d=.11, row=(.26, .42), wd=(.38, .95), back_=(.36, .30, .25), both=False, th=.5, cap=True, sides=False):
    """Muro di pietre a filari: spans(za, zb) -> [(x0, x1)] dice dove c'e' muro in quel filare (archi, rovine, timpani). Con due facce i gradoni scoperti hanno le loro pietre sopra."""
    z = z0
    while z < z1-.08:
        h = min(R.uniform(*row), z1-z); h = z1-z if z1-z-h < .12 else h; zz = z+h/2
        for a, b in spans(z, z+h):
            if b-a < .12: continue
            quad(mb, [(a, 0, z), (b, 0, z), (b, 0, z+h), (a, 0, z+h)], PLASTER, back_)
            n = max(1, round((b-a)/(R.uniform(*wd)*L3(1, 1.25, 2.)))); cuts = [a+(b-a)*(i+(R.uniform(-.22, .22) if 0 < i < n else 0))/n for i in range(n+1)]
            for q, w in zip(cuts, cuts[1:]): stone(mb, R, q, z, w-q, h, d)
            if both:
                quad(mb, [(b, th, z), (a, th, z), (a, th, z+h), (b, th, z+h)], PLASTER, back_)
                with put(mb, b, th, 0, 180):
                    m = max(1, round(n*.75) if sides else n//2); [stone(mb, R, (b-a)*i/m, z, (b-a)/m, h, d*.7) for i in range(m)]
                if sides: quad(mb, [(b, 0, z), (b, th, z), (b, th, z+h), (b, 0, z+h)], PLASTER, back_); quad(mb, [(a, th, z), (a, 0, z), (a, 0, z+h), (a, th, z+h)], PLASTER, back_)
                for x in (a, b):
                    with put(mb, x, 0 if x == b else th, 0, 90 if x == b else -90): stone(mb, R, 0, z, th, h, d*.6)
                if cap:                                                                           # tratti che il filare di sopra non copre
                    quad(mb, [(a, 0, z+h-.01), (b, 0, z+h-.01), (b, th, z+h-.01), (a, th, z+h-.01)], PLASTER, back_); up = sorted(spans(z+h, z+h+.3)) if z+h < z1-.1 else []; free, x = [], a
                    for p, q in up: free += [(x, min(b, p))] if p > x+.12 else []; x = max(x, q)
                    free += [(x, b)] if b > x+.12 else []
                    for p, q in free:
                        if q-p < .12: continue
                        k = max(1, round((q-p)/.6))
                        with put(mb, 0, th/2, z+h-.02, 0, -90): [stone(mb, R, p+(q-p)*i/k, -th/2-.03, (q-p)/k, th+.06, .07) for i in range(k)]
        z += h
def turf(mb, R, f, nu, nv, dens=26, hgt=(.14, .34), col='#B9B067', edge=True):
    """Zolla erbosa su una superficie f(u, v) con fili d'erba veri; dens = fili per m2 a LOD0."""
    e = .02; a, b, c = f(.5-e, .5), f(.5+e, .5), f(.5, .5+e); flip = (b-a).cross(c-a).z < 0
    with tint(mb, '#C2AE5C'): sheet(mb, f, nu, nv, PLASTER, lambda u, v: .62+.25*n3((u*9, v*9, 0), 1.), lambda u, v: (tri_wave(u*4), tri_wave(v*3)), flip=flip)
    ar = sum(((f((i+1)/8, j/8)-f(i/8, j/8)).cross(f(i/8, (j+1)/8)-f(i/8, j/8))).length for i in range(8) for j in range(8)); N = int(ar*dens*L3(1, .30, .09))
    for _ in range(N): u, v = R.random(), R.random(); p = f(u, v); blade(mb, R, (p.x, p.y, p.z-.02), R.uniform(*hgt)*L3(1, 1.25, 1.6), .05*L3(1, 2.2, 4.5), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((1, 1, 3, 0)), .8)
def ladder(mb, R, p0, p1, w=.42):
    p0, p1 = Vector(p0), Vector(p1); d = p1-p0; s_ = Vector((-d.y, d.x, 0)); s_ = s_.normalized()*w/2 if s_.length > .05 else Vector((w/2, 0, 0))
    for q in (-1, 1): log(mb, R, p0+s_*q, p1+s_*q, .042, wob=.1)
    n = max(2, round(d.length/.32)); [log(mb, R, p0+d*(i+.5)/n-s_*1.05, p0+d*(i+.5)/n+s_*1.05, .028, wob=.05, seg=1) for i in range(n) if C.lod < 2 or i % 2]
def leaves(mb, R, c, rad, k, cols=('#6F8F3E', '#8CA84C', '#4F7034'), s=.24):
    c = Vector(c)
    def f(u, v): a, ph = 2*math.pi*u, math.acos(1-1.75*v); d = Vector((math.sin(ph)*math.cos(a), math.sin(ph)*math.sin(a), math.cos(ph))); q = 1+.25*n3(d, 2.1, 3); return c+Vector((d.x*rad[0], d.y*rad[1], d.z*rad[2]))*q*R.uniform(.72, 1.02), d
    with tint(mb, cols[2]): lathe(mb, [(0, -rad[2]*.6, .4), (rad[0]*.55, -rad[2]*.35, .45), (rad[0]*.68, 0, .6), (rad[0]*.5, rad[2]*.45, .8), (0, rad[2]*.66, .9)], PLASTER, tuple(c), n=L3(9, 7, 5), wob=.2)
    ivy(mb, R, f, k, s, cols)
def tree(mb, R, x, y, z, h=2.6, r=.9, k=520):
    p = Vector((x, y, z)); q = p+Vector((.12, .05, h*.55)); log(mb, R, p, q, .11, .08, wob=.25)
    for i in range(5): a = i*1.26+.4; t = q+Vector((math.cos(a)*r*.55, math.sin(a)*r*.55, h*R.uniform(.22, .38))); log(mb, R, q-Vector((0, 0, .1)), t, .055, .03, wob=.25, seg=2); leaves(mb, R, t+Vector((0, 0, .08)), (r*.55, r*.55, r*.42), k//6)
    leaves(mb, R, q+Vector((0, 0, h*.42)), (r*.7, r*.7, r*.5), k//5)
def clay_box(mb, R, x0, x1, y0, y1, z0, z1, col, cap=True, p=7, lean=.018, para=.22):
    """Volume d'argilla con spigoli tondi, parapetto e terrazza calpestabile."""
    cx, cy, hx_, hy = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; n = L3(36, 24, 12); sd = R.uniform(0, 9); foot = z0 < .1
    def ring(u, k): t = 2*math.pi*u; c, s_ = math.cos(t), math.sin(t); g = (abs(c)**p+abs(s_)**p)**(-1/p); return Vector((cx+(hx_-k)*c*g, cy+(hy-k)*s_*g, 0)), (c, s_)
    def f(u, v): q, (c, s_) = ring(u, lean*v*3+.03*n3((math.cos(6.283*u)*2, math.sin(6.283*u)*2, v*2+sd), 1.5)); q.z = lerp(z0, z1, v); return q
    with tint(mb, col):
        sheet(mb, f, n, L3(5, 3, 1), PLASTER, lambda u, v: lerp(.62 if foot else .8, 1, min(1, v*2.6)), lambda u, v: (tri_wave(u*5), tri_wave(z0/2.4+v*(z1-z0)/2.4)))
        if cap:
            for a, b, za, zb, c0, c1 in ((0, .16, z1, z1+.05, 1., 1.05), (.16, .22, z1+.05, z1-para, 1., .7)): sheet(mb, lambda u, v, a=a, b=b, za=za, zb=zb: ring(u, lerp(a, b, v)+lean*3)[0]+Vector((0, 0, lerp(za, zb, v))), n, 1, PLASTER, lambda u, v, c0=c0, c1=c1: lerp(c0, c1, v), lambda u, v: (tri_wave(u*5), .5+.2*v))
    if cap:
        with tint(mb, '#C08A62'):
            m = L3(4, 3, 2); w = (x1-x0-.5)/m/1.; mm = max(1, round((y1-y0-.5)/w))
            for i in range(m):
                for j in range(mm):
                    with put(mb, x0+.25+(i+.5)*(x1-x0-.5)/m, y0+.25+(j+.5)*(y1-y0-.5)/mm, z1-para-.03, 0, -90): W, H_ = (x1-x0-.5)/m, (y1-y0-.5)/mm; stone(mb, R, -W/2, -H_/2, W, H_, .05)
def arch_win(mb, R, w=.55, h=1.2, lit=True, frame='#8A6A4C', surround=True, pointed=False, st='#D9CBB0'):
    r = w/2; n = L3(8, 6, 4); top = [(r*math.cos(math.pi*i/n), h-r+r*math.sin(math.pi*i/n)*(1.7 if pointed else 1)) for i in range(n+1)]; P_ = [(-r, 0), (r, 0)]+top
    with tint(mb, '#F0B24E' if lit else '#6F8794'): mb.add([(x, -.03, z) for x, z in P_], [tuple(range(len(P_)))], [uv(PLASTER, .4+x*.2, .3+z*.1) for x, z in P_], [.62 if z < .1 else .95 for x, z in P_], smooth=False)
    with tint(mb, frame):
        plank(mb, R, (0, -.05, h*.52), (.045, .05, h*1.02), long=2, bev=.006); [plank(mb, R, (0, -.05, h*q), (w, .05, .04), bev=.006) for q in ((.35, .68) if C.lod < 2 else (.5,))]
    if surround:
        with tint(mb, st):
            for i in range(n): (xa, za), (xb, zb) = top[i], top[i+1]; a = math.degrees(math.atan2(zb-za, xb-xa)); L = math.hypot(xb-xa, zb-za); 
            for i in range(n):
                (xa, za), (xb, zb) = top[i], top[i+1]; L = math.hypot(xb-xa, zb-za)*1.35; a = math.degrees(math.atan2(za-zb, xa-xb))
                with put(mb, (xa+xb)/2, 0, (za+zb)/2, 0, 0, -a): stone(mb, R, -L/2, .0, L, .17, .12)
            for sg in (-1, 1): k = max(1, round((h-r)/.32)); [stone(mb, R, sg*(r+.09)-.09, (h-r)*i/k, .18, (h-r)/k, .12) for i in range(k)]
            stone(mb, R, -r-.2, -.15, w+.4, .15, .16)
def arc_stones(mb, R, r, a0, a1, z0, z1, d=.12, inward=False, skip=(), row=(.26, .4), wd=(.4, .8)):
    z = z0
    while z < z1-.08:
        h = min(R.uniform(*row), z1-z); h = z1-z if z1-z-h < .12 else h
        for q in (q_ for k_ in skip for q_ in k_[2:]):
            if z+.05 < q < z+h: h = q-z
        cut = sorted((k_[0], k_[1]) for k_ in skip if z+h > k_[2]+.03 and z < k_[3]-.03); e = [a0]+[x for c in cut for x in c]+[a1]
        for b0, b1 in zip(e[::2], e[1::2]):
            L = math.radians(b1-b0)*r; n = max(1, round(L/(R.uniform(*wd)*L3(1, 1.2, 1.9)))); W = L/n
            for i in range(n):
                a = b0+(b1-b0)*(i+.5)/n
                with put(mb, r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), 0, a+(270 if inward else 90)): stone(mb, R, -W/2*1.05, z, W*1.05, h, d)
        z += h
def sails(mb, R, L=3.6, w=1.1, cloth_='#E8D9B4', ragged=False, wood='#8A6A4C', k=4):
    """Pale di mulino nel piano XZ attorno all'origine, facce verso -Y."""
    with tint(mb, wood):
        with put(mb, 0, .25, 0, 0, 90): lathe(mb, [(.0, 0, .8), (.24, .02, 1), (.26, .4, 1), (.16, .62, 1), (0, .66, .9)], W_PAINT[0], n=L3(12, 8, 6))
        log(mb, R, (0, 0, 0), (0, 1.5, 0), .13, wob=.05)
    for q in range(k):
        with put(mb, 0, 0, 0, 0, 0, q*360/k+28):
            with tint(mb, wood):
                log(mb, R, (0, -.05, 0), (0, -.05, L), .085, .05, wob=.1); n = L3(8, 5, 3)
                for i in range(n): z = lerp(L*.24, L*.97, i/(n-1)); log(mb, R, (-w*.18, -.06, z), (w, -.06, z), .03, wob=.1, seg=1)
                for x in (w*.5, w): log(mb, R, (x, -.07, L*.22), (x, -.07, L*.99), .03, wob=.1, seg=2)
            with tint(mb, cloth_):
                g = [(L*.26, L*.95)] if not ragged else [(L*.62, L*.95)] if q % 2 else [(L*.26, L*.52)]
                for a, b in g:
                    sd = R.uniform(0, 9)
                    def f(u, v, a=a, b=b): j = (.18*n3((u*3, sd, 0), 2.) if ragged and v < .01 else 0); return Vector((lerp(.02, w*.97, u), -.135-.10*math.sin(math.pi*u)*math.sin(math.pi*v), lerp(a, b, v)+j+(.25*u if ragged and v < .01 else 0)))
                    for fl in (False, True): sheet(mb, f, L3(5, 3, 2), L3(6, 4, 2), PLASTER, lambda u, v: .86+.14*math.sin(math.pi*u), flip=fl)
    blade(mb, R, (0, .5, -.1), .1, .02, .2, 0, 0)
def plank_wall(mb, R, w, h, z0, col, top=None, step=.24):
    """Assi verticali; top(x) = altezza per i timpani."""
    with tint(mb, col):
        n = max(2, round(w/L3(step, step*1.5, step*3.2)))
        for i in range(n):
            x = w*(i+.5)/n; hh = min(top(x-w/n*.4), top(x+w/n*.4)) if top else h
            if hh > .06: plank(mb, R, (x, -.03, z0+hh/2), (w/n-.012, .06, hh), long=2, bev=.01)
def gable_tri(mb, half, zt, col, r=PLASTER):
    with tint(mb, col): mb.add([(-half, 0, 0), (half, 0, 0), (0, 0, zt)], [(0, 1, 2)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [1.]*3, smooth=False); mb.add([(-half, .03, 0), (half, .03, 0), (0, .03, zt)], [(2, 1, 0)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [.7]*3, smooth=False)
def base_ring(mb, R, x0, x1, y0, y1, h=.35, col='#B5A78F', d=.12):
    with tint(mb, col):
        for x, y, rz, w in face_sides(x0, x1, y0, y1):
            with put(mb, x, y, 0, rz): stone_field(mb, R, -.05, w+.05, -.4, h, d, row=(.24, .34), wd=(.35, .75), top_jag=.10)
def steps_stone(mb, R, y, w, n=3, rise=.18, run=.32):
    """Gradini di pietra davanti a una porta: il piu' alto finisce a y."""
    for i in range(n):
        z = rise*(n-i)
        with put(mb, 0, y-run*(i+.5), z, 0, -90): m = L3(3, 2, 1); [stone(mb, R, -w/2+w*q/m, -run/2, w/m, run, .09) for q in range(m)]
        quad(mb, [(-w/2, y-run*(i+1), -.2), (w/2, y-run*(i+1), -.2), (w/2, y-run*(i+1), z), (-w/2, y-run*(i+1), z)], PLASTER, (.62, .54, .45))
        for sg in (-1, 1): p = [(sg*w/2, y-run*(i+1), -.2), (sg*w/2, y, -.2), (sg*w/2, y, z), (sg*w/2, y-run*(i+1), z)]; quad(mb, p if sg > 0 else p[::-1], PLASTER, (.55, .48, .40))
