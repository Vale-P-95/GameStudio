# ---------- The Floe: accampamento dei cacciatori di foche sul mare gelato (tavole floe-estensione 4 e 5): riparo a costole, buco di pesca, fascio di arpioni,
# ---------- umiak capovolto, pali coi drappi, ghiaccio che si spacca (pericolo) e moduli di banchisa calpestabili (quota 0 = pelo dell'acqua, piano a +0,35 m).
SEA_TOP, SEA_LOW = .35, -.80
def _flat(mb, P_, cols, mat=0):
    o = getattr(mb, 't', None); mb.t = None; mb.add(P_, [tuple(range(len(P_)))], [uv(PLASTER, .5+.4*math.sin(p.x), .5+.4*math.sin(p.y)) for p in P_], cols, mat=mat, smooth=False); mb.t = o
def _crack(mb, R, p, a, segs, w, z, col):
    """Crepa a spezzata: nastro piatto che si assottiglia, a partire da p in direzione a (gradi)."""
    P_ = [Vector((p[0], p[1], z))]
    for _ in range(segs): P_.append(P_[-1]+polar(R.uniform(.30, .55), a+R.uniform(-32, 32), 0))
    c = hx(col)
    for q, (s_, e) in enumerate(zip(P_, P_[1:])):
        d = (e-s_).normalized(); t = Vector((-d.y, d.x, 0)); w0, w1 = w*(1-q/segs), w*(1-(q+1)/segs)+.004
        _flat(mb, [s_-t*w0, e-t*w1, e+t*w1, s_+t*w0], [c]*4, 2)
    return P_
def _plate(mb, R, out, top=SEA_TOP, low=SEA_LOW, step=1.0, rings=(1., .80, .50, .20)):
    """Lastra di banchisa su un contorno antiorario: fianchi di ghiaccio a due gradini e piano innevato perfettamente piatto."""
    P_ = []
    for a, b in zip(out, out[1:]+out[:1]):
        a, b = Vector((*a, 0)), Vector((*b, 0)); k = max(1, round((b-a).length/(step*L3(1, 1.5, 4))))
        P_ += [a.lerp(b, i/k) for i in range(k)]
    n = len(P_); c = sum(P_, Vector((0, 0, 0)))/n
    ring = lambda lo, hi, z: [p+(c-p).normalized()*(R.uniform(lo, hi))+Vector((0, 0, z)) for p in P_]
    T = ring(0, .04, top); M = ring(.0, .22, -.02); B = ring(.12, .45, low); vs = B+M+T
    ice_add(mb, vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(2) for i in range(n)], None, (low, top))
    sd = R.uniform(0, 80)
    def col(p, k):
        q = .5+.5*n3((p.x*.55+sd, p.y*.55, 0), 1.)
        if k == 0: return tuple(hx('#A9DCF2'))
        s_, i = hx('#F4F9FF'), hx('#C3DDF0'); t = max(0, min(1, q*1.7-.35)); return tuple(lerp(i[j], s_[j], t) for j in range(3))
    G = [[Vector((c.x+(p.x-c.x)*f, c.y+(p.y-c.y)*f, top)) for p in T] for f in rings]
    o = getattr(mb, 't', None); mb.t = None; V_ = [p for g in G for p in g]+[Vector((c.x, c.y, top))]; m = len(G)
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)]
    mb.add(V_, F, [uv(PLASTER, tri_wave(v.x*.31), tri_wave(v.y*.31)) for v in V_], [col(p, j) for j, g in enumerate(G) for p in g]+[col(c, 2)], smooth=False); mb.t = o
def _sea(mb, R, out, cracks, drifts):
    _plate(mb, R, out)
    for x, y, a in cracks[:L3(9, 4, 0)]: _crack(mb, R, (x, y), a, 4, .030, SEA_TOP+.006, '#4E9CC8')
    for x, y, r in drifts[:L3(9, 3, 0)]: snow_heap(mb, R, x, y, r, r*.6, .055, R.uniform(0, 180), SEA_TOP-.012)
    blade(mb, R, (0, 0, -.2), .03, .01, 0, 0, 1, 1.)
def floe_sea_ice_a(R):
    """Modulo di banchisa 6 x 6 m, piano calpestabile a +0,35 m: si affianca agli altri lato contro lato."""
    mb = MB(); _sea(mb, R, [(-3, -3), (3, -3), (3, 3), (-3, 3)], ((-2.9, -1.2, 10), (2.9, 1.6, 195), (.4, -2.9, 80)), ((-1.9, 2.1, .7), (2.0, -1.8, .55), (-2.2, -2.0, .4), (1.2, 2.3, .35)))
    return mb, [((-3, -3, SEA_LOW), (3, 3, SEA_TOP))]
def floe_sea_ice_b(R):
    """Modulo di banchisa 6 x 3 m: passaggio o bordo del campo."""
    mb = MB(); _sea(mb, R, [(-3, -1.5), (3, -1.5), (3, 1.5), (-3, 1.5)], ((-2.9, .3, -8), (1.0, 1.45, 255)), ((-1.6, .8, .5), (2.0, -.7, .45), (.3, -.9, .3)))
    return mb, [((-3, -1.5, SEA_LOW), (3, 1.5, SEA_TOP))]
def floe_sea_ice_c(R):
    """Lastra staccata a otto lati, 4 m: tappa fra un campo e l'altro, con l'acqua attorno."""
    mb = MB(); _sea(mb, R, [(2.0*math.cos(math.radians(45*i+22.5))*k, 2.0*math.sin(math.radians(45*i+22.5))*k) for i, k in enumerate((1.04, .96, 1.08, .92, 1.0, 1.08, .94, 1.02))], ((-1.7, .2, -12), (.8, 1.5, 250)), ((.6, -.8, .45), (-.8, .7, .35)))
    return mb, [((-1.7, -1.25, SEA_LOW), (1.7, 1.25, SEA_TOP)), ((-1.25, -1.7, SEA_LOW), (1.25, 1.7, SEA_TOP))]
def floe_sea_ice_field(R):
    """La banchisa del campo dei cacciatori, un solo lastrone frastagliato di circa 21 x 19 m, piano calpestabile a +0,35 m."""
    mb = MB()
    out = [(-11, -.5), (-9.5, -5), (-6, -8.4), (-1, -9.2), (3, -7.6), (7, -8.5), (10.2, -5), (9.5, -2.2), (11.6, -1.7), (11.7, 1.7), (10.0, 2.4), (8, 6.5), (4, 8.8), (0, 8.2), (-4.5, 9.5), (-9, 8), (-10.5, 4)]
    _sea(mb, R, out, ((-10.2, .4, 6), (9.6, -3.0, 172), (-3.5, 8.8, 268), (2.4, -8.0, 96), (7.0, 6.4, 225)), ((-7.5, 5.6, .9), (6.8, -5.4, .8), (-6.6, -6.2, .65), (5.6, 6.0, .5), (8.6, .8, .45), (-2.0, 7.4, .55), (1.6, -6.4, .4)))
    return mb, [((-8.6, -6.8, SEA_LOW), (8.2, 6.8, SEA_TOP)), ((-10.2, -3.8, SEA_LOW), (-8.6, 5.0, SEA_TOP)), ((8.2, -3.6, SEA_LOW), (9.6, 4.6, SEA_TOP)), ((-5.0, 6.8, SEA_LOW), (2.0, 8.0, SEA_TOP)), ((-5.6, -8.2, SEA_LOW), (-1.0, -6.8, SEA_TOP))]
def floe_ice_brittle(R):
    """Pericolo: modulo di 4 x 4 m gia' rotto in pezzi, con l'acqua nera e il chiarore turchese nelle fessure. Stesso piano dei moduli (+0,35 m): il gioco lo fa cedere."""
    mb = MB(); j = lambda: R.uniform(-.35, .35); G = {(i, k): (i*4/3-2+(j() if 0 < i < 3 else 0), k*4/3-2+(j() if 0 < k < 3 else 0)) for i in range(4) for k in range(4)}
    for i in range(3):
        for k in range(3):
            Q = [G[(i, k)], G[(i+1, k)], G[(i+1, k+1)], G[(i, k+1)]]; cx, cy = sum(p[0] for p in Q)/4, sum(p[1] for p in Q)/4
            _plate(mb, R, [(cx+(x-cx)*.90, cy+(y-cy)*.90) for x, y in Q], SEA_TOP, -.45, .9, (1., .65, .3))
            if C.lod < 2 and (i+k) % 2 == 0: _crack(mb, R, (cx-.4, cy+j()), j()*80, 3, .022, SEA_TOP+.006, '#2C6F9C')
    _flat(mb, [Vector((x, y, .03)) for x, y in ((-1.96, -1.96), (1.96, -1.96), (1.96, 1.96), (-1.96, 1.96))], [tuple(hx('#0E2740'))]*4, 2)
    for i in range(1, 3):
        for k in range(3):
            for a, b in ((G[(i, k)], G[(i, k+1)]), (G[(k, i)], G[(k+1, i)])):
                a, b = Vector((*a, .045)), Vector((*b, .045)); d = (b-a).normalized(); t = Vector((-d.y, d.x, 0))*.035
                _flat(mb, [a-t, b-t, b+t, a+t], [(.35, 1.15, 1.30)]*4, 2)
    blade(mb, R, (0, 0, -.2), .03, .01, 0, 0, 1, 1.); return mb, [((-1.95, -1.95, -.45), (1.95, 1.95, SEA_TOP))]
def floe_ice_crack(R):
    """Pericolo, da posare sopra un piano (quota 0 = il piano): crepa a stella di 4 m col fondo turchese e schegge sollevate."""
    mb = MB()
    for i, a in enumerate((8, 130, 228, 305)):
        P_ = _crack(mb, R, (0, 0), a, 5 if i % 2 == 0 else 4, .17, .012, '#0E2F4C')
        for q, (s_, e) in enumerate(zip(P_, P_[1:-1])):
            d = (e-s_).normalized(); t = Vector((-d.y, d.x, 0)); w0, w1 = .07*(1-q/5), .07*(1-(q+1)/5)
            _flat(mb, [s_-t*w0+Vector((0, 0, .006)), e-t*w1+Vector((0, 0, .006)), e+t*w1+Vector((0, 0, .006)), s_+t*w0+Vector((0, 0, .006))], [(.40, 1.20, 1.35)]*4, 2)
            if C.lod < 2:
                for sg in (-1, 1):
                    m = s_.lerp(e, R.uniform(.2, .8))+t*sg*(.17*(1-q/5)+.04); ice_spike(mb, R, (m.x, m.y, 0), R.uniform(.05, .16), R.uniform(.05, .10), (t.x*sg*.9, t.y*sg*.9), 4)
            if q % 2 == 0 and C.lod == 0: _crack(mb, R, (s_.x, s_.y), a+R.choice((-70, 70)), 2, .025, .014, '#2C6F9C')
    blade(mb, R, (0, 0, -.12), .03, .01, 0, 0, 1, 1.); return mb, []
def floe_fishing_hole(R):
    """Posto di pesca nel ghiaccio (tavola 5): buco tondo di 1,2 m col bordo di ghiaccio, braccio di legno con la lenza, sgabello col pelo, secchio e pesce. Quota 0 = piano."""
    mb = MB(); n = L3(20, 12, 8); K = [.60*R.uniform(.94, 1.07) for _ in range(n)]
    pt = lambda i, k, z: Vector((math.cos(6.283*i/n)*K[i % n]*k, math.sin(6.283*i/n)*K[i % n]*k, z))
    _flat(mb, [pt(i, 1.0, .02) for i in range(n)], [tuple(hx('#0C1C30'))]*n, 2)
    A, B, T, O = ([pt(i, k, z+R.uniform(-.015, .015)) for i in range(n)] for k, z in ((1.0, .015), (1.04, .16), (1.34, .13), (1.62, -.02)))
    vs = A+B+T+O; ice_add(mb, vs, [(j*n+(i+1) % n, j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n) if j == 0 else (j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in (0,) for i in range(n)], None, (-.1, .2))
    ice_add(mb, vs, [((j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n, j*n+i) for j in (1, 2) for i in range(n)], None, (-.1, .18))
    with tint(mb, '#7A6650'):
        log(mb, R, (-.95, .25, -.1), (-.80, .20, .80), .060, .045, wob=.14); log(mb, R, (-.82, .21, .72), (0, 0, 1.30), .034, .022, wob=.10)
    fl_lash(mb, (-.80, .20, .78), (0, 0, 1), .07, 4, .018, '#8A7450'); cord(mb, [Vector((0, 0, 1.30)), Vector((.006, 0, .65)), Vector((0, 0, .03))], .007, '#E0CDA0'); wrap(mb, 0, 0, .28, .025, 3, '#A8452C')
    with tint(mb, FWOOD):
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (.15+sx*.25, 1.15+sy*.20, -.05), (.15+sx*.17, 1.15+sy*.14, .46), .038, .032, wob=.1, seg=1)
        plank(mb, R, (.15, 1.15, .48), (.52, .40, .07), long=0)
    fl_cushion(mb, R, (.15, 1.15, .54), .32, .26, .08, '#7E5A40', 1)
    with tint(mb, '#8A6844'): lathe(mb, [(0, 0, .6), (.17, .01, .8), (.21, .36, 1.05), (.18, .37, .7), (.16, .10, .4), (0, .09, .4)], PLASTER, (1.10, .40, 0), n=L3(14, 10, 7))
    for z in (.08, .28): cord(mb, [Vector((1.10+math.cos(a)*(.182+z*.09), .40+math.sin(a)*(.182+z*.09), z)) for a in (6.283*i/12 for i in range(13))], .014, '#4A3424')
    with put(mb, .95, -.45, .07, 25), tint(mb, '#8FA6B8'):
        bone(mb, R, [(-.26, 0, 0), (-.08, 0, .01), (.10, 0, .005), (.22, 0, 0)], (.015, .062, .045, .012), '#8FA6B8', flat=.55)
        _flat(mb, [Vector((.20, 0, .01)), Vector((.34, -.09, .01)), Vector((.29, 0, .01)), Vector((.34, .09, .01))], [tuple(hx('#5A7488'))]*4)
    shards(mb, R, 0, 0, 1.02, 9, .14); snow_pads(mb, R, 0, 0, 1.05, 6, .09)
    blade(mb, R, (0, 0, -.12), .03, .01, 0, 0, 1, 1.); return mb, [((-.75, -.75, 0), (.75, .75, .16)), ((-1.02, .16, 0), (-.76, .32, .9)), ((-.15, .92, 0), (.45, 1.38, .55))]
def floe_harpoon_sheaf(R):
    """Fascio di arpioni a capanno, 2,6 m: otto aste appoggiate a cerchio, legate in alto, con la corda arrotolata e le pietre al piede."""
    mb = MB()
    for i in range(8):
        a = 6.283*(i+R.uniform(-.15, .15))/8; d = Vector((math.cos(a), math.sin(a), 0)); foot = d*R.uniform(.62, .74); cross = Vector((-d.y, d.x, 0))*.07+Vector((0, 0, 1.45))
        harpoon(mb, R, foot+Vector((0, 0, -.02)), foot+(cross-foot)*R.uniform(1.62, 1.80))
    for z in (1.38, 1.46, 1.54): fl_lash(mb, (0, 0, z), (0, 0, 1), .13, 4, .022, '#8A7450')
    for k in range(L3(3, 2, 1)): cord(mb, [Vector((.80+math.cos(a)*(.22-.025*k), -.62+math.sin(a)*(.19-.02*k), .025+.028*k)) for a in (6.283*i/L3(20, 12, 8) for i in range(L3(20, 12, 8)+1))], .016, '#C9AE7C')
    f_rocks(mb, R, [(math.cos(a)*.86, math.sin(a)*.86) for a in (.4, 1.9, 3.5, 5.1)], (.13, .20), .6); return mb, [((-.62, -.62, 0), (.62, .62, 1.7))]
def floe_umiak_upturned(R):
    """Umiak capovolto a riposo su due cavalletti, 5,4 m lungo X: pelle chiara cucita, chiglia in alto, pagaia a terra."""
    mb = MB(); L = 2.65; B = lambda t: .72*max(0, 1-abs(t)**2.6)**.8+.04; k = lambda t: .02+.42*abs(t)**4; g = lambda t: .72+.10*abs(t)**2; Z = 1.22
    with put(mb, 0, 0, Z, 0, 180):
        f = skin_hull(mb, R, L, B, k, g, [(1., 1.), (.94, .62), (.76, .20), (.50, .03), (0, 0)], 6, 11, ('#D8CDB4', '#CBBE9E', '#E4DAC2'), True, -1)
        for v in (0, 1): limb(mb, R, [f(.004+.992*j/12, v) for j in range(13)], lambda t: .034, '#8A6844', 8, .35, .1, .3, v, W_PAINT[1])
        limb(mb, R, [f(.004+.992*j/12, .5)+Vector((0, 0, -.012)) for j in range(13)], lambda t: .028, '#8A6844', 8, .35, .1, .3, 3, W_PAINT[1])
    top = Z-.72
    with tint(mb, FWOOD):
        for x in (-1.35, 1.35):
            log(mb, R, (x, -.88, top-.02), (x, .88, top), .060, .055, wob=.10)
            for sg in (-1, 1): log(mb, R, (x-.20, sg*.70, -.1), (x+.06, sg*.66, top), .052, .045, wob=.12, seg=2); log(mb, R, (x+.20, sg*.70, -.1), (x-.06, sg*.66, top), .048, .042, wob=.12, seg=2)
    for x in (-1.35, 1.35):
        for sg in (-1, 1): fl_lash(mb, (x, sg*.68, top), (0, 1, 0), .085, 4, .018, '#8A7450')
    floe_oar(mb, R, (-.7, -1.18, .05), (1.55, -1.02, .06), .60, .11)
    snow_strip(mb, R, lambda t: Vector((lerp(-1.7, 1.7, t), R.uniform(-.06, .06), Z-.05)), 7, (.10, .18), .06)
    return mb, [((-2.5, -.74, 0), (2.5, .74, 1.2))]
def floe_rag_post(R):
    """Palo di confine del campo, 2,3 m: traversa legata con quattro strisce di pelle e tela che pendono, pietre al piede."""
    mb = MB()
    with tint(mb, FWOOD): log(mb, R, (0, 0, -.2), (.03, 0, 2.30), .060, .042, wob=.14); log(mb, R, (-.62, 0, 1.90), (.62, 0, 2.02), .036, .030, wob=.14, seg=3)
    fl_lash(mb, (.025, 0, 1.96), (0, 0, 1), .065, 4, .018, '#8A7450')
    for x, h, c in ((-.46, .62, '#D8D2C2'), (-.24, .80, '#BFAF92'), (.26, .72, '#3E6AA0'), (.46, .50, '#D8D2C2')):
        z = 1.96+x*.095; w = .075
        P_ = [Vector((x-w, -.035, z)), Vector((x+w, -.035, z)), Vector((x+w*1.1, -.06, z-h*.55)), Vector((x+w*.5, -.09, z-h)), Vector((x, -.08, z-h*.78)), Vector((x-w*.8, -.07, z-h*.92))]
        col = hx(c); _flat(mb, P_, [tuple(col)]*3+[tuple(q*.75 for q in col)]*3); _flat(mb, [p+Vector((0, .006, 0)) for p in P_[::-1]], [tuple(q*.8 for q in col)]*6)
    f_rocks(mb, R, ((.20, .05), (-.16, .14), (-.06, -.19)), (.12, .18), .7); return mb, [((-.12, -.12, 0), (.12, .12, 2.2))]
def floe_rib_shelter(R):
    """Riparo dei cacciatori (tavola 4): pelli tese su costole di balena, pianta 4,4 x 4,2 m, alto 2,4, bocca aperta verso -Y con lucerna e giacigli."""
    mb = MB(); hw, Y, H = 2.10, 2.05, 2.30
    def arc(u, v, o=0.):
        q = 1-.34*max(0, u-.35)**1.5; return Vector((math.cos(math.pi*v)*(hw*q+o), lerp(-Y, Y, u), (H*q+o)*math.sin(math.pi*v)**.72))
    def skin(u, v): p = arc(u, v, -.04*math.sin(math.pi*u*4)**2); return p+Vector((.03*n3((u*9, v*7, 1), 1.), 0, .03*n3((u*9, v*7, 4), 1.)-.04))
    nu, nv = L3(14, 8, 4), L3(20, 12, 8)
    with tint(mb, '#C9BA9C'):
        sheet(mb, skin, nu, nv, PLASTER, lambda u, v: (.70+.34*math.sin(math.pi*v))*(1+.20*n3((u*12, v*8, 3), 1.)), lambda u, v: (tri_wave(u*3), tri_wave(v*3)))
    with tint(mb, HIDES[0]):
        sheet(mb, lambda u, v: (lambda p: Vector((p.x*.97, p.y, p.z*.97)))(skin(u, v)), nu, nv, PLASTER, lambda u, v: .55+.35*(1-u), lambda u, v: (tri_wave(u*3), tri_wave(v*3)), flip=True)
    back = [skin(1, i/nv) for i in range(nv+1)]; c = Vector((0, Y+.30, .7))
    for a, b in zip(back, back[1:]):
        _flat(mb, [b, a, c], [tuple(hx('#A8957A'))]*3); _flat(mb, [a-Vector((0, .02, 0)), b-Vector((0, .02, 0)), c-Vector((0, .02, 0))], [tuple(hx('#4E3A2C'))]*3)
    _flat(mb, [c, back[0], Vector((0, Y, 0))], [tuple(hx('#8A7660'))]*3); _flat(mb, [c, Vector((0, Y, 0)), back[-1]], [tuple(hx('#8A7660'))]*3)
    for i, u in enumerate((0, .25, .50, .75, 1.0)):
        for sg in (0, 1):
            V_ = [abs(sg-t) for t in (0, .09, .20, .32, .43, .53)]; P_ = [arc(u, v, .07) for v in V_]; P_[0].z = -.15
            bone(mb, R, P_, (.11, .10, .09, .075, .06, .03) if i else (.15, .14, .125, .11, .09, .045))
        fl_lash(mb, (0, lerp(-Y, Y, u), arc(u, .5, .07).z), (1, 0, 0), .10, 3, .022, '#8A7450')
    woody(mb, R, [(0, -Y-.25, H+.12), (0, -.6, H+.16), (0, .8, H-.02), (0, Y+.2, 1.80)], .075, .055, '#6E5F4E', n=8, tip=False)
    fringe(mb, R, lambda t: (arc(0, .04+.92*t, .02), Vector((0, -1, 0))), 16, .26, .24, ('#C9BA9C', HIDES[0]))
    for x, y, rz, col in ((-.85, .55, 8, '#8E6A4A'), (.90, .75, -12, '#6B4C38'), (0, 1.30, 90, '#BFAF92')): fl_cushion(mb, R, (x, y, .09), .48, .90, .12, col, 1, rz)
    lantern(mb, R, .35, -.55, H-.50); cord(mb, [Vector((.35, -.55, H-.34)), Vector((.05, -.55, H+.02))], .012, '#8A6A44')
    f_rocks(mb, R, [(sg*(hw+.20), y) for sg in (-1, 1) for y in (-1.6, -.5, .6, 1.5)], (.16, .28), .7)
    snow_strip(mb, R, lambda t: Vector((R.uniform(-.25, .25), lerp(-1.7, 1.2, t), H-.08-.15*t*t)), 9, (.20, .36), .07)
    with put(mb, -hw-.05, -Y-.25, 0): lantern_stick(mb, R)
    return mb, [((-2.2, -2.05, 0), (-1.72, 2.05, 1.2)), ((1.72, -2.05, 0), (2.2, 2.05, 1.2)), ((-1.72, 1.80, 0), (1.72, 2.3, 1.4))]
def floe_shore_ramp(R):
    """Scivolo di neve pressata dal bordo della banchisa (+1,25 m sull'acqua) al mare gelato (+0,35 m); la collisione inclinata e' un "deck" del layout."""
    mb = MB(); prof = [(.7, 1.26), (0, 1.25), (-1.5, .95), (-3.0, .65), (-4.5, .35)]
    V_ = []
    for y, z in prof:
        w = 1.7+.35*(-y/4.5)
        V_ += [Vector((-w-.5, y, -.5)), Vector((-w, y+R.uniform(-.08, .08), z-.06)), Vector((w, y+R.uniform(-.08, .08), z-.06)), Vector((w+.5, y, -.5))]
    F = [(i*4+j, i*4+j+1, i*4+j+5, i*4+j+4) for i in range(len(prof)-1) for j in (0, 2)]+[(0, 1, 2, 3), tuple(range(len(V_)-1, len(V_)-5, -1))]
    ice_add(mb, V_, F, None, (-.5, 1.26))
    for i in range(len(prof)-1):
        _flat(mb, [V_[i*4+1], V_[i*4+2], V_[i*4+6], V_[i*4+5]], [tuple(hx(('#F4F9FF', '#E4F0FA')[i % 2]))]*4, 0)
    for y, z in prof[1:-1]:
        for sx in (-1, 1): snow_heap(mb, R, sx*(1.85+.3*(-y/4.5)), y+R.uniform(-.3, .3), R.uniform(.22, .38), R.uniform(.16, .26), R.uniform(.08, .16), R.uniform(0, 180), z-.22)
    return mb, []


FLOE_CAMP_SEAL = {n_: no_skirt(f_) for n_, f_ in (("floe_rib_shelter", floe_rib_shelter), ("floe_fishing_hole", floe_fishing_hole), ("floe_harpoon_sheaf", floe_harpoon_sheaf), ("floe_umiak_upturned", floe_umiak_upturned), ("floe_rag_post", floe_rag_post), ("floe_ice_crack", floe_ice_crack), ("floe_ice_brittle", floe_ice_brittle), ("floe_sea_ice_a", floe_sea_ice_a), ("floe_sea_ice_b", floe_sea_ice_b), ("floe_sea_ice_c", floe_sea_ice_c), ("floe_shore_ramp", floe_shore_ramp), ("floe_sea_ice_field", floe_sea_ice_field))}
