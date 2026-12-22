# ---------- strutture del villaggio (tavola 3)
def windmill(R):
    mb = MB(); H = 6.3; r0, r1 = 2.55, 1.70; rr = lambda z: lerp(r0, r1, z/H)
    with tint(mb, '#EDE0C6'): drum(mb, R, r0, -.0, H+.2, r1); drum(mb, R, r0*1.02, -.4, .02, r0)
    sk = [(287, 323, -1, 2.35)]
    drum_stones(mb, R, r0*1.01, -.45, 1.3, .10, skip=sk, r1=rr(1.3)); drum_stones(mb, R, rr(1.3), 1.3, 2.5, .07, keep=.55, skip=sk, r1=rr(2.5), inset=.01); drum_stones(mb, R, rr(2.9), 2.9, H, .05, keep=.10, r1=r1, inset=.02)
    with on_drum(mb, rr(1.)+.12, 305): door(mb, R, 1.05, 2.05, col='#B5703E')
    for a, z in ((300, 4.4), (205, 3.9), (60, 4.6)):
        with on_drum(mb, rr(z)+.05, a, z): arch_win(mb, R, .40, .72, lit=False)
    with on_drum(mb, rr(3.4)+.07, 345, 2.70): door(mb, R, .82, 1.72, col='#B5703E', step=False)       # uscita sul ballatoio
    zg = 2.65; ro, ri = 3.05, rr(zg)-.05; n = L3(26, 18, 12)
    for i in range(n):                                                                            # ballatoio
        a = 360*(i+.5)/n
        with on_drum(mb, (ro+ri)/2, a, zg): plank(mb, R, (0, 0, 0), (2*math.pi*ro/n*.93, ro-ri, .08), long=1)
    m = 12
    for i in range(m):
        a0, a1 = 2*math.pi*i/m, 2*math.pi*(i+1)/m; p, q = [Vector((math.cos(a)*(ro-.08), math.sin(a)*(ro-.08), zg)) for a in (a0, a1)]
        for h in (.45, .92): log(mb, R, p+Vector((0, 0, h)), q+Vector((0, 0, h)), .045, wob=.08, seg=1, ends=(0, 0))
        log(mb, R, p-Vector((0, 0, .1)), p+Vector((0, 0, 1.0)), .06, wob=.1, seg=2); log(mb, R, p-Vector((0, 0, .12)), Vector((math.cos(a0)*ri, math.sin(a0)*ri, zg-.95)), .065, wob=.1, seg=2); log(mb, R, p*1.02-Vector((0, 0, .1)), q*1.02-Vector((0, 0, .1)), .07, wob=.08, seg=1, ends=(0, 0))
    roof_face(mb, R, cone_f(r1+.55, .05, H-.05, 2.2, lambda v: (1-v)**1.08), 'shingle', '#B5603C', su=.32, sv=.28, curved=3, T=.12)
    lathe(mb, [(.16, H+2.05, .8), (.10, H+2.25, 1), (0, H+2.4, 1)], TERRA, n=8)
    log(mb, R, (0, -.5, 6.0), (0, -3.0, 6.0), .17, .14, wob=.05)
    for x, y, s_ in ((-2.35, -1.5, .3), (-1.75, -2.05, .28)): 
        with put(mb, x*1.1, y*1.1, 0): barrel(mb, R, s_, .72)
    with put(mb, -1.05, -2.75, 0, 20): crate(mb, R, .45, .35)
    return mb, [((-1.9, -1.9, -.4), (1.9, 1.9, 2.6)), ((-2.55, -1.0, -.4), (2.55, 1.0, 2.6)), ((-1., -2.55, -.4), (1., 2.55, 2.6)), ((-1.5, -1.5, 2.6), (1.5, 1.5, 8.2)), ((-2.2, -2.2, 2.55), (2.2, 2.2, 2.7)), ((-3.0, -1.2, 2.55), (3.0, 1.2, 2.7)), ((-1.2, -3.0, 2.55), (1.2, 3.0, 2.7))]
def elders_hall(R):
    mb = MB(); X, Y, F, H = 4.4, 2.7, .75, 4.15; w, st, wd = '#EBDDC0', '#CDBB98', '#8A6844'
    with tint(mb, st):
        for x, y, rz, L in face_sides(-X-.12, X+.12, -Y-.12, Y+.12):
            with put(mb, x, y, 0, rz): stone_wall(mb, R, L, F, row=(.32, .40), wd=(.6, 1.1), d=.12); [stone(mb, R, L*i/round(L/.9), F-.02, L/round(L/.9), .15, .20, y=.03) for i in range(round(L/.9))]
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, w): plaster_wall(mb, R, L, H-F, F, foot=.86)
            with tint(mb, st):
                if C.lod < 2: patch_stones(mb, R, L, H, 7, F, base=False)
                for x_ in (0, L-.4): z = F+.1; [stone(mb, R, x_-.05+(.0 if i % 2 else (.10 if x_ else 0)), F+.12+.33*i, .40, .33, .11) for i in range(10)]
            with tint(mb, wd):
                beam(mb, R, (-.05, H-.1), (L+.05, H-.1), .2, .2)
                if q % 2 == 0:
                    for x_ in (L*.30, L*.70): beam(mb, R, (x_, F), (x_, H), .22, .2)
                    beam(mb, R, (.3, 2.95), (L*.30, 2.95), .15, .15); beam(mb, R, (L*.70, 2.95), (L-.3, 2.95), .15, .15)
                    for a, b in ((.5, L*.30-.1), (L*.70+.1, L-.5)): beam(mb, R, (a, H-.2), ((a+b)/2, 3.05), .11, .12); beam(mb, R, (b, H-.2), ((a+b)/2, 3.05), .11, .12)
                else: beam(mb, R, (0, 2.75), (L, 2.75), .18, .18)
            for x_ in ((L*.15, L*.85) if q % 2 == 0 else (L*.28, L*.72)):
                with put(mb, x_, -.03, 1.25): arch_win(mb, R, .52, 1.05, st=st)
    zR = H+2.55
    for sg in (-1, 1):
        with put(mb, sg*X, 0, H, 90*sg):
            gable_tri(mb, Y, 2.35, w)
            with tint(mb, wd): beam(mb, R, (-Y, .02), (0, 2.35), .18, .2); beam(mb, R, (Y, .02), (0, 2.35), .18, .2); beam(mb, R, (-.75, 1.62), (.75, 1.62), .14, .2)
            for x_, h_, z_ in ((-.85, 1.15, -1.15), (0, 1.75, -1.15), (.85, 1.15, -1.15)):
                with put(mb, x_, -.03, z_): arch_win(mb, R, .50, h_, st=st)
    gable_roof(mb, R, -X-.55, X+.55, Y+.65, H-.35, zR, 'slate', '#54687E', sag=.08, flare=.10, su=.46, sv=.36)
    with put(mb, 0, -Y-.03, F+.12): door(mb, R, 1.45, 2.45, col='#8A5230', step=False)
    n = 5
    with tint(mb, st):
        with put(mb, 0, 0, .0): steps_stone(mb, R, -Y-.35, 1.9, n, (F+.12)/n, .34)
        for sg in (-1, 1):
            with put(mb, sg*1.15, -Y-.1, 0, 90): rows_wall(mb, R, lambda a, b: [(-2.05*(1-max(0, a-.15)/1.05) if a > .15 else -2.05, .0)], -.4, 1.05, .10, both=True, th=.28, row=(.26, .34)) if sg > 0 else None
            if sg < 0:
                with put(mb, -1.15, -Y-.1, 0, -90): rows_wall(mb, R, lambda a, b: [(0, 2.05*(1-max(0, a-.15)/1.05) if a > .15 else 2.05)], -.4, 1.05, .10, both=True, th=.28, row=(.26, .34))
    a = .62; zb = zR-.65                                                                          # campaniletto
    for x, y, rz, L in face_sides(-a, a, -a, a):
        with put(mb, x, y, 0, rz):
            with tint(mb, st): rows_wall(mb, R, lambda p, q: [(0, L)], zb, zb+1.15, .10, row=(.26, .32), wd=(.35, .6))
            with tint(mb, wd): plank(mb, R, (L/2, 0, zb+1.2), (L+.3, .2, .14)); log(mb, R, (.05, .05, zb+1.2), (.05, .05, zb+2.35), .09, wob=.05); plank(mb, R, (L/2, .05, zb+2.32), (L+.2, .16, .14)); log(mb, R, (.05, .05, zb+1.85), (.4, .05, zb+2.3), .05, wob=.05, seg=1); log(mb, R, (L-.05, .05, zb+1.85), (L-.4, .05, zb+2.3), .05, wob=.05, seg=1)
        with put(mb, 0, 0, 0, rz): roof_face(mb, R, hip_f(a+.38, a+.38, zb+2.34, 1.25, top=.04, flare=.5), 'slate', '#54687E', su=.26, sv=.24, T=.07)
    with put(mb, 0, 0, zb+1.42), tint(mb, '#E0B050', False): lathe(mb, [(.02, .62, .8), (.13, .60, 1), (.17, .35, 1), (.22, .12, 1), (.31, 0, .9), (.27, .0, .4), (0, .3, .3)], S_NAT[2], n=L3(14, 9, 6))
    log(mb, R, (-.55, 0, zb+2.1), (.55, 0, zb+2.1), .06, wob=.05); lathe(mb, [(.05, zb+3.5, .8), (.09, zb+3.62, 1), (.03, zb+3.75, 1), (0, zb+4.2, 1)], IRON, n=6)
    with put(mb, 3.4, .5, zR-1.0): round_chimney(mb, R, .40, 1.9, .32)
    lantern(mb, R, -1.15, -Y-.22, 2.6); lantern(mb, R, 1.15, -Y-.22, 2.6)
    merge(mb, bench(R), X+.15, -1.0, 0, 90, .8); merge(mb, bench(R), X+.15, 1.2, 0, 90, .8)
    flowers(mb, R, [(-2.4, -Y-.4), (-3.2, -Y-.4), (2.4, -Y-.4), (3.3, -Y-.4)], '#D9A03C')
    return mb, [((-X-.12, -Y-.12, -.4), (X+.12, Y+.12, H+.8)), ((-X, -1.3, H+.8), (X, 1.3, H+2.2)), ((-.7, -.7, H), (.7, .7, zb+3.4)), ((-1.35, -Y-2.15, -.4), (-1.05, -Y, .8)), ((1.05, -Y-2.15, -.4), (1.35, -Y, .8))]+[((-1.05, -Y-.35-.34*n, -.2), (1.05, -Y-.35, 0), 0., F+.12), ((-1.05, -Y-.36, -.2), (1.05, -Y, F+.12))]
def granary(R):
    mb = MB(); X, Y, F, H = 2.7, 1.9, 1.45, 2.25; ye, wd = '#F2B050', '#9A7040'
    for x in (-2.35, -.8, .8, 2.35):
        for y in (-1.6, 1.6):
            lathe(mb, [(.40, -.4, .5), (.38, .1, .8), (.24, .9, 1), (.22, 1.02, .9)], S_NAT[1], (x, y, 0), n=L3(12, 8, 6), wob=.12, seed=x+y); lathe(mb, [(.10, 1.0, .5), (.52, 1.05, .7), (.56, 1.14, 1), (.36, 1.30, 1), (0, 1.33, 1)], S_NAT[2], (x, y, 0), n=L3(13, 8, 6), wob=.10, seed=x*3+y)
    with tint(mb, wd):
        for y in (-Y, 0, Y): log(mb, R, (-X-.15, y, F-.06), (X+.15, y, F-.06), .14, wob=.08)
        deck(mb, R, -X-.08, X+.08, -Y-.08, Y+.08, F+.08, 'x')
    zf = F+.12
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            plank_wall(mb, R, L, H, zf, ye); k = 4 if q % 2 == 0 else 3
            with tint(mb, wd):
                for i in range(k+1): beam(mb, R, (L*i/k, zf), (L*i/k, zf+H), .17, .18)
                for z in (zf+.08, zf+H-.08): beam(mb, R, (0, z), (L, z), .17, .18)
                for i in range(k):                                                                # losanghe intagliate
                    if q == 3 and i == 1: continue
                    if q == 0 and i == 2: continue
                    c_, d_ = L*(i+.5)/k, .30; p = [(c_, zf+H*.28), (c_+d_, zf+H*.5), (c_, zf+H*.72), (c_-d_, zf+H*.5)]; [beam(mb, R, a, b, .08, .10) for a, b in zip(p, p[1:]+p[:1])]
    zE = zf+H; zR = zE+2.0
    for sg in (-1, 1):
        with put(mb, sg*X, 0, 0, 90*sg):
            with put(mb, -Y, 0, 0): plank_wall(mb, R, 2*Y, 1, zE, ye, top=lambda x: 1.85*(1-abs(x-Y)/Y))
            with tint(mb, wd): beam(mb, R, (-Y, zE), (0, zE+1.9), .17, .19); beam(mb, R, (Y, zE), (0, zE+1.9), .17, .19); beam(mb, R, (0, zE), (0, zE+1.8), .15, .17); beam(mb, R, (-1.0, zE+.85), (1.0, zE+.85), .13, .16); beam(mb, R, (-.9, zE), (-.1, zE+.8), .1, .13); beam(mb, R, (.9, zE), (.1, zE+.8), .1, .13)
    with tint(mb, '#E2C88C', False): gable_roof(mb, R, -X-.65, X+.65, Y+.75, zE-.35, zR, 'thatch', sag=.10, flare=.05, T=.24)
    with put(mb, -X-.02, 0, zf+.05, -90): door(mb, R, .85, 1.6, arch=False, col='#8A5A34', step=False)
    with put(mb, X*.25, -Y-.04, zf+.15): door(mb, R, .85, 1.55, arch=False, col='#A8703E', step=False)
    deck(mb, R, X*.25-.7, X*.25+.7, -Y-.62, -Y, F+.08); ladder(mb, R, (X*.25, -Y-1.45, -.1), (X*.25, -Y-.58, F+.35), .5)
    with put(mb, 1.75, -1.0, 0): barrel(mb, R, .30, .72)
    for x, y, s_ in ((2.4, -2.35, .42), (1.95, -2.45, .36)):
        with tint(mb, '#C9A874'): lathe(mb, [(s_*.75, 0, .6), (s_, .18, .9), (s_*.95, .45, 1), (s_*.35, .62, .8), (s_*.5, .74, 1), (0, .70, .6)], PLASTER, (x, y, 0), n=L3(12, 8, 6), wob=.12)
    return mb, [((-X-.1, -Y-.1, F), (X+.1, Y+.1, zE+.9)), ((X*.25-.7, -Y-.62, F), (X*.25+.7, -Y, F+.12))]+[((x-.36, y-.36, -.4), (x+.36, y+.36, F)) for x in (-2.35, -.8, .8, 2.35) for y in (-1.6, 1.6)]
def dovecote(R):
    mb = MB(); H, r0, r1 = 6.8, 1.90, 1.74; rr = lambda z: lerp(r0, r1, z/H)
    with tint(mb, '#EADBB8'): drum(mb, R, r0, -.4, H+.1, r1)
    sk = [(262-18, 262+18, -1, 2.2)]; drum_stones(mb, R, r0, -.45, .5, .09, skip=sk); drum_stones(mb, R, rr(1), .5, H-.4, .05, keep=.16, skip=sk, r1=r1, inset=.015)
    with on_drum(mb, r0+.03, 262): door(mb, R, 1.0, 1.95, col='#8E5E3C')
    for j, z in enumerate((2.75, 3.65, 4.55, 5.45)):
        n = 8
        for i in range(n):
            a = 262+45*i+22.5*(j % 2)
            with on_drum(mb, rr(z)+.045, a, z):
                P_ = [(-.13, 0), (.13, 0)]+[(.13*math.cos(math.pi*q/5), .20+.13*math.sin(math.pi*q/5)) for q in range(6)]
                with tint(mb, '#3A2E2A'): mb.add([(x, -.012, y_) for x, y_ in P_], [tuple(range(8))], [uv(PLASTER, .5, .5)]*8, [1.]*8, smooth=False)
                with tint(mb, '#D6C49C'): stone(mb, R, -.20, -.10, .40, .09, .16); [stone(mb, R, sg*.17-.045, 0, .09, .22, .07) for sg in (-1, 1)] if C.lod < 2 else None
    drum_stones(mb, R, r1+.02, 6.05, 6.25, .10, row=(.2, .2), wd=(.4, .6)); n = L3(20, 14, 8)
    with tint(mb, '#D6C49C'):
        for i in range(n):
            with on_drum(mb, r1+.02, 360*i/n, 6.35): stone(mb, R, -.10, 0, .20, .28, .22)
        drum_stones(mb, R, r1+.20, 6.62, 6.86, .10, row=(.24, .24), wd=(.45, .6)); lathe(mb, [(r1, 6.62, .6), (r1+.22, 6.62, .7), (r1+.22, 6.86, 1)], PLASTER, n=L3(24, 14, 9))
    roof_face(mb, R, cone_f(r1+.62, .05, 6.72, 3.1, lambda v: (1-v)**1.22), 'slate', '#5A8A84', su=.30, sv=.24, curved=3, T=.12)
    with tint(mb, '#D9CBB0'): lathe(mb, [(.10, 9.65, .7), (.07, 9.8, .9), (.17, 9.92, 1), (.17, 10.05, 1), (0, 10.17, 1)], PLASTER, n=L3(10, 8, 6))
    for x, y in ((-2.7, -1.0), (2.45, -1.6)): log(mb, R, (x, y, -.3), (x, y, .95), .055, wob=.15); log(mb, R, (x-.35, y, .95), (x+.35, y+.05, .95), .04, wob=.1)
    ivy(mb, R, lambda u, v: (lambda a, z: ((math.cos(a)*(rr(z)+.05), math.sin(a)*(rr(z)+.05), z), (math.cos(a), math.sin(a), .1)))(math.radians(292+34*u), 3.6*v**1.4*(.4+.6*abs(math.sin(u*8)))), 240, .15)
    flowers(mb, R, [(1.9, -1.35), (2.3, -.6)], '#EAD9A0')
    return mb, [((-1.35, -1.35, -.4), (1.35, 1.35, 9.0)), ((-1.9, -.75, -.4), (1.9, .75, 6.8)), ((-.75, -1.9, -.4), (.75, 1.9, 6.8))]
def washhouse(R):
    mb = MB(); X, Y, H = 3.1, 2.0, 2.45; P_ = [(sx*X, sy*Y) for sx in (-1, 1) for sy in (-1, 1)]+[(0, Y)]
    for x, y in P_:
        log(mb, R, (x, y, -.4), (x, y, H), .18, .16, wob=.12); 
        with put(mb, x, y, -.15): boulder(mb, R, (0, 0, 0), (.62, .58, .34), .1)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (abs(x+dx*.1) <= X and dx) or (abs(y+dy*.1) <= Y and dy and x): log(mb, R, (x, y, H-.75), (x+dx*.65, y+dy*.65, H), .08, wob=.1, seg=2)
    for y in (-Y, Y): log(mb, R, (-X-.35, y, H+.08), (X+.35, y, H+.08), .15, wob=.1)
    for x in (-X, 0, X):
        log(mb, R, (x, -Y-.1, H+.20), (x, Y+.1, H+.20), .13, wob=.1); log(mb, R, (x, 0, H+.2), (x, 0, H+1.05), .09, wob=.1)
        for sg in (-1, 1): log(mb, R, (x, sg*(Y+.1), H+.15), (x, 0, H+1.10), .10, wob=.1); log(mb, R, (x, sg*.95, H+.2), (x, 0, H+.8), .06, wob=.1, seg=2)
    with tint(mb, '#D9BE86', False): gable_roof(mb, R, -X-.6, X+.6, Y+.6, H+.10, H+1.30, 'thatch', sag=.06, T=.2)
    bx, by, bh = 2.25, 1.10, .82
    for q, (x, y, rz, L) in enumerate(face_sides(-bx, bx, -by, by)):
        with put(mb, x, y, 0, rz):
            hs = [L*.22, L*.5, L*.78] if q % 2 == 0 else [L*.5]
            def sp(a, b, hs=hs, L=L):
                if b > .50 or a < 0: return [(-.05, L+.05)]
                e = [-.05]+[q_ for h in hs for q_ in (h-.24, h+.24)]+[L+.05]; return list(zip(e[::2], e[1::2]))
            rows_wall(mb, R, sp, -.3, bh-.14, .10, row=(.24, .30), wd=(.35, .7)); k = round(L/.65); [stone(mb, R, L*i/k-.06, bh-.14, L/k+.02, .17, .16, y=.06) for i in range(k)]
            for h in hs: quad(mb, [(h-.26, .10, 0), (h+.26, .10, 0), (h+.26, .10, .52), (h-.26, .10, .52)], DARK, 1.)
            quad(mb, [(L, .26, bh-.4), (0, .26, bh-.4), (0, .26, bh-.02), (L, .26, bh-.02)], PLASTER, (.6, .52, .44))
    with tint(mb, '#A9C2B8'): sheet(mb, lambda u, v: Vector((lerp(-bx+.2, bx-.2, u), lerp(-by+.2, by-.2, v), bh-.16+.012*math.sin(u*31+v*9))), L3(12, 6, 2), L3(8, 4, 2), PLASTER, lambda u, v: .85+.15*n3((u*7, v*5, 0), 1.), lambda u, v: (.3+.3*u, .4+.2*v))
    with put(mb, 0, 0, bh-.02): quad(mb, [(-.10, -by, 0), (.10, -by, 0), (.10, by, 0), (-.10, by, 0)], S_NAT[1], 1.)
    for (x0, y0, x1, y1), cs in (((-X, -Y, -X, Y), ('#E9DEC4', '#8FA9A8')), ((X, -Y, X, Y), ('#D9B48C', '#E9DEC4', '#8FA9A8')), ((0, Y, X, Y), ('#E9DEC4', '#C98A6A'))):
        log(mb, R, (x0, y0, 1.95), (x1, y1, 1.95), .012, wob=0, seg=1); [None for _ in ()]
        for i, c_ in enumerate(cs):
            t = (i+1)/(len(cs)+1)
            with put(mb, lerp(x0, x1, t), lerp(y0, y1, t), 1.95, 90 if x0 == x1 else 0): cloth(mb, R, .62, R.uniform(.6, .85), c_, .06)
    merge(mb, basket(R, .3, .26), -1.6, -by-.55); merge(mb, basket(R, .26, .22), -1.95, -.8, bh); 
    with put(mb, -2.75, -.95, 0): barrel(mb, R, .28, .62, '#7FA9B0')
    with put(mb, 1.5, -by-.62, 0): plank(mb, R, (0, 0, .36), (.7, .30, .07)); [log(mb, R, (s_*.25, 0, -.05), (s_*.25, 0, .34), .05, wob=.1, seg=1) for s_ in (-1, 1)]
    merge(mb, pot(R, 1.1), 1.9, .85, bh)
    for i in range(L3(26, 14, 7)): x, y = R.uniform(-X-.4, X+.4), R.choice((-1, 1))*R.uniform(by+.35, Y+.5); boulder(mb, R, (x, y, -.12), (R.uniform(.45, .8), R.uniform(.4, .65), .17), .08) if C.lod < 2 else None
    return mb, [((-bx-.1, -by-.1, -.4), (bx+.1, by+.1, bh))]+[((x-.2, y-.2, -.4), (x+.2, y+.2, H)) for x, y in P_]
def post_mill(R):
    mb = MB(); X, Y, F, H = 1.45, 1.75, 2.55, 3.0; bl, wd = '#86A9B0', '#7C6248'
    with tint(mb, wd):
        log(mb, R, (0, 0, -.4), (0, 0, F+.3), .34, .30, wob=.10)
        for a in (45, 135, 225, 315):
            c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); log(mb, R, (c_*1.75, s_*1.75, -.4), (c_*1.05, s_*1.05, F), .15, wob=.12); log(mb, R, (c_*1.6, s_*1.6, .35), (0, 0, 1.75), .10, wob=.1)
        q = [Vector((math.cos(math.radians(a))*1.42, math.sin(math.radians(a))*1.42, 1.15)) for a in (45, 135, 225, 315)]; [log(mb, R, a, b, .11, wob=.1) for a, b in zip(q, q[1:]+q[:1])]
        for x in (-X, 0, X): log(mb, R, (x, -Y-.25, F-.02), (x, Y+1.05, F-.02), .13, wob=.08)
        deck(mb, R, -X-.05, X+.05, -Y-.05, Y+1.0, F+.12)
    zf = F+.15
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            plank_wall(mb, R, L, H, zf, bl if q % 2 == 0 else '#7A9CA6', step=.26)
            with tint(mb, wd):
                for x_ in (0, L): beam(mb, R, (x_, zf), (x_, zf+H), .19, .19)
                beam(mb, R, (0, zf+.08), (L, zf+.08), .16, .18); beam(mb, R, (0, zf+H-.08), (L, zf+H-.08), .16, .18)
                if q % 2: beam(mb, R, (.1, zf+.2), (L-.1, zf+H-.2), .12, .12)
    zE = zf+H; zR = zE+1.75
    for y, rz in ((-Y, 0), (Y, 180)):
        with put(mb, 0, y, 0, rz):
            with put(mb, -X, 0, 0): plank_wall(mb, R, 2*X, 1, zE, bl, top=lambda x: 1.60*(1-abs(x-X)/X))
            with tint(mb, wd): beam(mb, R, (-X, zE), (0, zE+1.65), .16, .18); beam(mb, R, (X, zE), (0, zE+1.65), .16, .18)
    with put(mb, 0, 0, 0, 90): gable_roof(mb, R, -Y-.45, Y+.45, X+.42, zE-.30, zR, 'shingle', '#8E8266', sag=.12, flare=.1, su=.36, sv=.32)
    with put(mb, X+.02, .3, zf+1.6, 90): win(mb, R, .42, .5)
    with put(mb, .0, -Y-.03, zf+.25): door(mb, R, .8, 1.3, arch=False, col='#6E8E94', step=False)
    with put(mb, 0, Y+.02, zf, 180): door(mb, R, .85, 1.75, arch=False, col='#8A6A4C', step=False)
    log(mb, R, (0, 0, 5.15), (0, -Y-.55, 5.15), .16, .13, wob=.05)
    rail(mb, R, (-X, Y+.98, F+.15), (-.55, Y+.98, F+.15), .9, 1); rail(mb, R, (.55, Y+.98, F+.15), (X, Y+.98, F+.15), .9, 1); stair(mb, R, (0, Y+3.35, 0), (0, Y+.95, F+.12), .95, rails=(-1, 1))
    for x, y in ((-1.95, -1.4), (1.75, -1.75)):
        with put(mb, x, y, 0): barrel(mb, R, .28, .68)
    with put(mb, .3, -2.4, 0, 12): [plank(mb, R, (R.uniform(-.2, .2), .22*i, .05+.03*(i % 2)), (2.4, .20, .06), Matrix.Rotation(R.uniform(-.12, .12), 4, 'Z')) for i in range(4)]
    return mb, [((-X-.05, -Y-.05, F), (X+.05, Y+.05, zE+.9)), ((-X, Y, F), (X, Y+1.0, F+.15)), ((-.35, -.35, -.4), (.35, .35, F))]+[((sx*1.3-.3, sy*1.3-.3, -.4), (sx*1.3+.3, sy*1.3+.3, .9)) for sx in (-1, 1) for sy in (-1, 1)]+[((-.5, Y+.95+2.4*k/11, -.1), (.5, Y+.95+2.4*(k+1)/11, F*(1-k/11))) for k in range(11)]
def coils(mb, pr, z0, h, k, n, rep, d):
    """Cordoni di paglia sovrapposti su un profilo pr(t), t = 0 in basso e 1 in cima."""
    with tint(mb, '#D9BE98', False): lathe(mb, [p for i in range(k) for p in ((pr(i/k), z0+h*i/k, .50), (pr((i+.25)/k)+d, z0+h*(i+.25)/k, .95), (pr((i+.6)/k)+d*1.1, z0+h*(i+.6)/k, 1.12), (pr((i+.98)/k), z0+h*(i+.98)/k, .62))]+[(0, z0+h+d*.4, .9)], THATCH, n=n, rep=rep)
def skep(mb, R, r=.30, h=.62):
    """Arnia di paglia intrecciata a cordoni, bocca verso -Y."""
    coils(mb, lambda t: r*(1.02-.14*(1-t)**2)*max(0, 1-t**2.6)**.55, 0, h, L3(9, 5, 3), L3(16, 10, 6), 3, .026)
    with put(mb, 0, -r*.98-.024, .035): quad(mb, [(-.055, 0, 0), (.055, 0, 0), (.045, .004, .085), (-.045, .004, .085)], DARK, 1.)
def apiary(R):
    mb = MB(); r, t, H = 3.5, .85, 1.30; a0, a1 = -12, 192; A = [(a, a+17) for a in (4, 26, 48, 115, 137, 159)]; sk = [(a, b, z0, z1) for a, b in A for z0, z1 in ((.25, .92),)]
    M = lambda rad, a, z: Vector((math.cos(math.radians(a))*rad, math.sin(math.radians(a))*rad, z)); n = L3(26, 16, 10)
    for rad, inw in ((r, True), (r+t, False)): sheet(mb, lambda u, v: M(rad, lerp(a0, a1, u), lerp(-.4, H, v)), n, 1, PLASTER, (.40, .33, .28), lambda u, v: (tri_wave(u*5), v), flip=not inw) if not inw else None
    with tint(mb, '#C2B49C'):
        arc_stones(mb, R, r, a0, a1, -.4, H, .10, True, sk, row=(.24, .32), wd=(.32, .6)); arc_stones(mb, R, r+t, a0, a1, -.4, H, .11, False, row=(.26, .38), wd=(.4, .8))
        for a, s_ in ((a0, -1), (a1, 1)):
            p = M(r+t/2, a, 0)
            with put(mb, p.x, p.y, 0, a if s_ < 0 else a+180): stone_field(mb, R, -t/2, t/2, -.4, H, .11, row=(.26, .36), wd=(.35, .5))
    sheet(mb, lambda u, v: M(r+.02+(.42 if any(p < lerp(a0, a1, u) < q for p, q in A) else 0), lerp(a0, a1, u), lerp(-.4, H, v)), n*3, 1, PLASTER, (.34, .27, .22), lambda u, v: (tri_wave(u*5), v), flip=True)
    for a, b, z0, z1 in sk:                                                                       # arnie di paglia nelle nicchie
        p = M(r+.12, (a+b)/2, z0); 
        with put(mb, p.x, p.y, p.z): 
            with put(mb, 0, 0, 0, (a+b)/2+270): plank(mb, R, (0, .1, -.02), (.98, .6, .07)); plank(mb, R, (0, -.05, z1-z0+.05), (1.05, .2, .10))
            coils(mb, lambda t: .27*(1.02-.14*(1-t)**2)*max(0, 1-t**2.6)**.55, .02, .54, L3(7, 4, 3), L3(14, 9, 6), 3, .022)
            q_ = M(-.285, (a+b)/2, .10); quad(mb, [q_+Vector(( math.sin(math.radians((a+b)/2))*s_*.05, -math.cos(math.radians((a+b)/2))*s_*.05, z_)) for s_, z_ in ((-1, 0), (1, 0), (1, .08), (-1, .08))], DARK, 1.); quad(mb, [q_+Vector(( math.sin(math.radians((a+b)/2))*s_*.05, -math.cos(math.radians((a+b)/2))*s_*.05, z_)) for s_, z_ in ((-1, .08), (1, .08), (1, 0), (-1, 0))], DARK, 1.)
    turf(mb, R, lambda u, v: M(lerp(r-.22, r+t+.22, v), lerp(a0-2, a1+2, u), H+.02+.26*math.sin(math.pi*v)**.6), n, L3(5, 4, 2), 95, (.18, .42))
    sheet(mb, lambda u, v: M(r-.22, lerp(a0-2, a1+2, u), H+.03-.14*v), n, 1, THATCH, .7, lambda u, v: (tri_wave(u*8), .4), flip=False)
    fp = [M(r+t*R.uniform(.2, .8), R.uniform(a0+4, a1-4), 0) for _ in range(9)]
    with put(mb, 0, 0, H+.2): flowers(mb, R, [(p.x, p.y) for p in fp], '#F0C23C')
    flowers(mb, R, [(-4.5, -.9), (-4.7, -.2), (4.5, -.9), (4.7, .1), (-4.2, -1.2), (4.2, -1.3), (-2.6, .2), (2.6, .3)], '#F0C23C')
    with put(mb, 0, .85, 0):                                                                      # casetta del mielaio
        rh = 1.30; n = L3(26, 16, 9); T_ = L3(13, 8, 5); pr = lambda t: rh*(1.06-.10*(1-t)**3)*max(0, 1-t**2.5)**.55            # grande cupola di paglia a cordoni, come un'arnia
        coils(mb, pr, -.05, 2.75, L3(16, 9, 5), n, 6, .055); coils(mb, lambda t: .20*(1-t**3)**.5, 2.60, .42, L3(4, 2, 1), L3(12, 8, 6), 2, .03)
        with put(mb, 0, -rh-.02, 0):
            with tint(mb, '#8A6440'): log(mb, R, (-.52, -.03, -.1), (-.50, .02, 1.42), .085, wob=.1); log(mb, R, (.52, -.03, -.1), (.50, .02, 1.42), .085, wob=.1); log(mb, R, (-.70, -.06, 1.45), (.70, -.06, 1.47), .10, wob=.1)
            door(mb, R, .80, 1.38, col='#B0703C', stones=False, arch=False)
        for a in (215, 325):
            with on_drum(mb, rh*1.0+.05, a, .75): win(mb, R, .34, .40, lit=True, shutters=None)
    for a in (118, 131, 144, 157, 170):                                                           # cinque arnie in fila sul muretto, a sinistra
        p = M(r+t*.45, a, H+.17)
        with put(mb, p.x, p.y, p.z, a+90): plank(mb, R, (0, 0, .02), (.74, .66, .07)); skep(mb, R, .29, .62)
    with put(mb, 2.15, -.75, 0, -8):
        for y in (-.18, .10): plank(mb, R, (0, y, .66), (1.25, .27, .07))
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (sx*.5, sy*.2-.04, -.05), (sx*.47, sy*.17-.04, .64), .045, wob=.1, seg=1)
        merge(mb, pot(R, 1.15), .35, 0, .69); merge(mb, basket(R, .22, .2), -.25, 0, .69); heap(mb, R, -.25, 0, .80, .2, .2, '#F0B23C', 5, .10)
    merge(mb, basket(R, .26, .24), -1.45, -.3); merge(mb, pot(R, 1.0), -2.3, -.95)
    B = []
    for i in range(12): p, q = M(r-.05, a0+(a1-a0)*i/12, 0), M(r+t+.05, a0+(a1-a0)*(i+1)/12, 0); p2, q2 = M(r+t+.05, a0+(a1-a0)*i/12, 0), M(r-.05, a0+(a1-a0)*(i+1)/12, 0); xs, ys = [k.x for k in (p, q, p2, q2)], [k.y for k in (p, q, p2, q2)]; m = .12; B.append(((min(xs)+m, min(ys)+m, -.4), (max(xs)-m, max(ys)-m, H+.2)))
    return mb, B+[((-1.25, -.35, -.3), (1.25, 2.1, 2.2)), ((1.5, -1.15, 0), (2.8, -.35, .7))]
def ruined_tower(R):
    mb = MB(); A, H, t = 2.35, 7.2, .62; g = '#B0A08E'
    jag = lambda x, z, s_: .28*n3((x, z*1.3, s_), 1.7)
    prof = [lambda a, b: [(0, max(1.45, 3.5-.62*max(0, b-1.2))+jag(0, b, 1))] if b > 2.4 else [(0, 1.05), (1.95, max(2.0, 3.7-.62*max(0, b-.4))+jag(0, b, 1))],                      # fronte: porta e bordo rotto a destra
            lambda a, b: [(min(4.0, max(.0, .95*b-.4))+jag(1, b, 2) if b > .5 else .25, 2*A)],                                     # destra: sale verso il fondo
            lambda a, b: [(0, 2*A)] if b < 5.6 else [(max(0, 1.6*(b-5.6))+jag(2, b, 3), 2*A)],
            lambda a, b: [(0, 2*A)] if not 3.6 < (a+b)/2 < 4.8 else [(0, 2.05), (2.65, 2*A)]]
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -A, A)):
        with put(mb, x, y, 0, rz), tint(mb, g): rows_wall(mb, R, prof[q], -.4, H if q != 1 else 6.2, .11, row=(.28, .42), wd=(.45, 1.0), back_=(.4, .36, .33), both=True, th=t)
    with put(mb, -A+1.5, -A, 0):
        for i in range(L3(9, 7, 5)):
            n = L3(9, 7, 5); a = 180*(i+.5)/n; ww = math.pi*.62/n
            with put(mb, .47*math.cos(math.radians(a)), .0, 1.72+.47*math.sin(math.radians(a)), 0, 0, 90-a), tint(mb, g): stone(mb, R, -ww/2, 0, ww, .26, .18)
        quad(mb, [(-.5, .35, -.1), (.5, .35, -.1), (.5, .35, 2.3), (-.5, .35, 2.3)], DARK, 1.)
    with tint(mb, '#8A6A4C'):                                                                     # solai e scale sfondati
        for z in (2.55, 4.85):
            for y in (-.6, .5, 1.5): log(mb, R, (-A+.3, y, z), (lerp(1.7, .4, (z-2.5)/2.4)+R.uniform(-.4, .3), y, z-.05), .10, wob=.15)
            deck(mb, R, -A+.6, -.2 if z > 3 else .4, -.9, A-.6, z+.12, 'y')
        stair(mb, R, (1.45, .1, .15), (.0, 1.35, 2.65), .75, rails=()); stair(mb, R, (.9, 1.45, 2.65), (-.5, 1.35, 4.95), .7, rails=())
        for x, y, h in ((.6, -.6, 6.9), (1.35, 1.2, 6.2), (-.3, .3, 7.0)): log(mb, R, (x, y, -.2), (x+.08, y, h), .09, .06, wob=.2)
        log(mb, R, (.6, -.6, 5.6), (1.4, 1.2, 5.5), .07, wob=.2); log(mb, R, (-.3, .3, 6.3), (.65, -.6, 6.2), .07, wob=.2); log(mb, R, (2.9, -2.7, .0), (1.7, -.9, 1.9), .09, wob=.2); log(mb, R, (3.2, -1.9, .0), (2.0, -.6, 1.4), .08, wob=.2)
    with tint(mb, g):
        for i in range(L3(30, 17, 8)): d = R.random(); a = math.radians(R.uniform(-75, -15)); s_ = R.uniform(.28, .75)*(1.1-d*.4); boulder(mb, R, (1.0+math.cos(a)*(1.0+1.9*d), -1.0+math.sin(a)*(1.0+1.7*d), -.12), (s_*1.3, s_, s_*.8), .14)
    turf(mb, R, lambda u, v: Vector((lerp(-A-.15, 1.0, u), lerp(-A-.12, -A+t+.25, v) , H-.02+.22*math.sin(math.pi*v)-.2*max(0, u-.6))), 6, 4, 110, (.16, .4)) if False else None
    turf(mb, R, lambda u, v: Vector((lerp(-A-.15, -A+1.9, u), lerp(-A-.12, A+.12, v), H-.02+.32*math.sin(math.pi*u)*math.sin(math.pi*v)**.5+.05*n3((u*4, v*6, 0), 1.))), L3(8, 5, 3), L3(12, 8, 4), 70, (.16, .42))
    sheet(mb, lambda u, v: Vector((lerp(-A+.05, -A+1.88, u), lerp(-A+.05, A-.05, v), H-.16)), 1, 1, PLASTER, (.35, .29, .24), flip=True)
    tree(mb, R, -A+.95, -.2, H+.1, 2.2, .95, 620)
    ivy(mb, R, lambda u, v: ((-A+.3+u*1.0*(1-v*.3), -A-.13, 5.6*v**1.2*(.35+.65*abs(math.sin(u*6+1)))), (0, -1, .1)), 300, .17); ivy(mb, R, lambda u, v: ((A+.13, lerp(.2, A, u), 4.0*v*abs(math.sin(u*5+.6))), (1, 0, .1)), 240, .17); ivy(mb, R, lambda u, v: ((-A-.13, lerp(-A, A, u), 5.5*v*abs(math.sin(u*7+.4))), (-1, 0, .1)), 260, .17)
    tufts(mb, R, [(R.uniform(-3, 3.6), R.uniform(-3.6, -2.6)) for _ in range(12)])
    return mb, [((-A-.1, -A-.1, -.4), (-A+t, A+.1, H)), ((-A, A-t, -.4), (A+.1, A+.1, 5.8)), ((A-t, .3, -.4), (A+.1, A, 5.)), ((A-t, -1.2, -.4), (A+.1, .3, 1.6)), ((-A, -A-.1, -.4), (-1.25, -A+t, H)), ((-.45, -A-.1, -.4), (.9, -A+t, 4.)), ((-1.3, -A, 2.3), (-.45, -A+t, 6.)), ((-A, -1.0, 2.5), (.1, A, 2.72)), ((.9, -3.2, -.3), (2.9, -1.6, .5))]
def mill_sails(R): mb = MB(); sails(mb, R, 3.55, 1.05); return mb, []
def post_mill_sails(R): mb = MB(); sails(mb, R, 3.7, .95, '#D9CDB0', True, '#7C6248'); return mb, []
STRUCT = {"windmill_stone": windmill, "windmill_stone_sails": mill_sails, "elders_hall": elders_hall, "granary": granary, "dovecote": dovecote, "washhouse": washhouse, "windmill_wood": post_mill, "windmill_wood_sails": post_mill_sails, "apiary": apiary, "ruined_tower": ruined_tower}
HUBS = {"windmill_stone": (0, -3.25, 6.0), "windmill_wood": (0, -2.65, 5.15)}     # mozzo delle pale, coordinate Blender
