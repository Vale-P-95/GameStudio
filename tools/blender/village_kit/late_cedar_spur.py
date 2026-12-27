# Cedar Deep, sperone dei boscaioli: parapetto del ciglio di roccia e mensola con lanterna legata al cedro (tavola 02-cedar-boscaioli).
def spur_lash(mb, x, z, yp, rp, yr, rr, r=.027, k=2):
    """Legatura a croce: la corda si incrocia davanti al corrente (asse X, a y = yr), sopra la giunta, e passa dietro al palo sotto e sopra di lui."""
    if C.lod == 2: return
    for i in range(L3(k, 1, 0)):
        o = r*1.9*i; dx, h, q = rp*.80, rr+r*.55+o, rp+r*L3(.45, 1.1, 1); e = r*.95*(2*i-1) if C.lod == 0 else 0
        back = lambda zz: [Vector((x+math.cos(a)*q, yp-math.sin(a)*q, z+zz)) for a in (math.radians(d) for d in L3((-22, 20, 55, 90, 125, 160, 202), (-22, 34, 90, 146, 202), ()))]   # da destra a sinistra
        def diag(up, lift):                                                                       # da sinistra a destra, scavalcando il corrente
            A_ = L3((68, 30, 0, -30, -68), (60, 0, -60), ()); m = len(A_)-1; k_ = rr+r*.62+lift
            return [Vector((x+dx*(2*j/m-1)*.92+e*(1-abs(2*j/m-1)), yr+math.cos(math.radians(a))*k_, z+up*math.sin(math.radians(a))*k_)) for j, a in enumerate(A_)]
        P_ = back(h)+diag(1, 0)+back(-h)+diag(-1, r*.9); cord(mb, P_+[P_[0]], r)
def spur_moss(mb, R, f, T, w, n=3):
    """Muschio senza paglia: a ogni t di T un grappolo di cuscini allungati, col piu' grosso al centro."""
    for t in T[::L3(1, 1, 2)]:
        for i in range(L3(n, 2, 1)): k = (0, 1, -1, 2)[i]; s_ = w*R.uniform(.80, 1.05)*(1-.16*abs(k)); cushion(mb, R, f(t, k*w*.95)-Vector((0, 0, s_*.16)), s_, R.choice(('#8A9A48', '#6E8A3C', '#7C9C36')))
def forest_edge_rail_4(R):
    """Parapetto del ciglio, 4 m lungo X: pali a -2 e 0, il palo a 2 e' quello del modulo accanto. I correnti stanno dal lato della terrazza (+Y): chi si appoggia li spinge contro i pali."""
    mb = MB(); rp, rt, rb = .130, .070, .054; yt, yb = rp+rt*.80, rp+rb*.80; zt, zb = .90, .44
    for x, h in ((-2., 1.12), (0., 1.09)):
        bark_log(mb, R, (x, 0, -.5), (x, 0, h), rp*1.10, rp*.94, caps=(0, 1), seg=L3(4, 3, 2))
        for z, y, r in ((zt, yt, rt), (zb, yb, rb)): spur_lash(mb, x, z, 0, rp, y, r)
    bark_log(mb, R, (-2, yt, zt), (2, yt, zt), rt, rt*.97, seg=L3(6, 3, 2), col='#B87A4A')          # le teste si toccano a meta' del palo, sotto la legatura
    with tint(mb, '#B87A4A'): log(mb, R, (-2, yb, zb), (2, yb, zb), rb, rb, wob=.14, seg=6)
    for x, z, s in ((-1.13, zt, 1), (1.32, zt, 1)):                                 # monconi di ramo tagliati corti
        with tint(mb, '#C08A56'): log(mb, R, (x, yt+s*rt*.4, z-.01), (x+.05, yt+s*(rt+.07), z+.05), .024, .018, wob=.2, seg=1)
    spur_moss(mb, R, lambda t, d: Vector((t+d, yt+R.uniform(-.012, .012), zt+rt)), (-1.58, -1.22, -.55, .55, 1.50), .100, 2)
    for x, h in ((-2., 1.12), (0., 1.09)):
        cushion(mb, R, Vector((x+.03, -.02, h-.006)), .100, '#8A9A48')
        for a_ in (200, 60): p = polar(.15, a_+40*x); cushion(mb, R, Vector((x+p.x, p.y, -.02)), .12, R.choice(('#8A9A48', '#6E8A3C')))
    hn_tufts(mb, R, [(-1.86, -.12)], .8)
    for x, y, s in ((-2.02, -.20, .46), (-1.72, .16, .36), (.16, -.19, .48), (1.05, -.06, .36)): fern(mb, R, x, y, -.05, s, 5)
    return mb, [((-2., -.12, 0), (2., .26, 1.))]
def forest_edge_post(R):
    """Palo che chiude una fila di forest_edge_rail_4: porta le due teste dei correnti che nel modulo finiscono a mezzo palo."""
    mb = MB(); rp, rt, rb = .130, .070, .054
    bark_log(mb, R, (0, 0, -.5), (0, 0, 1.12), rp*1.10, rp*.94, caps=(0, 1), seg=L3(4, 3, 2))
    for z, y, r in ((.90, rp+rt*.80, rt), (.44, rp+rb*.80, rb)): spur_lash(mb, 0, z, 0, rp, y, r)
    with tint(mb, '#C08A56'): log(mb, R, (-.02, -.10, .72), (.01, -.30, .78), .028, .022, wob=.2, seg=1)      # piolo per appendere la corda
    cushion(mb, R, Vector((.03, -.02, 1.114)), .100, '#8A9A48')
    hn_tufts(mb, R, [(.14, -.12)], .8)
    for x, y, s in ((-.04, -.20, .46), (.2, .16, .36)): fern(mb, R, x, y, -.05, s, 5)
    return mb, [((-.13, -.13, 0), (.13, .26, 1.))]


def spur_beam(mb, P_, th, col, flat=.0):
    """Legno sagomato nel piano YZ: P_ = (y, z, altezza della sezione, tono); spessore th lungo X, spigoli smussati, teste chiuse."""
    n = len(P_); rw = CLEAN; vs, us, cs = [], [], []; L = 0.
    for i, (y, z, h, c) in enumerate(P_):
        a, b = P_[max(0, i-1)], P_[min(n-1, i+1)]; d = Vector((0, b[0]-a[0], b[1]-a[1])).normalized(); u = Vector((0, -d.z, d.y)); u = -u if u.z < 0 or (abs(u.z) < .15 and u.y > 0) else u; u = u if i == 0 or u.dot(pu) > 0 else -u; pu = u
        L += (Vector((0, y, z))-Vector((0, P_[max(0, i-1)][0], P_[max(0, i-1)][1]))).length; w, k = th/2, min(.016, h*.2)
        for s, (x, q) in enumerate(((-w+k, h/2), (w-k, h/2), (w, h/2-k), (w, -h/2+k), (w-k, -h/2), (-w+k, -h/2), (-w, -h/2+k), (-w, h/2-k))):
            vs.append(Vector((x, y, z))+u*q); us.append(uv(rw, tri_wave(L*.8+.13), .1+.8*abs(((s+.5) % 8)/4-1))); cs.append(c*(1.10 if s in (0, 1) else .70 if s in (4, 5) else .92))
    F = [(i*8+k, i*8+(k+1) % 8, i*8+8+(k+1) % 8, i*8+8+k) for i in range(n-1) for k in range(8)]; a, b = Vector((0, P_[0][0], P_[0][1])), Vector((0, P_[1][0], P_[1][1]))
    out = (vs[0]-a).dot((vs[1]-vs[0]).cross(b-a)) # verso delle facce: la prima deve guardare fuori
    F += [tuple(range(8))[::-1], tuple(range((n-1)*8, n*8))]; F = F if (vs[1]-vs[0]).cross(vs[9]-vs[0]).dot(vs[0]-a) > 0 else [f[::-1] for f in F]
    with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)
def spur_trunk(x, off=0., rt=3.5):
    """Punto sulla superficie del cedro (raggio 3,5 m, asse a y = 3,5) alla distanza off dalla corteccia; x misurato lungo l'arco."""
    a = x/rt; return Vector((math.sin(a)*(rt+off), rt-math.cos(a)*(rt+off), 0))
def forest_trunk_lantern(R):
    """Lanterna su mensola per il tronco di un cedro: niente chiodi nel tronco sacro, solo corda e cavicchi. Origine = punto di fissaggio, luce a (0, -0.80, -0.28)."""
    mb = MB(); Y = -.80; wood, dark = '#B98452', '#B87A4A'
    # dorso: tavola di cedro appoggiata alla corteccia, con due gole dove passa la corda
    spur_beam_v = [(-.035, z, h, c) for z, h, c in ((-.66, .07, .8), (-.60, .13, 1.), (-.53, .13, 1.), (-.50, .095, .85), (-.42, .095, .85), (-.39, .13, 1.), (.36, .13, 1.), (.39, .095, .85), (.47, .095, .85), (.50, .13, 1.), (.57, .13, 1.), (.64, .06, .85))]
    spur_beam(mb, spur_beam_v, .17, dark)
    # braccio che si incastra nel dorso e finisce in un ricciolo, come i colmi delle case
    A = [(.02, .20, .16, .9), (-.10, .20, .16, 1.), (-.24, .20, .125, 1.), (-.48, .212, .108, 1.), (-.70, .232, .108, 1.), (-.755, .24, .088, .9), (-.845, .256, .088, .9), (-.90, .270, .112, 1.)]
    A += [(-.93-.115*math.sin(a)*k, .395-.115*math.cos(a)*k, w, c) for a, k, w, c in ((math.radians(d), k, w, c) for d, k, w, c in ((35, 1.02, .110, 1.02), (70, .98, .102, 1.05), (105, .92, .092, 1.08), (145, .84, .080, 1.10), (190, .74, .066, 1.12), (235, .60, .052, 1.10), (285, .46, .040, 1.05)))]
    B = ((.0, -.33, .13, .85), (-.08, -.30, .11, 1.), (-.24, -.17, .085, 1.), (-.38, -.01, .08, 1.), (-.49, .13, .10, .95), (-.53, .20, .10, .9))
    if C.lod == 2: A = A[0:1]+A[3:4]+A[7:8]+A[9:13:2]; B = B[0:1]+B[3:4]+B[5:]
    spur_beam(mb, A, .105, wood); spur_beam(mb, B, .075, wood)
    if C.lod < 2:                                                                                 # cavicchi passanti dei due incastri della saetta e del braccio
        with tint(mb, '#D9A868'):
            for y, z in ((-.47, .17), (-.045, .20), (-.045, -.315)): w = .066 if y < -.1 else .098; log(mb, R, (-w, y, z), (w, y, z), .015, .014, wob=.08, seg=1)
    # due legature: girano sul dorso, scendono sulla corteccia, la seguono per un breve arco e si annodano al cavicchio
    X = .88; r = .029
    for z in (.43, -.46):
        for sg in (-1, 1):
            a, b = spur_trunk(sg*X, -.14), spur_trunk(sg*X, .15); up = Vector((0, 0, .02))
            with tint(mb, '#C98F54'): log(mb, R, a+Vector((0, 0, z))-up, b+Vector((0, 0, z))+up, .030, .036, wob=.12, seg=1)
            if C.lod < 2:                                                                         # giri attorno al cavicchio, a ridosso della corteccia
                n_ = (b-a).normalized(); t_ = Vector((-n_.y, n_.x, 0)); c = spur_trunk(sg*X, r*1.1)+Vector((0, 0, z)); m = L3(10, 5, 0)
                cord(mb, [c+n_*(r*1.7*j/m)+(t_*math.cos(6.2832*j/m)+Vector((0, 0, 1))*math.sin(6.2832*j/m))*.050 for j in range(round(m*L3(1.75, 1.1, 0))+1)], r)
                if C.lod: continue
                e = c+n_*r*3.4+Vector((0, 0, -.05)); cord(mb, [e+Vector((0, 0, .01)), e+Vector((sg*.02, -.015, -.07)), e+Vector((sg*.012, .0, -.17))], r*.8)   # capo libero
        for dz in L3((-.024, .024), (0,), (0,)):
            f = -.070-.0475+.035-r*.55
            hf = [Vector((.078, f+.012, 0)), Vector((.115, f+.034, 0))]; far = [spur_trunk(x, r*.9) for x in L3((.62, .72, .80), (.70,), (.70,))]; end = spur_trunk(X, r*1.2)+Vector((-.0, 0, .045*(1 if dz >= 0 else -1)))
            rt_ = [Vector((.0, f, 0))]+hf+far+[end]; P_ = [Vector((-p.x, p.y, p.z)) for p in rt_[:0:-1]]+rt_
            cord(mb, [p+Vector((0, 0, z+dz*(1 if abs(p.x) < X-.02 else .3))) for p in P_], r)
    # laccio nella tacca del braccio, anello di corda, lanterna
    zc = .2525; h = .0425; q = .0525
    if C.lod < 2:
        for dy in L3((-.022, .022), (0,), ()):
            P_ = [Vector((x, Y+dy, zc+s)) for x, s in ((0, h+.012), (q*.8, h+.010), (q+.012, h*.6), (q+.012, -h*.6), (q*.5, -h-.03), (0, -h-.055), (-q*.5, -h-.03), (-q-.012, -h*.6), (-q-.012, h*.6), (-q*.8, h+.010))]; cord(mb, P_+[P_[0]], .015)
    zl = .03; hang_rope(mb, (0, Y, zc-h-L3(.05, .05, -.03)), (0, Y, zl-.02), .017)
    if C.lod == 0: wrap_r = [Vector((math.cos(a)*.024, Y+math.sin(a)*.024, .125+.012*a/6.28)) for a in (6.2832*j/6 for j in range(13))]; cord(mb, wrap_r, .012)
    with put(mb, 0, Y, zl):
        n = L3(8, 6, 5); br = '#8A6248'
        with tint(mb, br):
            cord(mb, [Vector((math.sin(a)*.040, 0, -.045+math.cos(a)*.040)) for a in (6.2832*j/L3(10, 6, 4) for j in range(L3(10, 6, 4)+1))], .010, br)       # occhiello di ferro bruno
        with tint(mb, '#A87850'): lathe(mb, [(.150, -.215, .7), (.158, -.195, 1.), (.085, -.125, 1.05), (.040, -.105, 1.), (.032, -.080, 1.1), (0, -.075, 1.1)], W_PAINT[3], n=n); lathe(mb, [(0, -.470, .6), (.085, -.465, .7), (.125, -.440, 1.), (.125, -.410, 1.1), (0, -.408, .9)], W_PAINT[3], n=n)
        with tint(mb, '#F2A23E'): lathe(mb, [(.085, -.412, .9), (.100, -.31, 1.1), (.085, -.208, 1.)], FIRE, n=n)
        with tint(mb, '#9A6A44'):
            for i in range(L3(4, 4, 0)): a = math.radians(45+90*i); c, s = math.cos(a), math.sin(a); log(mb, R, (c*.108, s*.108, -.415), (c*.118, s*.118, -.200), .011, .011, wob=.05, seg=1, ends=(0, 0))
            if C.lod == 0: cord(mb, [Vector((math.cos(a)*.114, math.sin(a)*.114, -.31)) for a in (6.2832*j/8 for j in range(9))], .009, '#9A6A44')
    spur_moss(mb, R, lambda t, d: Vector((R.uniform(-.008, .008), t+d, .20-.03*(t+.1)+.055)), (-.19, -.48), .060)
    cushion(mb, R, Vector((0, -.035, .628)), .085, '#8A9A48')
    cp_seed(mb); [hn_blade(mb, (R.gauss(0, .02), -.10+R.gauss(0, .015), .275), R.uniform(.07, .14), L3(.016, .022, .03), R.uniform(.5, .9), R.uniform(3.6, 5.8), '#7C9C36') for _ in range(L3(4, 4, 2))]
    return mb, []
LATE.update(forest_edge_rail_4=forest_edge_rail_4, forest_trunk_lantern=forest_trunk_lantern, forest_edge_post=forest_edge_post); BARE.update(('forest_edge_post', 'forest_edge_rail_4', 'forest_trunk_lantern'))
