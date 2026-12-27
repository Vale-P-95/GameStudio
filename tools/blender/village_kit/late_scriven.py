# ---------- Scrivenhold, tavola 07 (viale): galleria coperta lunga, palazzi con un piano in piu' e orologio della torre della Cancelleria.
_sv_src = open(f"{HERE}/avenue.py").read()
_sv_src = _sv_src[_sv_src.index("def palazzo(kind, salt=0):"):_sv_src.index("def sky_gallery(R):")]
exec(compile(_sv_src.replace("def palazzo(kind, salt=0):", "def sv_high_palazzo(kind, salt=0):").replace("range(3)", "range(len(F)-1)").replace("R.random() < .72", "R.random() < .92").replace(".get(kind, AFL)", ".get(kind, (3.7, 6.9, 10.0, 13.1, 16.1))").replace("(4.4, 8.0, 11.5, 14.9)", "(4.4, 7.9, 11.3, 14.6, 17.6)"), "sv_high_palazzo", "exec"), globals())


def sv_prism(mb, P, y0, y1, k=1., c=0., both=False):
    """Pezzo pieno: poligono convesso P in (x, z), antiorario visto da -Y, tirato da y0 a y1. c = smusso in luce sulla faccia verso -Y (e su quella opposta con both)."""
    n = len(P); mx, mz = sum(p[0] for p in P)/n, sum(p[1] for p in P)/n; vs, us, cs, F = [], [], [], []; s0 = P[0][0]*.37+P[0][1]*.61
    def face(ps, ks): m = len(vs); F.append(tuple(range(m, m+len(ps)))); vs.extend(ps); us.extend(uv(PLASTER, tri_wave(p[0]*.45+p[1]*.21+s0), tri_wave(p[2]*.5+p[1]*.4+s0)) for p in ps); cs.extend(k*q for q in ks)
    c = c if C.lod == 0 else 0.; O = []
    for p in P: d = math.hypot(p[0]-mx, p[1]-mz); q = 1-min(.4, 1.5*c/max(.01, d)); O.append((mx+(p[0]-mx)*q, mz+(p[1]-mz)*q))
    for y, sg in ((y0, 1), (y1, -1)):
        b = c if sg > 0 or both else 0.; f = [(a, y, z) for a, z in (O if b else P)]; face(f if sg > 0 else f[::-1], [.98]*n)
        if not b: continue
        for i in range(n):
            j = (i+1) % n; (ax, az), (bx, bz) = P[i], P[j]; lit = .92+.34*(bx-ax < 0)-.34*(bx-ax > 0)*min(1, abs(bx-ax)/max(.01, abs(bz-az)+abs(bx-ax))*1.4); q = [(ax, y+sg*c, az), (bx, y+sg*c, bz), (O[j][0], y, O[j][1]), (O[i][0], y, O[i][1])]; face(q if sg > 0 else q[::-1], [lit]*4)
    a, b = y0+c, y1-(c if both else 0.)
    for i in range(n):
        (ax, az), (bx, bz) = P[i], P[(i+1) % n]; up = (ax-bx)/max(.01, math.hypot(bx-ax, bz-az)); face([(ax, b, az), (bx, b, bz), (bx, a, bz), (ax, a, az)], [.80+.28*max(0, up)-.24*max(0, -up)]*4)
    mb.add(vs, F, us, cs, smooth=False)
def sv_box(mb, x0, x1, y0, y1, z0, z1, k=1., c=0., both=False): sv_prism(mb, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, k, c, both)
def sv_bar(mb, a, b, w, h, y, k=1.):
    """Legno squadrato nel piano XZ da a a b: spessore w lungo Y, altezza h."""
    d = Vector((b[0]-a[0], b[1]-a[1])); d.normalize(); n = Vector((-d.y, d.x))*h/2; sv_prism(mb, [(a[0]-n.x, a[1]-n.y), (b[0]-n.x, b[1]-n.y), (b[0]+n.x, b[1]+n.y), (a[0]+n.x, a[1]+n.y)], y-w/2, y+w/2, k, .015 if C.lod == 0 else 0., True)


def sv_long_gallery(R):
    """Galleria coperta del viale (tavola 07): mezzo arco di conci teso che esce dal muro verso -Y, corridoio con sei finestre, loggia in punta oltre la pietra.
    Il peso: tavolato e travetti -> tre volute di pietra e due saettoni -> testa dell'arco -> ghiera -> peduccio a gradoni nel muro del palazzo.
    Origine a terra sulla linea del muro; imposta a 5 m, piano a 13 m (il quarto piano dei palazzi alti), colmo a 18,6 m, punta a 13,6 m dal muro."""
    mb = MB(); Q = random.Random(7); hw, L, F, H, Lc = 1.9, 13.6, 13.0, 15.62, 10.6
    ax0, ax1, z0, zc, zb, th = .9, 10.5, 5.0, 11.80, 12.35, .52                                       # arco: imposta, chiave, piede della cornice, altezza dei conci
    def arc(s, d=0.):                                                                               # quarto d'ellisse; d = distanza verso l'estradosso
        t = s*math.pi/2; A, B = ax1-ax0, zc-z0; n = Vector((-math.cos(t)/A, math.sin(t)/B)).normalized(); return (ax1-A*math.cos(t)+n.x*d, z0+B*math.sin(t)+n.y*d)
    fine = [arc(i/240) for i in range(241)]; run = [0.]; [run.append(run[-1]+math.dist(a, b)) for a, b in zip(fine, fine[1:])]
    cut = lambda n: [min(range(241), key=lambda i: abs(run[i]-run[-1]*k/n))/240 for k in range(n+1)]   # conci lunghi uguali
    ext = [arc(i/240, th+.06) for i in range(241)]; reach = lambda z: max([x for x, q in ext if q <= z] or [0])
    N = L3(22, 22, 11); S = cut(N); tone = [Q.choice((.90, .97, 1.03, 1.09)) for _ in range(400)]
    with put(mb, 0, 0, 0, -90):                                                                     # da qui x corre lungo la galleria, -y e +y sono i due fianchi
        for k, (a, b) in enumerate(zip(S, S[1:])):
            e = tone[k*22//N]; w = .03*(k % 2); P_ = [arc(a), arc(b), arc(b, th), arc(a, th)]; X_ = [arc(a, th), arc(b, th), arc(b, th+.12), arc(a, th+.12)]
            for sg in (-1, 1):
                y0, y1 = sorted((sg*(hw+.07+w), sg*(hw-.52)))
                with tint(mb, HS3 if k % 2 else HS): sv_prism(mb, P_, y0, y1, e, .035, True)
                with tint(mb, HS3): sv_prism(mb, X_, *sorted((sg*(hw+.17), sg*(hw-.3))), 1.04)
            with tint(mb, '#5E6674'):                                                               # intradosso a file di conci, rientrato fra le due costole
                q = [arc(a, .13), arc(b, .13), arc(b, .40), arc(a, .40)]; m = (-hw+.5, (-.35, .35)[k % 2], hw-.5) if C.lod == 0 else (-hw+.5, hw-.5)
                for i, (u, v) in enumerate(zip(m, m[1:])): sv_prism(mb, q, u+.012, v-.012, tone[60+2*k+i]*1.02)
        rows = 16
        for r_ in range(rows):                                                                      # fianchi: corsi di conci fra ghiera e cornice, un palmo dietro la ghiera
            a, b = lerp(z0, zb, r_/rows), lerp(z0, zb, (r_+1)/rows); x1 = reach(b)
            if x1 < .80: continue
            for sg in (-1, 1):
                qs = lambda u, v, y, g=0.: ([(u+g, -y, a+g), (v-g, -y, a+g), (v-g, -y, b-g), (u+g, -y, b-g)] if sg < 0 else [(v-g, y, a+g), (u+g, y, a+g), (u+g, y, b-g), (v-g, y, b-g)])
                with tint(mb, HS2): quad(mb, qs(0, x1, hw-.12), PLASTER, .46 if C.lod < 2 else (.80, .87)[r_ % 2], None if C.lod < 2 else [(.2, .2+.03*r_), (.5, .2+.03*r_), (.5, .24+.03*r_), (.2, .24+.03*r_)])
                if C.lod == 2: continue
                W = random.Random(r_*2+(sg > 0)); x = .62; X_ = [x]
                while x < x1-.5: x += W.uniform(.7, 1.15); X_.append(min(x, x1))
                for u, v in zip(X_, X_[1:]):
                    if v-u < .06: continue
                    with tint(mb, W.choice((HS, HS2, HS2, HS3))): sv_prism(mb, [(u+.01, a+.01), (v-.01, a+.01), (v-.01, b-.01), (u+.01, b-.01)], *((-hw+.045, -hw+.14) if sg < 0 else (hw-.14, hw-.045)), W.choice((.86, .92, .97, 1.02)), .03, True) if C.lod == 0 else quad(mb, qs(u, v, hw-.05, .014), PLASTER, W.choice((.86, .92, .97, 1.02)))
        for i in range(12):                                                                         # cantonale contro il muro del palazzo: porta il fianco fino al peduccio
            a, b = lerp(z0, zb, i/12), lerp(z0, zb, (i+1)/12)
            for sg in (-1, 1):
                if C.lod == 2:                                                                      # da lontano: solo la faccia e il risvolto
                    x_ = .86 if i % 2 else .62; y_ = hw+.02; f_ = [(0, -y_, a), (x_, -y_, a), (x_, -y_, b), (0, -y_, b)]; g_ = [(x_, -y_, a), (x_, -hw+.12, a), (x_, -hw+.12, b), (x_, -y_, b)]
                    with tint(mb, HS3 if i % 2 else HS): [quad(mb, q if sg < 0 else [(x, -y, z) for x, y, z in q][::-1], PLASTER, tone[200+i]*k_, [(.3, .3), (.5, .3), (.5, .4), (.3, .4)]) for q, k_ in ((f_, .98), (g_, .8))]
                    continue
                with tint(mb, HS3 if i % 2 else HS): sv_box(mb, 0, .86 if i % 2 else .62, *sorted((sg*(hw+.02), sg*(hw-.3))), a+.008, b-.008, tone[200+i], .03, True)
        for z_, h_, d_, xe in ((zb, .17, .10, 12.36), (zb+.17, .10, .17, 12.43), (zb+.27, .15, .28, 12.54)):   # cornice a tre risalti che gira anche in testa: qui finisce la pietra
            n = L3(9, 9, 1)
            with tint(mb, HS3): [sv_box(mb, xe*i/n+.004*(i > 0), xe*(i+1)/n-.004, -hw-d_, hw+d_, z_, z_+h_, tone[220+i+n*(z_ > zb)], .02, True) for i in range(n)]
        with tint(mb, HS2): sv_box(mb, ax1-.02, ax1+.42, -hw-.04, hw+.04, 11.62, zb, .95, .03, True)          # testa dell'arco
        V = ((10.90, 11.62), (11.10, 11.56), (11.34, 11.60), (11.56, 11.76), (11.76, 11.98), (11.98, 12.09), (12.24, 12.10))
        V_ = V if C.lod < 2 else (V[0], V[2], V[4], V[6])
        for y in (-1.22, 0, 1.22):                                                                  # volute di pietra sotto la loggia
            with tint(mb, HS3):
                for a, b in zip(V_, V_[1:]): sv_prism(mb, [a, b, (b[0], zb), (a[0], zb)], y-.23, y+.23, 1., 0)
                sv_box(mb, 12.20, 12.30, y-.27, y+.27, 12.05, zb, 1.05)
                for (x, z, r) in ((11.16, 11.84, .27), (12.08, 12.21, .12))[:L3(2, 2, 1)]:
                    for sg in (-1, 1):
                        with put(mb, x, y+sg*.22, z, 0, 90 if sg < 0 else -90): lathe(mb, [(r, 0, .7), (r, .06, 1.1), (r*.68, .07, .72), (r*.62, .045, .8), (r*.34, .05, .9), (r*.30, .09, 1.15), (0, .09, 1.1)] if C.lod == 0 else [(r, 0, .7), (r, .06, 1.1), (r*.62, .05, .8), (0, .09, 1.1)][:L3(4, 4, 2)]+[(0, .08, 1.)]*(C.lod == 2), PLASTER, n=L3(14, 9, 6))
        for y in (-hw+.02, -.95, 0, .95, hw-.02):
            with tint(mb, HWD): sv_box(mb, 12.1, L+.05, y-.11, y+.11, F-.27, F-.06, tone[260+int(y*3)], .02, True)     # travetti del pavimento, teste in vista
        for sg in (-1, 1):
            with tint(mb, HWD):
                B_ = ((10.92, 11.72), (11.75, 11.86), (12.60, 12.18), (13.35, F-.27)); [sv_bar(mb, a, tuple(q+.05*(q-p)/math.dist(a, b) for p, q in zip(a, b)), .20, .20, sg*(hw-.10), .95+.06*i) for i, (a, b) in enumerate(zip(B_, B_[1:]))]   # saettoni ricurvi dalla testa dell'arco all'orlo
                sv_box(mb, 12.5, L-.04, *sorted((sg*(hw+.14), sg*(hw+.02))), F-.22, F+.02, 1.)
        with tint(mb, HWD): sv_box(mb, L-.12, L+.02, -hw-.15, hw+.15, F-.075, F+.06, 1.05, .02, True)
    for x, y, rz in ((-hw, 0, -90), (hw, -L, 90)):
        with put(mb, x, y, 0, rz):
            w0, w1 = (0, Lc) if rz < 0 else (L-Lc, L); bay_ = (w1-w0)/6
            with tint(mb, HPL):
                with put(mb, w0, 0, 0): plaster_wall(mb, R, w1-w0, H-F+.1, F-.15, st=L3(.6, 1.4, 3.))
            with tint(mb, HWD):
                [beam(mb, R, (w0, z), (w1, z), t, d) for z, t, d in ((F-.12, .26, .34), (F+.74, .16, .24), (H-.06, .24, .24))]; [beam(mb, R, (lerp(w0, w1, i/6), F), (lerp(w0, w1, i/6), H-.1), .19, .20) for i in range(7)]
                for i in range(6):
                    for s_ in (1/3, 2/3): c_ = w0+bay_*(i+s_); sv_box(mb, c_-.045, c_+.045, -.07, .02, F, F+.68, .92) if C.lod < 2 else quad(mb, [(c_-.045, -.07, F), (c_+.045, -.07, F), (c_+.045, -.07, F+.68), (c_-.045, -.07, F+.68)], PLASTER, .92)
                for i in range(7):                                                                  # saettoni che portano la gronda
                    c_ = lerp(w0+.1, w1-.1, i/6); vs = [(c_+s_*.055, y_, z_) for s_ in (-1, 1) for y_, z_ in ((-.08, H-.80), (-.08, H-.62), (-.56, H-.40), (-.50, H-.52))]; mb.add(vs, [(0, 1, 2, 3)[::1], (7, 6, 5, 4), (3, 7, 4, 0)[::-1], (3, 2, 6, 7), (1, 5, 6, 2)], [uv(PLASTER, tri_wave(i*.3+j*.1), .5) for j in range(8)], [.9]*8, smooth=False)
            for i in range(6):                                                                      # finestre: cornice, davanzale e architrave di pietra squadrata, uguali a ogni distanza
                c_ = w0+bay_*(i+.5)
                with put(mb, c_, -.03, F+.93):
                    if C.lod < 2: win(mb, R, .86, 1.16, frame=HWD, lit=True)
                    else:                                                                           # da lontano: vetro acceso e telaio piatti, stesse misure
                        with tint(mb, HWD): quad(mb, [(-.51, -.07, -.05), (.51, -.07, -.05), (.51, -.07, 1.21), (-.51, -.07, 1.21)], PLASTER, .8)
                        with tint(mb, '#F0B24E'): mb.add([(-.385, -.08, .03), (.385, -.08, .03), (.385, -.08, 1.11), (-.385, -.08, 1.11)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5))], [.55, .68, .84, .76], smooth=False)
                        with tint(mb, HWD): quad(mb, [(-.03, -.09, .03), (.03, -.09, .03), (.03, -.09, 1.11), (-.03, -.09, 1.11)], PLASTER, .7); quad(mb, [(-.385, -.09, .60), (.385, -.09, .60), (.385, -.09, .66), (-.385, -.09, .66)], PLASTER, .7)
                with tint(mb, HS3): [sv_box(mb, c_+a, c_+b, -d, 0, F+.93+u, F+.93+v, 1., .02) for a, b, d, u, v in ((-.67, -.50, .13, 0, 1.18), (.50, .67, .13, 0, 1.18), (-.72, .72, .17, 1.20, 1.38), (-.72, .72, .20, -.18, -.04))]
    with put(mb, -hw, -Lc, 0):                                                                     # parete della loggia
        with tint(mb, HPL): plaster_wall(mb, R, 2*hw, H-F+.1, F, st=L3(.6, 1.4, 3.))
        with put(mb, 1.25, -.02, F): win(mb, R, .95, 2.0, frame=HWD, lit=True, box=False)          # porta a vetri accesa: non si apre, da qui non si passa
        with put(mb, 2.85, -.04, F+.85): win(mb, R, .75, 1.1, frame=HWD, lit=True)
    planks_y(mb, R, -hw+.02, hw-.02, -L+.05, -Lc+.05, F)                                               # tavolato della loggia
    for i in range(9):                                                                              # assi viste da sotto: chiudono le fughe, niente cielo fra l'una e l'altra
        y0, y1 = -lerp(12.45, L, i/9), -lerp(12.45, L, (i+1)/9)
        with tint(mb, HWD): quad(mb, [(-hw, y0, F-.095), (hw, y0, F-.095), (hw, y1, F-.095), (-hw, y1, F-.095)], PLASTER, (.60, .46, .54)[i % 3])
    zf, zw = 15.12, 16.10; xf, xw = L+.60, Lc+.02; hy = hw+.60; pent = lambda x: lerp(zw, zf, (x-xw)/(xf-xw))
    roof_face(mb, R, lambda u, v: Vector((lerp(-hy, hy, u), -lerp(xf, xw, v), lerp(zf, zw, v)-.05*math.sin(v*math.pi))), 'slate', HROOF, su=.46, sv=.38, T=.10)   # tettoia della loggia: scende dal frontone verso la punta
    with put(mb, 0, 0, 0, -90), tint(mb, HWD):
        for y in (-hy+.09, -hw+.04, -.65, .65, hw-.04, hy-.09): sv_bar(mb, (xw+.05, pent(xw)-.22), (xf-.07, pent(xf)-.17), .12, .15, y)            # puntoni
        sv_box(mb, xf-.10, xf-.02, -hy+.02, hy-.02, zf-.20, zf+.01, 1.08)                              # tavola di gronda
        zp = pent(L-.12)-.33
        sv_box(mb, L-.20, L-.04, -hw-.30, hw+.30, zp-.10, zp+.10, 1., .015, True)
        for sg in (-1, 1):
            y = sg*(hw-.03); sv_box(mb, L-.21, L-.03, y-.09, y+.09, F, zp-.08, 1., .02, True); sv_bar(mb, (Lc+.05, zp+.0), (L-.1, zp), .14, .17, y); sv_bar(mb, (L-.15, zp-.72), (L-.72, zp-.05), .10, .11, y); sv_bar(mb, (Lc+.06, zp-.72), (Lc+.62, zp-.05), .10, .11, y)
    with put(mb, 0, 0, 0, -90), tint(mb, '#3E3F47'):                                               # ringhiera di ferro: le stesse bacchette a ogni distanza, cosi' non cambia avvicinandosi
        for a, b in (((L-.12, -hw+.02), (L-.12, hw-.02)), ((Lc+.06, -hw+.02), (L-.12, -hw+.02)), ((Lc+.06, hw-.02), (L-.12, hw-.02))):
            a, b = Vector((*a, F)), Vector((*b, F)); d = (b-a).normalized(); o = Vector((-d.y, d.x, 0)); up = Vector((0, 0, 1)); m = round((b-a).length/.20)
            for z, w, h in ((.97, .045, .06), (.12, .022, .035), (.76, .018, .03))[:L3(3, 3, 2)]:
                q = [p_+o*(i*w)+up*(z+j*h) for p_ in (a, b) for i, j in ((-1, -1), (1, -1), (1, 0), (-1, 0))]; mb.add(q, [(i, 4+i, 4+(i+1) % 4, (i+1) % 4)[::-1] for i in range(4)], [uv(IRON, .2+.1*i, .5) for i in range(8)], [.8, .8, 1.2, 1.2]*2, smooth=False)
            for i in range(1, m):
                c_ = a.lerp(b, i/m); q = [c_+up*z+d*(.014*math.cos(t))+o*(.014*math.sin(t)) for z in (.10, .94) for t in (.5, 2.6, 4.7)]; mb.add(q, [(j, (j+1) % 3, 3+(j+1) % 3, 3+j) for j in ((0, 1, 2) if C.lod < 2 else (1, 2) if o.y*b.x-o.x*b.y > 0 else (0, 2))], [uv(IRON, .2+.1*j, .5) for j in range(6)], [1.]*6, smooth=False)
    hr = 18.50
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, -Lc-.48, 0, hw+.66, H-.42, hr, HROOF, board=(1, 0))
    with put(mb, 0, 0, 0, -90), tint(mb, HWD): [sv_box(mb, 0, Lc+.46, *sorted((sg*(hw+.67), sg*(hw+.60))), H-.60, H-.38, 1.05) for sg in (-1, 1)]   # tavola di gronda
    with put(mb, 0, -Lc-.03, H-.1):                                                                # frontone a travi sopra la tettoia
        gable_tri(mb, hw+.42, hr-H-.05, HPL)
        with tint(mb, HWD): beam(mb, R, (0, .75), (0, hr-H-.1), .16, .16); [beam(mb, R, (sg*1.1, .72), (sg*.42, 2.0), .12, .14) for sg in (-1, 1)]; beam(mb, R, (-1.5, .86), (1.5, .86), .15, .16)
    with tint(mb, HS3):                                                                            # peduccio nel muro: lastra piena e due mensole a gradoni sotto i fianchi
        cut_box(mb, -hw-.16, hw+.16, -1.08, .02, z0, .24, 1.04, .03)
        for sg in (-1, 1):
            for k in range(3): cut_box(mb, sg*(hw-.35)-.44+.03*k, sg*(hw-.35)+.44-.03*k, -(.92-.27*k), .02, z0-.24-.32*k, .32, .98-.05*k, .03)
    for x, y, z, k in ((-hw-.24, -L-.24, zf-.17, 2.2), (hw+.24, -L-.24, zf-.17, 2.2), (0, -Lc-.7, zp+.35, 1.6)):   # lanterne: due grandi agli angoli della gronda, una davanti alla porta
        with put(mb, x, y, z, 0, 0, 0, k):
            lantern(mb, R, 0, 0, -.16)
            for q in range(3):                                                                      # montanti di ferro: tengono insieme fondo, vetro e cappello
                t = 2*math.pi*(q+.5)/3; log_iron(mb, R, (.078*math.cos(t), .078*math.sin(t), -.41), (.078*math.cos(t), .078*math.sin(t), -.212))
        if x:                                                                                       # le due in punta pendono da un braccio di ferro infisso nella testa della trave, non da una corda
            HANG.pop(); st = R.getstate()
            with tint(mb, KIRON): rod(mb, R, (x, -L+.10, zp-.03), (x, y-.10, zp-.03), .03); rod(mb, R, (x, y-.09, zp-.05), (x, y-.09, zp+.06), .03)
            R.setstate(st)
    with put(mb, 0, -3.55, 0):                                                                      # stendardo sul fianco sud, piatto verso chi sale il viale
        for q in (-.42, .42): rod(mb, R, (-hw, q, F+.36), (-hw-.46, q, F+.36), .022)
        wall_banner(mb, R, -hw-.40, F+.30, 3.3, 1.1, 0)
        if C.lod == 2:                                                                              # wall_banner da lontano perde sigillo e orlo dorato: qui restano, piatti
            with tint(mb, '#B5483E'): x_ = -hw-.44; mb.add([(x_, .30*math.cos(t), F+.30-1.39+.30*math.sin(t)) for t in [-k*math.pi/4 for k in range(8)]], [tuple(range(8))], [uv(PLASTER, .5, .5)]*8, [1.05]*8, smooth=False)
            with tint(mb, '#C9A050'): [quad(mb, [(-hw-.43, q+.02, F-2.9), (-hw-.43, q-.02, F-2.9), (-hw-.43, q-.02, F+.28), (-hw-.43, q+.02, F+.28)], PLASTER, .95) for q in (-.51, .51)]
    hidden_tuft(mb, R, -1., F-.3)
    if C.lod == 2: prune(mb); SCARS.clear(); lean(mb)                                                                   # da lontano build.py non toglie le facce sepolte: qui si'
    b = [((-hw, -12.5, zb), (hw, 0, F)), ((-hw, -L, F-.3), (hw, -12.5, F)), ((-hw, -Lc, F), (hw, 0, H+1.1)), ((-hw, -L, F), (hw, -L+.2, F+1)), ((-hw, -L, F), (-hw+.15, -Lc, F+1)), ((hw-.15, -L, F), (hw, -Lc, F+1)), ((-hw, -12.3, 11.6), (hw, -ax1, zb)), ((-hw, -1.08, z0-.3), (hw, 0, zb))]
    P_ = [arc(s) for s in cut(6)]; return mb, b+[((-hw, -q[0], p[1]), (hw, -p[0], zb)) for p, q in zip(P_, P_[1:])]


def sv_tower_clock(R):
    """Quadrante della torre della Cancelleria: specchiatura di calcare, cornice dorata e disco d'avorio con tacche e lancette. Nessuna cifra. Fronte a y = 0 verso -Y, asse a z = 0."""
    mb = MB(); r = 1.35
    lbox(mb, -1.75, 1.75, -.10, .5, -1.75, 1.75, 1.04)
    for z_ in (-1.75, 1.62): lbox(mb, -1.92, 1.92, -.26, .5, z_, z_+.20, 1.1)
    with put(mb, 0, -.12, 0, 0, 90):
        with tint(mb, '#C9A050'): lathe(mb, [(r+.16, -.08, .7), (r+.16, .08, 1), (r+.05, .13, 1.15), (r-.02, .06, .8)], PLASTER, n=L3(36, 24, 14))
        with tint(mb, '#FFF2D8'): lathe(mb, [(r+.02, .03, 1.1), (r*.5, .04, 1.2), (0, .04, 1.2)], PLASTER, n=L3(36, 24, 14))
        with tint(mb, '#2A2420'):
            for k in range(12):
                with put(mb, 0, 0, .06, 30*k): plank(mb, R, (r*.82, 0, 0), (.26 if k % 3 == 0 else .16, .10 if k % 3 == 0 else .06, .03), long=0, bev=.002)
            for a, l, w in ((62, .66, .09), (-25, .44, .13)):
                with put(mb, 0, 0, .10, a): plank(mb, R, (l*r/2-.06, 0, 0), (l*r+.16, w, .03), long=0, bev=.004)
            lathe(mb, [(.11, .05, .8), (.10, .15, 1.1), (0, .16, 1)], PLASTER, n=L3(12, 8, 6))
    hidden_tuft(mb, R, 0, -.4)
    return mb, []


def sv_canal_rail(R):
    """Canale del primo tratto del viale (tavola 07), modulo di 4 m lungo Y: cimasa bassa a filo della strada, colonnina di ghisa ogni 4 m, due paletti e due correnti.
    Dal viale si vede l'acqua, cosa che il parapetto di calcare impediva. Stessa pianta e stesse collisioni di hold_canal_400."""
    mb = MB(); Lh = 2.; a = CW/2
    for sg in (-1, 1):
        x = sg*a; f = [(x, -Lh, -CD), (x, Lh, -CD), (x, Lh, .02), (x, -Lh, .02)]
        lface(mb, f if sg < 0 else f[::-1], [.40, .40, .85, .85] if sg < 0 else [.85, .85, .40, .40], 'yz')
        n = L3(4, 3, 2)
        for i in range(n): lbox(mb, *sorted((sg*(a-.08), sg*(a+.44))), lerp(-Lh, Lh, i/n)+.006, lerp(-Lh, Lh, (i+1)/n)-.006, -.06, .10, .86+.07*(i % 2))
        X = sg*(a+.20)
        with tint(mb, KIRON):
            with put(mb, X, -Lh+.2, .10): lathe(mb, [(.15, 0, .7), (.15, .07, .9), (.10, .13, .9), (.09, .84, 1.), (.13, .88, 1.1), (.13, .95, 1.1), (.05, 1.02, 1.1), (0, 1.03, 1.1)], PLASTER, n=L3(12, 8, 6))
            for y in (-.47, .87): rod(mb, R, (X, y, .08), (X, y, .92), .026)
            for z in (.50, .90): rod(mb, R, (X, -Lh, z), (X, Lh, z), .022)
    quad(mb, [(-a, -Lh, -CD), (a, -Lh, -CD), (a, Lh, -CD), (-a, Lh, -CD)], PLASTER, .2)
    tufts_at(mb, R, -a-.42, -a-.2, -Lh, Lh, .04, L3(5, 3, 1))
    return mb, [((sg*a-(0 if sg > 0 else .5), -Lh, -CD), (sg*a+(.5 if sg > 0 else 0), Lh, .05)) for sg in (-1, 1)]+[((-a, -Lh, -CD-.2), (a, Lh, -CD))]


_cb = open(f"{HERE}/canal204.py").read()
_cb = _cb[_cb.index("def canal_204(kind):"):_cb.index("def barge(R):")].split("\n")
_cb = [q for i, q in enumerate(_cb) if not any(w in t for t, k in ((_cb[j], i-j) for j in range(max(0, i-3), i+1)) for w, n in (("L3(14, 9, 0)", 1), ("in range(L3(6, 4, 2)):", 2), ("# piloni", 3)) if k <= n)]
_cb = "\n".join("                    pass" if "stone_post(mb, sg*(a+.17), s2*" in q else q for q in _cb)
exec(compile(_cb.replace("def canal_204(kind):", "def sv_canal_bridge(kind):"), "sv_canal_bridge", "exec"), globals())


def sv_bridge_rail(R):
    """Ponticello del primo tratto del viale: l'arco di calcare di hold_canal_400_bridge con la ringhiera di ferro della tavola 07 al posto di balaustre, lanterne e stendardi."""
    mb, b = sv_canal_bridge('bridge')(R); a = CW/2; E_ = a+.7; bw = 1.38; up = lambda x: .08+.42*(1-(x/E_)**2); post = [(.15, 0, .7), (.15, .07, .9), (.10, .13, .9), (.09, .84, 1.), (.13, .88, 1.1), (.13, .95, 1.1), (.05, 1.02, 1.1), (0, 1.03, 1.1)]
    with tint(mb, KIRON):
        for sg in (-1, 1):
            n = L3(6, 6, 4); X = [lerp(-E_, E_, i/n) for i in range(n+1)]
            for z in (.50, .90): [rod(mb, R, (p, sg*bw, up(p)+z), (q, sg*bw, up(q)+z), .022) for p, q in zip(X, X[1:])]
            for p in X[1:-1]: rod(mb, R, (p, sg*bw, up(p)-.02), (p, sg*bw, up(p)+.92), .026)
            for sx in (-1, 1):
                with put(mb, sx*E_, sg*bw, .05): lathe(mb, post, PLASTER, n=L3(12, 8, 6))
                for z in (.50, .90): rod(mb, R, (sx*(a+.20), sg*2., z), (sx*(a+.20), sg*bw, z), .022); rod(mb, R, (sx*(a+.20), sg*bw, z), (sx*E_, sg*bw, z+.08), .022)
    return mb, b


LATE.update({**{f"hold_palazzo_800_{k}5": grey(weathered(sv_high_palazzo(k), .35, .7)) for k in "acf"}, **{f"hold_palazzo_800_{k}2": grey(weathered(palazzo(k, 2), .35, .7)) for k in "abc"}, "hold_sky_gallery_long": grey(weathered(sv_long_gallery, .35, .7)), "hold_chancellery_clock": sv_tower_clock, "hold_canal_400_rail": sv_canal_rail, "hold_canal_400_rail_bridge": sv_bridge_rail})
