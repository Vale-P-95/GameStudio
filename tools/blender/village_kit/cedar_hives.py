# ---------- Cedar Deep, nucleo degli apicoltori (tavola cedar-deep-estensione-5-moduli): arnie a tronco, banco del miele, rastrelliera della cera
HV_BARK = ('#9A6432', '#8E5A2C', '#A66E38', '#86522A'); HV_WOOD = ('#8C5630', '#9A6236', '#80492A', '#A66C3A')
HV_END = '#DDA862'; HV_HONEY = '#E8920E'; HV_WAX = '#EDBE48'; HV_ROPE = '#C49A5C'; HV_CLAY = '#A4522F'; HV_IRON = '#565660'

def hv_add(mb, vs, faces, cols, ref, rct=None, uvs=None, mat=0, smooth=True):
    """Faccia per faccia: girata perche' guardi verso ref(centro). Tinta piena dai colori dati (ignora tint attivo)."""
    r = rct or PLASTER; F = []
    for f in faces:
        P_ = [vs[i] for i in f]; n = Vector()
        for a, b in zip(P_, P_[1:]+P_[:1]): n += a.cross(b)
        F.append(tuple(f) if n.dot(ref(sum(P_, Vector())/len(P_))) >= 0 else tuple(f[::-1]))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(vs, F, uvs or [uv(r, .5, .5)]*len(vs), cols, mat=mat, smooth=smooth); mb.t = o

def hv_col(h, k=1., sat=.92): return tuple(q*k for q in hx(h, .80, sat))

def hv_log(mb, R, p0, p1, r, hole=0., depth=.22, bark=None, hidden=False):
    """Tronchetto d'arnia: corteccia a solchi incisi, teste ad anelli marcati e crepe a cuneo; hole = raggio del foro di volo sulla testa p0."""
    p0, p1 = Vector(p0), Vector(p1); ax = p1-p0; L = ax.length; ax.normalize()
    sx = Vector((0, 0, 1)).cross(ax); sx = sx.normalized() if sx.length > .05 else Vector((1, 0, 0)); sy = ax.cross(sx)
    G = 0 if (hidden or C.lod) else 7; per = 4 if G else 1; n = G*per or L3(12, 10, 7); m = L3(3, 2, 1); sd = R.uniform(0, 90); bark = bark or R.choice(HV_BARK)
    ts = [0.]+[.035+.93*j/m for j in range(m+1)]+[1.]
    # colonne: per ogni solco labbro, fondo, labbro e una cresta in mezzo (angolo, affondo, tinta)
    cols = []
    if G:
        step = 6.283/G
        for g in range(G):
            a = step*(g+R.uniform(-.14, .14)); w = R.uniform(.075, .11)
            cols += [(a-w, -.004, 1.17), (a, 1., .40), (a+w*.8, -.003, 1.04)]+([(a+step*R.uniform(.42, .58), R.uniform(-.006, .006), R.choice((.68, .88, 1.14)))] if per == 4 else [])
    else: cols = [(6.283*i/n, 0., (.62, 1.04, .9)[i % 3]*R.uniform(.92, 1.08)) for i in range(n)]
    lump = lambda a: 1+.07*n3((math.cos(a)*1.7, math.sin(a)*1.7, sd), 1.)
    V, Cc, U = [], [], []; grain = R.choice(W_PAINT); u0 = R.uniform(0, max(0, 1-L/2.2))       # cella legno dipinta: la fibra corre lungo il tronco
    for j, t in enumerate(ts):
        edge = .935 if t in (0., 1.) else 1.
        for i in range(n+1):
            a0, dig, k = cols[i % n]; g = i % n//per if G else 0
            a = a0+(.09*n3((t*L*2.6, g*3.1, sd+4), 1.) if G else 0)
            d = sx*math.cos(a)+sy*math.sin(a)
            if G and dig == 1.:                                                                    # il solco: profondo a tratti, mai uniforme
                f = min(1., max(.15, .75+1.1*n3((t*L*3.1, g*5.3, sd+2), 1.))); off = -.017*f*min(1.2, r/.13); k = lerp(.85, k, f)
            else: off = dig if G else 0.
            q = r*lump(a)*edge*(1+.028*n3((t*L*4, i % n*.7, sd), 1.))+off*(1 if edge == 1 else .7)
            V.append(p0+ax*(L*t)+d*q)
            Cc.append(hv_col(bark, k*(1+.24*n3((t*L*3.2, i % n*1.9, sd+9), 1.))*(1.12 if edge < 1 else 1.)*(1+.06*max(0., d.z))))                              # dorso appena schiarito; U.append(uv(grain, u0+t*L/2.2, .06+.88*tri_wave((a+(6.283 if i == n else 0))*4/6.283+sd)))
    F = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(len(ts)-1) for i in range(n)]
    hv_add(mb, V, F, Cc, lambda c: (c-p0)-ax*(c-p0).dot(ax), uvs=U); V0 = list(V)
    for e in (0, 1):
        c0 = p1 if e else p0; out = ax if e else -ax; h = 0. if e else hole/r; rim = (len(ts)-1)*(n+1) if e else 0
        nn = L3(14, 10, n)
        off = sx*R.uniform(-.07, .07)*r+sy*R.uniform(-.07, .07)*r
        R_ = V[rim:rim+n]
        # (raggio, colore, gruppo di ondulazione): le terne chiaro-scuro-chiaro sono gli anelli
        if C.lod == 2: seq = [(h or 0., HV_END, 0)]
        elif e or hidden: seq = [(.82, '#C68C4C', 0), (.52, '#7E4A22', 1), (h or 0., '#B47A40', 2)]
        elif C.lod == 1: seq = [(.84, '#A2642E', 0), (.78, '#D29A56', 0), (.56, '#C28648', 1), (.51, '#74401C', 1), (.46, '#CA9050', 1), (.0, '#9A6030', 2)]
        else: seq = [(.855, '#9C5E2A', 0), (.815, '#D29A56', 0), (.665, '#C48848', 1), (.630, '#70401C', 1), (.600, '#CE9452', 1), (.455, '#BE8244', 2), (.420, '#74421C', 2), (.390, '#C88E4E', 2),
                     (.245, '#B87A3E', 3), (.205, '#6E3C1A', 3), (.175, '#C08446', 3), (.0, '#8A5228', 4)]
        if h and C.lod < 2: seq = [q_ for q_ in seq if q_[0] > h+.11]+[(h+.09, '#D49C58', 9), (h+.015, '#A86E38', 9), (h, '#6A3A18', 9)]
        def ring(f, col, grp):
            out_ = []
            for i in range(nn):
                a = 6.283*i/nn; w = 1 if (f == 0 or grp == 9) else 1+.085*n3((math.cos(a)*2, math.sin(a)*2, sd+grp*5), 1.)
                out_.append((c0+out*.004+(sx*math.cos(a)+sy*math.sin(a))*r*lump(a)*f*w+(off*(1-f) if not h else Vector()), hv_col(col, 1.+.07*n3((a*3, grp*7, sd), 1.))))
            return out_
        rings = [ring(*q_) for q_ in seq]
        # fascia di corteccia: dal bordo del fianco (n colonne) al primo anello (nn)
        W = [v for v, _ in rings[0]]; Wc = [c for _, c in rings[0]]
        ang = [c[0] % 6.283 for c in cols]
        near = [int(round(a/6.283*nn)) % nn for a in ang]
        V2 = R_+W; C2 = [hv_col(bark, .62)]*n+Wc; F2 = []
        for i in range(n):
            a_, b_ = near[i], near[(i+1) % n]; F2.append((i, (i+1) % n, n+a_))
            while a_ != b_: F2.append(((i+1) % n, n+(a_+1) % nn, n+a_)); a_ = (a_+1) % nn
        hv_add(mb, V2, F2, C2, lambda c: out, smooth=False)
        if len(rings) > 1:
            V2 = [v for q_ in rings for v, _ in q_]; C2 = [c for q_ in rings for _, c in q_]
            hv_add(mb, V2, [(k*nn+i, k*nn+(i+1) % nn, (k+1)*nn+(i+1) % nn, (k+1)*nn+i) for k in range(len(rings)-1) for i in range(nn)], C2, lambda c: out, smooth=False)
        if C.lod < 2 and not hidden:                                                               # crepe radiali a cuneo, dal bordo verso il midollo
            k_ = L3(2 if e else 6, 0 if e else 3, 0); a0 = R.uniform(0, 6.3)
            for q in range(k_):
                a = a0+6.283*q/k_+R.uniform(-.35, .35); big = q % 3 == 0; f1 = .95 if big else R.uniform(.82, .91); ft = max(h+.05 if h else .04, R.uniform(.16, .38) if big else R.uniform(.45, .66)); w = .085 if big else .05
                at = lambda f, da: c0+out*.009+(sx*math.cos(a+da)+sy*math.sin(a+da))*r*lump(a+da)*f+(off*(1-f) if not h else Vector())
                bend = R.uniform(-.09, .09); fm = (f1+ft)/2
                T_ = [at(f1, -w), at(f1, w), at(fm, bend+w*.42), at(ft, bend*.4), at(fm, bend-w*.42)]
                hv_add(mb, T_, [(0, 1, 2), (0, 2, 4), (4, 2, 3)], [hv_col('#3E1E08')]*5, lambda c: out, smooth=False)
        if h:                                                                                     # il foro: parete che si fa buia e fondo nero
            nh = nn
            tone = [(0., '#6A3A18'), (.02, '#5A2E12'), (.3, '#2C1408'), (1., '#140805')] if C.lod < 2 else [(0., '#3A1E0E'), (1., '#160A06')]
            V2, C2 = [], []
            for t, c in tone:
                for i in range(nh):
                    a = 6.283*i/nh; V2.append(c0+out*.004-out*depth*t+(sx*math.cos(a)+sy*math.sin(a))*r*lump(a)*h*(1-.12*t)); C2.append(hv_col(c))
            axis = lambda c: c0+out*(c-c0).dot(out)
            hv_add(mb, V2, [(k*nh+i, k*nh+(i+1) % nh, (k+1)*nh+(i+1) % nh, (k+1)*nh+i) for k in range(len(tone)-1) for i in range(nh)], C2, lambda c: axis(c)-c)
            base = (len(tone)-1)*nh
            hv_add(mb, [V2[base+i] for i in range(nh)], [tuple(range(nh))], [hv_col('#100703')]*nh, lambda c: out, smooth=False)
    if C.lod == 0 and not hidden:                                                                 # spaccature lunghe, nodi e schegge: appoggiati sui vertici veri della corteccia
        def skin(i, q, t):
            j = max(k for k in range(len(ts)-1) if ts[k] <= t); u = (t-ts[j])/(ts[j+1]-ts[j])
            a_, b_ = (V0[j*(n+1)+k].lerp(V0[(j+1)*(n+1)+k], u) for k in (i, i+1))
            v = a_.lerp(b_, q); d = (v-p0)-ax*(v-p0).dot(ax); return v+d.normalized()*.004
        flat = [i for i in range(n) if i % per >= 2 and (cols[i][0] % 6.283 < 3.5 or cols[i][0] % 6.283 > 6.0)]
        for q_ in range(9):
            i = R.choice(flat); t = R.uniform(.05, .6); l = R.uniform(.18, .38); s0 = R.uniform(.25, .7); w = R.uniform(.09, .17)
            tm = t+l*.45; t1 = min(.95, t+l)
            T_ = [skin(i, s0, t), skin(i, s0+w, tm), skin(i, s0+R.uniform(-.1, .1), t1), skin(i, s0-w, tm)]; d = (T_[1]-p0)-ax*(T_[1]-p0).dot(ax)
            hv_add(mb, T_, [(0, 1, 2, 3)], [hv_col('#2E1408')]*4, lambda c: d, smooth=False)
        for _ in range(2):
            i = R.choice(flat); t = R.uniform(.15, .85)
            for k, col, q in ((1., '#3A1C0A', .0), (.45, '#6A3A18', .002)):
                P_ = [skin(i, .5+.42*k*math.sin(6.283*m_/6), t+math.cos(6.283*m_/6)*.034*k/L) for m_ in range(6)]; d = (P_[0]-p0)-ax*(P_[0]-p0).dot(ax)
                hv_add(mb, [v+d.normalized()*q for v in P_], [tuple(range(6))], [hv_col(col)]*6, lambda c: d, smooth=False)

def hv_grain(mb, R, a, b, t, t2, k=2):
    """Fibra incisa sulle quattro facce di un legno squadrato: tagli scuri sottili e qualche scheggia chiara."""
    if C.lod: return
    a, b = Vector(a), Vector(b); v = b-a; L = v.length; x = v/L
    y = Vector((0, 0, 1)).cross(x); y = y.normalized() if y.length > .05 else Vector((0, 1, 0)); z = x.cross(y)
    for nrm, side, half, wide in ((y, z, t/2, t2), (-y, z, t/2, t2), (z, y, t2/2, t), (-z, y, t2/2, t)):
        if nrm.z < -.7: continue
        for i in range(k):
            s0 = R.uniform(.03, .5); l = R.uniform(.25, .55); o = wide*((i+.5)/k-.5)*.8+R.uniform(-.008, .008); w = R.uniform(.0032, .0058); dz = nrm*(half+.0045)
            P_ = lambda s, q: a+x*(L*s)+side*q+dz
            V = [P_(s0, o), P_(s0+l*.4, o+w), P_(min(.97, s0+l), o+R.uniform(-.012, .012)), P_(s0+l*.4, o-w)]
            col = '#2A1206' if (i % 3 or k < 3) else '#C28A52'
            hv_add(mb, V, [(0, 1, 2, 3)], [hv_col(col)]*4, lambda c: nrm, smooth=False)

def hv_endgrain(mb, R, c, out, t, t2):
    """Testa di un legno squadrato: anelli e una crepa, al posto del quadrato liscio."""
    if C.lod == 2: return
    c, out = Vector(c), Vector(out).normalized(); u = Vector((0, 0, 1)).cross(out).normalized(); w = out.cross(u)
    V, Cc = [], []
    for f, col in ((.90, '#5A3016'), (.72, '#A8703C'), (.40, '#5E3416'), (0., '#A46C38')):
        for i in range(6):
            a = 6.283*(i+.5)/6; qx, qz = math.cos(a), math.sin(a); m_ = max(abs(qx), abs(qz))**.6
            V.append(c+out*.006+u*qx/m_*t/2*f+w*qz/m_*t2/2*f); Cc.append(hv_col(col))
    hv_add(mb, V, [(k*6+i, k*6+(i+1) % 6, (k+1)*6+(i+1) % 6, (k+1)*6+i) for k in range(3) for i in range(6)], Cc, lambda q: out, smooth=False)
    a = R.uniform(0, 6.28); d = u*math.cos(a)+w*math.sin(a); s_ = out.cross(d)
    hv_add(mb, [c+out*.009+d*t*.46+s_*.006, c+out*.009+d*t*.46-s_*.006, c+out*.009+d*.004], [(0, 1, 2)], [hv_col('#2A1206')]*3, lambda q: out, smooth=False)

def hv_beam(mb, R, a, b, t=.09, t2=None, col=None, grain=0, ends=(0, 0)):
    """Legno squadrato e smussato da a a b, con la fibra lungo l'asse; grain = tagli per faccia, ends = teste ad anelli."""
    a, b = Vector(a), Vector(b); v = b-a; L = v.length; x = v/L
    y = Vector((0, 0, 1)).cross(x); y = y.normalized() if y.length > .05 else Vector((0, 1, 0)); z = x.cross(y)
    M = Matrix((x, y, z)).transposed().to_4x4()
    with tint(mb, col or R.choice(HV_WOOD)): plank(mb, R, (a+b)/2, (L, t, t2 or t), M, bev=.014)
    if grain: hv_grain(mb, R, a, b, t, t2 or t, grain)
    for on, p, o in ((ends[0], a, -x), (ends[1], b, x)):
        if on: hv_endgrain(mb, R, p, o, t, t2 or t)

def hv_strand(mb, pts, r, cols):
    """Legaccio a sezione triangolare lungo i punti: 6 triangoli a tratto."""
    V, Cc = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else d.orthogonal().normalized(); t = s_.cross(d)
        for k in range(3): a = 6.283*k/3; V.append(p+(s_*math.cos(a)+t*math.sin(a))*r); Cc.append(hv_col(cols, (1.15, .9, .62)[k]))
    mid = lambda c: min(pts, key=lambda p: (p-c).length)
    hv_add(mb, V, [(i*3+k, i*3+(k+1) % 3, (i+1)*3+(k+1) % 3, (i+1)*3+k) for i in range(len(pts)-1) for k in range(3)], Cc, lambda c: c-mid(c))

def hv_lash(mb, R, x, y, z, sg):
    """Legatura d'angolo del telaio: spire fitte attorno al traverso, croce sulla faccia, nodo e due capi che pendono. z = asse del traverso."""
    if C.lod == 2: return
    fy = -1 if y < 0 else 1; h = .059; c = .022
    loop = ((-h, -h+c), (-h, h-c), (-h+c, h), (h-c, h), (h, h-c), (h, -h+c), (h-c, -h), (-h+c, -h), (-h, -h+c))
    for j in range(L3(6, 3, 0)):
        xx = x+sg*(j*L3(.0165, .033, 0)-.042)
        hv_strand(mb, [Vector((xx+R.uniform(-.004, .004)+sg*.010*(dz > 0), y+dy*fy, z+dz)) for dy, dz in loop], .0105, R.choice(('#B48C52', '#C8A064', '#96743E')))
    if C.lod: return
    for s2 in (-1, 1):
        hv_strand(mb, [Vector((x-s2*.048, y+fy*(h+.012), z-.052)), Vector((x+s2*.048, y+fy*(h+.012), z+.052))], .011, '#D0A86A')
    hv_blob(mb, (x, y+fy*(h+.020), z), .022, .016, .022, '#B08A50', n=6)
    for dx, l in ((-.016, .10), (.020, .075)):
        hv_strand(mb, [Vector((x, y+fy*(h+.022), z-.012)), Vector((x+dx*.7, y+fy*(h+.026), z-.06)), Vector((x+dx*1.5, y+fy*(h+.016), z-l))], .0085, '#B8925A')

def hv_plank(mb, R, c, size, long=0, col=None, rz=0, bev=.01, grain=0):
    with tint(mb, col or R.choice(HV_WOOD)): plank(mb, R, c, size, Matrix.Rotation(math.radians(rz), 4, 'Z') if rz else None, long=long, bev=bev)
    if grain and C.lod == 0:                                                                       # solo sulla faccia di sopra e sulla testa davanti
        c = Vector(c); d = Vector((0, 1, 0)) if long == 1 else Vector((1, 0, 0)); side = Vector((1, 0, 0)) if long == 1 else Vector((0, 1, 0)); L = size[long]; w = size[0] if long == 1 else size[1]
        for i in range(grain):
            s0 = R.uniform(-.48, 0); l = R.uniform(.25, .5); o = w*((i+.5)/grain-.5)*.75+R.uniform(-.01, .01); q = R.uniform(.0032, .0058); dz = Vector((0, 0, size[2]/2+.0045))
            P_ = lambda t, k: c+d*(L*t)+side*k+dz
            hv_add(mb, [P_(s0, o), P_(s0+l*.4, o+q), P_(min(.47, s0+l), o+R.uniform(-.012, .012)), P_(s0+l*.4, o-q)], [(0, 1, 2, 3)], [hv_col('#2A1206')]*4, lambda v: Vector((0, 0, 1)), smooth=False)

def hv_turn(mb, c, prof, n=None, stripe=None, rct=None):
    """Solido di rotazione con tinta per anello: prof = [(raggio, z, colore, fattore)]. stripe = riflesso verticale verso il sole."""
    n = n or L3(18, 10, 6); c = Vector(c)
    if C.lod == 2: prof = prof[::2]+([prof[-1]] if len(prof) % 2 == 0 else [])
    V, Cc = [], []
    for rr, z, col, k in prof:
        for i in range(n):
            a = 6.283*i/n; hl = 1.
            if stripe: hl = 1+stripe*max(0, math.cos(a+2.2))**12
            V.append(c+Vector((math.cos(a)*rr, math.sin(a)*rr, z))); Cc.append(tuple(min(1.2, q*hl) for q in hv_col(col, k)))
    F = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(prof)-1) for i in range(n)]
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, F, [uv(rct or PLASTER, .5, .5)]*len(V), Cc); mb.t = o

def hv_blob(mb, c, rx, ry, rz_, col, k=1., mat=0, n=None, sat=.95):
    n = n or L3(8, 6, 4); m = L3(4, 3, 2); c = Vector(c); V, Cc = [], []
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n):
            a = 6.283*i/n; V.append(c+Vector((math.sin(ph)*math.cos(a)*rx, math.sin(ph)*math.sin(a)*ry, -math.cos(ph)*rz_))); Cc.append(hv_col(col, k*(.82+.3*j/m), sat))
    hv_add(mb, V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], Cc, lambda q: q-c, mat=mat)

def hv_drip(mb, x, y, z, l, r=.011, col=HV_HONEY):
    """Colata di miele: filo che si assottiglia e goccia in fondo."""
    hv_turn(mb, (x, y, z-l), [(.001, -r*.2, col, .8), (r, r*.7, col, 1.1), (r*.8, r*1.8, col, 1.2), (r*.38, r*3, col, 1.1), (r*.45, l*.75, col, 1.), (r*.9, l, col, 1.05)], n=L3(6, 5, 4), stripe=.5)

def hv_bee(mb, R, p, s=1., az=None, fly=True):
    """Ape: addome a bande, torace, capo scuro, due ali. Superficie delle foglie, senza contorno."""
    if C.lod == 2: return
    az = R.uniform(-.8, .8)+(3.14 if R.random() < .5 else 0) if az is None else az
    d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0)); up = Vector((0, 0, 1)); p = Vector(p); n = L3(6, 5, 4)
    bands = ((-.034, .002, '#3A2410'), (-.024, .014, '#F0B018'), (-.012, .019, '#F5BC20'), (-.008, .019, '#2C1A0C'), (.002, .019, '#2C1A0C'), (.006, .018, '#F5BC20'), (.019, .016, '#A8741C'), (.028, .013, '#2C1A0C'), (.038, .002, '#22140A'))
    if C.lod: bands = bands[::2]+(bands[-1],)
    V, Cc = [], []
    for t, rr, col in bands:
        for i in range(n):
            a = 6.283*i/n; V.append(p+(d*t+w*math.cos(a)*rr+up*math.sin(a)*rr)*s); Cc.append(hv_col(col, 1., 1.))
    hv_add(mb, V, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(bands)-1) for i in range(n)], Cc, lambda c: (c-p)-d*(c-p).dot(d), mat=2)
    for sg in (-1, 1):
        lift = .9 if fly else .25
        q = [p+(d*.008+up*.016)*s, p+(d*.012+w*sg*.030+up*(.016+.034*lift))*s, p+(-d*.012+w*sg*.040+up*(.016+.040*lift))*s, p+(-d*.028+w*sg*.022+up*(.016+.020*lift))*s]
        hv_add(mb, q, [(0, 1, 2, 3)], [hv_col('#F4F1E4', 1.05)]*4, lambda c: up, mat=2, smooth=False)

def hv_leaf(mb, base, d, l, w, col):
    """Foglia ovale piegata lungo la nervatura: due meta' tonde, punta appena cadente."""
    up = Vector((0, 0, 1)); side = d.cross(up); side = side.normalized() if side.length > .05 else Vector((1, 0, 0)); nr = side.cross(d).normalized()
    P_ = lambda t, q, z: base+d*(l*t)+side*(w*q)+nr*(l*z)
    if C.lod:
        hv_add(mb, [base, P_(.5, -1, .06), P_(1, 0, 0), P_(.5, 1, .06)], [(0, 1, 2, 3)], [hv_col(col, .75), hv_col(col), hv_col(col, 1.2), hv_col(col)], lambda q: up, mat=2, smooth=False); return
    V = [base, P_(.36, 0, .03), P_(.70, 0, .04), P_(1, 0, -.03)]; Cc = [hv_col(col, .7), hv_col(col, 1.35), hv_col(col, 1.3), hv_col(col, 1.1)]; F = []
    for sg, k in ((-1, .85), (1, 1.08)):
        b_ = len(V); V += [P_(.16, sg*.66, .07), P_(.46, sg, .11), P_(.78, sg*.68, .07)]; Cc += [hv_col(col, k*.85), hv_col(col, k), hv_col(col, k*1.1)]
        F += [(0, b_, 1), (1, b_, b_+1), (1, b_+1, 2), (2, b_+1, b_+2), (2, b_+2, 3)]
    hv_add(mb, V, F, Cc, lambda q: nr if nr.z >= 0 else -nr, mat=2, smooth=False)

def hv_sprig(mb, R, x, y, h=.26, k=6):
    """Cespo ai piedi delle gambe: getti dritti con foglie tonde a coppie e una rosetta a terra."""
    stems = L3(max(2, k//2), 2, 1); a0 = R.uniform(0, 6.28); up = Vector((0, 0, 1))
    for i in range(stems):
        a = a0+6.283*i/stems+R.uniform(-.4, .4); l = h*(1.0 if i == 0 else R.uniform(.62, .85)); d = Vector((math.cos(a), math.sin(a), 0))
        base = Vector((x+d.x*.025, y+d.y*.025, -.01)); mid = base+d*l*.14+up*l*.55; tip = base+d*l*.36+up*l*.98
        if C.lod < 2: cord(mb, [base, mid, tip], .005, '#587028')
        for j, t in enumerate(L3((.34, .66), (.5,), (.6,))):
            c = base.lerp(mid, t*2) if t < .5 else mid.lerp(tip, t*2-1); e = Vector((-d.y, d.x, 0)); q = (1.15-.4*t)*h*.34
            for sg in (-1, 1):
                v = (e*sg*math.cos(j*1.4)+d*math.sin(j*1.4)*sg+up*.45).normalized()
                hv_leaf(mb, c, v, q*R.uniform(.9, 1.15), q*.36, R.choice(('#628C2E', '#76A036', '#4E7628')))
        hv_leaf(mb, tip, (d*.4+up).normalized(), h*.22, h*.08, '#86AC3C')
    for i in range(L3(4, 2, 0)):
        a = a0+1.1+6.283*i/4; v = Vector((math.cos(a), math.sin(a), .22)).normalized()
        hv_leaf(mb, Vector((x+v.x*.03, y+v.y*.03, .012)), v, h*R.uniform(.34, .46), h*.11, R.choice(('#5A8230', '#6E9430')))

def hv_grass(mb, R, pts):
    for x, y in pts:
        for _ in range(L3(14, 5, 2)): blade(mb, R, (x+R.gauss(0, .045), y+R.gauss(0, .04), -.015), R.uniform(.05, .13), L3(.018, .032, .06), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((1, 2)), .8)

def hv_comb(mb, R, c, w, h, cell=.024, th=.03, ragged=False, both=False):
    """Favo nel piano XZ, faccia verso -Y: celle esagonali in rilievo sul pane di cera."""
    c = Vector(c); front = lambda q: Vector((0, -1, 0))
    k = L3(1, 1.6, 0)
    def inside(x, z): return (abs(x) <= w/2 and abs(z) <= h/2) and (not ragged or (x/(w/2))**2*.55+(max(0, -z)/(h/2))**2*.8 < 1)
    hv_blob(mb, c, w/2*1.03, th/2, h/2*(1.0 if ragged else .7), '#C8820E', .9) if ragged else None
    if not ragged:
        with tint(mb, '#C8820E'): plank(mb, R, c, (w, th, h), bev=.004)
    for sg in ((-1, 1) if both else (-1,)):
        y = sg*(th/2+.004)
        if not k:
            continue
        a = cell*k; row = 0; z = -h/2+a*.9
        while z < h/2-a*.6:
            x = -w/2+a+(a*.87 if row % 2 else 0)
            while x < w/2-a*.7:
                if inside(x, z):
                    V = [c+Vector((x+math.cos(6.283*i/6+.524)*a*f, y+sg*dy, z+math.sin(6.283*i/6+.524)*a*f)) for f, dy in ((1.0, .0), (.72, .006), (.62, -.001)) for i in range(6)]
                    V.append(c+Vector((x, y-sg*.001, z)))
                    fill = R.choice(('#B86A04', '#D88A0A', '#E89C14', '#F2C040'))
                    Cc = [hv_col(HV_WAX, .95)]*6+[hv_col('#F8D468', 1.1)]*6+[hv_col(fill, .8)]*6+[hv_col(fill, 1.05)]
                    F = [(j*6+i, j*6+(i+1) % 6, (j+1)*6+(i+1) % 6, (j+1)*6+i) for j in (0, 1) for i in range(6)]+[(12+i, 12+(i+1) % 6, 18) for i in range(6)]
                    hv_add(mb, V, F, Cc, lambda q: Vector((0, sg, 0)), smooth=False)
                x += a*1.74
            z += a*1.5; row += 1

def hv_legs(mb, R, xs, ys, h, t=.11, grain=0):
    for x in xs:
        for y in ys:
            hv_beam(mb, R, (x*1.015, y*1.015, -.04), (x, y, h), t, grain=grain)
            if C.lod == 0:
                hv_turn(mb, (x+(t/2+.004)*(1 if x > 0 else -1), y, .14), [(0, -.012, '#3A2012', 1), (.010, -.006, '#3A2012', 1), (.010, .006, '#4A2A18', 1), (0, .012, '#4A2A18', 1)], n=6)

# ---------- 1. il modulo del concept: tronchi cavi impilati a piramide sul banco
def forest_log_hives(R):
    """Sette tronchi piu' il grande cavo al centro, sul banco a due ripiani; fori di volo, favo che cola e api."""
    mb = MB(); X = .55; Y = .50; T = .60
    hv_legs(mb, R, (-X+.06, X-.06), (-Y+.04, Y-.04), T-.08, grain=3)
    for y in (-Y, Y): hv_beam(mb, R, (-X-.09, y, T-.05), (X+.09, y, T-.05), .10, grain=3, ends=(1, 1))   # telaio: traversi davanti e dietro
    for x in (-X, X): hv_beam(mb, R, (x, -Y-.09, T-.058), (x, Y+.09, T-.058), .095, grain=2, ends=(1, 1))
    for i in range(7):                                                                             # assi del piano
        x = -X+.10+i*(2*X-.20)/6; hv_plank(mb, R, (x, 0, T-.025), (.135, 2*Y-.05, .035), long=1)
    for x in (-X+.06, X-.06): hv_beam(mb, R, (x, -Y+.05, .19), (x, Y-.05, .19), .06, .08, grain=2)
    hv_beam(mb, R, (-X+.06, Y-.06, .20), (X-.06, Y-.06, .20), .055)
    for i in range(6):                                                                             # ripiano basso a doghe
        x = -X+.135+i*(2*X-.27)/5; dy = R.uniform(-.015, .015); ly = 2*Y+R.uniform(-.03, .03)
        hv_plank(mb, R, (x, dy, .245), (.135, ly, .032), long=1, grain=3)
    for sg in (-1, 1):
        hv_beam(mb, R, (sg*(X-.07), -Y+.04, T-.30), (sg*(X-.26), -Y+.04, T-.09), .055, grain=1)     # saette
        for y in (-Y+.04, Y-.06):                                                                  # zeppe a punta
            x = sg*(X+.015)
            with tint(mb, '#84502C'): log(mb, R, (x, y+.05, T-.05), (x-sg*.035, y, T+.15), .040, .012, wob=.05, seg=1)
            with tint(mb, '#74452A'): log(mb, R, (x, y-.05, T-.05), (x-sg*.02, y, T+.07), .030, .016, wob=.05, seg=1)
        for y in (-Y, Y): hv_lash(mb, R, sg*(X-.005), y, T-.05, sg)
    # posizioni lette dal concept (x, z sopra il piano, raggio, foro, testa davanti, testa dietro)
    logs = ((-.325, .130, .135, 0., -.545, .52), (-.315, .365, .132, .050, -.50, .55), (-.225, .575, .122, 0., -.53, .50),
            (.350, .140, .128, .034, -.47, .53), (.335, .355, .120, .046, -.44, .50), (.255, .580, .122, 0., -.40, .52), (.015, .685, .150, .058, -.485, .54))
    for x, z, r, h, yf, yb in logs: hv_log(mb, R, (x, yf, T+z), (x+R.uniform(-.008, .008), yb, T+z+R.uniform(-.006, .006)), r, h)
    hv_log(mb, R, (.01, -.47, T+.232), (.01, .50, T+.232), .232, .122, depth=.34, bark='#A8743C')   # il tronco grande cavo
    hv_log(mb, R, (-.01, -.30, T+.470), (.0, .50, T+.470), .085, hidden=True)                                    # riempitivo nascosto dietro
    hv_plank(mb, R, (.03, -.555, T+.040), (.27, .17, .075), long=0, col='#A87040', rz=-3, bev=.014)   # predellino di volo
    # favo che sporge dal foro e cola sul predellino e sul telaio
    hv_comb(mb, R, (.01, -.445, T+.165), .15, .085, cell=.018, th=.035, ragged=True)
    for x, z, l in ((-.035, .135, .055), (.02, .128, .045), (.052, .140, .03)): hv_drip(mb, x, -.475, T+z, l, .009)
    hv_blob(mb, (.05, -.60, T+.079), .070, .035, .009, HV_HONEY, 1.05)
    hv_drip(mb, .075, -.644, T+.080, .085, .012); hv_drip(mb, .030, -.645, T+.072, .055, .009)
    hv_drip(mb, .12, -Y-.056, T-.002, .11, .010)
    for p, az in (((-.04, -.50, T+.215), .3), ((.045, -.49, T+.245), 2.6), ((.07, -.56, T+.095), 1.1)): hv_bee(mb, R, p, 1.0, az, fly=False)
    for p, az in (((-.33, -.20, T+.50), 1.4), ((.20, -.38, T+.71), .5)): hv_bee(mb, R, p, .85, az, fly=False)
    for p in ((-.80, -.42, 1.02), (-.74, -.30, 1.30), (.68, -.45, 1.36), (.76, -.20, 1.04), (.36, -.55, 1.55)): hv_bee(mb, R, p, 1.15)
    for x, y, h in ((-X-.08, -Y+.03, .29), (-X-.01, Y-.02, .31), (X+.06, -Y+.10, .30), (-X+.16, -Y-.05, .15)): hv_sprig(mb, R, x, y, h)
    for x in (-X+.06, X-.06):                                                                      # zolle di muschio e ciuffi fitti ai piedi
        for y in (-Y+.04, Y-.04):
            for _ in range(L3(2, 1, 0)): cushion(mb, R, Vector((x+R.uniform(-.09, .09), y+R.uniform(-.07, .03), -.012)), R.uniform(.045, .07), R.choice(('#5F7A34', '#6E8A3C', '#8A9A48')))
    hv_grass(mb, R, [(sx_*(X-.06)+dx, sy_*(Y-.04)-.02) for sx_ in (-1, 1) for sy_ in (-1, 1) for dx in (-.055, .065)])
    return mb, [((-X-.06, -Y-.08, .06), (X+.06, Y+.08, T)), ((-.47, -.54, T), (.48, .55, T+.66)), ((-.25, -.48, T+.66), (.30, .52, T+.84))]

# ---------- 2. variante: due arnie a tronco su cavalletto, coperte da lastre di corteccia
def forest_log_hive_single(R):
    mb = MB(); T = .56
    for y in (-.36, .36):                                                                          # due cavalletti: gambe a X e traversa
        for sg in (-1, 1):
            hv_beam(mb, R, (sg*.52, y, -.04), (-sg*.02+sg*.22, y+sg*.012, T-.06), .085)
        hv_beam(mb, R, (-.52, y-.052, T-.05), (.52, y-.052, T-.05), .095, .10)
        hv_beam(mb, R, (-.40, y+.05, .20), (.40, y+.05, .20), .055)
        for sg in (-1, 1):
            if C.lod < 2:
                for j in range(L3(3, 2, 0)):
                    x = sg*.27+j*.027-.027; cord(mb, [Vector((x, y+dy, T-.05+dz)) for dy, dz in ((-.108, -.058), (-.108, .058), (.03, .058), (.03, -.058), (-.108, -.058))], .012, HV_ROPE)
            with tint(mb, '#7C4A28'): log(mb, R, (sg*.485, y-.02, T-.02), (sg*.47, y-.02, T+.14), .035, .014, wob=.05, seg=1)
    for x in (-.17, .17): hv_beam(mb, R, (x, -.41, .235), (x, .41, .235), .11, .035)
    hv_log(mb, R, (-.225, -.53, T+.215), (-.215, .52, T+.215), .225, .085, depth=.30, bark='#9E6834')
    hv_log(mb, R, (.230, -.48, T+.185), (.225, .55, T+.19), .195, .060, depth=.26, bark='#8E5A2C')
    for x, zc, r, ys, w in ((-.22, T+.215, .225, -.50, .46), (.23, T+.19, .195, -.45, .40)):          # tettucci di corteccia sovrapposti
        for j in range(3):
            y0 = ys+j*.34; y1 = y0+.40; lift = .012*(2-j)
            n = L3(8, 5, 2); V, Cc, Uv = [], [], []; col = R.choice(('#6E3E24', '#7E4A2A', '#66381F'))
            for yy, dz in ((y0, lift+.012), (y1, lift-.004)):
                for i in range(n+1):
                    a = math.radians(lerp(38, 142, i/n)); q = r+.030+dz+.008*n3((i*2., yy*5, x), 1.)
                    V.append(Vector((x+math.cos(a)*q*1.04, yy+.02*n3((i*1.7, j, x), 1.), zc+math.sin(a)*q))); Cc.append(hv_col(col, (1.3 if i % 2 else .72)*(1 if yy == y0 else .88))); Uv.append(uv(CLEAN, .1+.8*(yy == y1), i/n))
            V += [v-Vector((0, 0, .028)) for v in V]; Cc += [hv_col('#4A2814')]*len(Cc); h = 2*(n+1); Uv += Uv
            top = [(i, i+1, n+2+i, n+1+i) for i in range(n)]; mid = Vector((x, (y0+y1)/2, zc))
            hv_add(mb, V, top, Cc, lambda c: c-Vector((mid.x, c.y, mid.z)), uvs=Uv, smooth=False)
            hv_add(mb, V, [tuple(h+k for k in f) for f in top], Cc, lambda c: Vector((mid.x, c.y, mid.z))-c, smooth=False)
            hv_add(mb, V, [(i, i+1, h+i+1, h+i) for i in range(n)], [hv_col('#B8804A')]*len(V), lambda c: Vector((0, -1, 0)), smooth=False)
            hv_add(mb, V, [(n+1+i, n+2+i, h+n+2+i, h+n+1+i) for i in range(n)], Cc, lambda c: Vector((0, 1, 0)), smooth=False)
            hv_add(mb, V, [(0, n+1, h+n+1, h), (n, 2*n+1, h+2*n+1, h+n)], Cc, lambda c: c-mid, smooth=False)
        with tint(mb, '#8C8890'): boulder(mb, R, (x, -.05+R.uniform(-.1, .1), zc+r+.045), (.17, .14, .09))
    hv_plank(mb, R, (-.215, -.575, T+.075), (.22, .13, .055), col='#A87040', rz=4)
    hv_comb(mb, R, (-.225, -.505, T+.170), .12, .07, cell=.016, th=.030, ragged=True)
    for x, z, l in ((-.255, .145, .05), (-.205, .140, .065)): hv_drip(mb, x, -.535, T+z, l, .008)
    hv_blob(mb, (-.20, -.61, T+.104), .055, .03, .008, HV_HONEY, 1.05); hv_drip(mb, -.19, -.642, T+.100, .09, .011)
    for p, az in (((-.26, -.57, T+.12), .4), ((.20, -.50, T+.215), 2.4)): hv_bee(mb, R, p, 1.0, az, fly=False)
    for p in ((-.62, -.35, 1.05), (-.05, -.68, 1.16), (.55, -.30, 1.12), (.30, -.20, 1.34)): hv_bee(mb, R, p, 1.15)
    for x, y, h in ((-.57, -.36, .24), (.56, .30, .28), (.55, -.40, .20)): hv_sprig(mb, R, x, y, h)
    moss_run(mb, R, lambda t: Vector(((-.5 if t < .5 else .5), -.36 if (t*4) % 2 < 1 else .36, .0)), 10, (.04, .08))
    hv_grass(mb, R, [(x, y) for x in (-.5, .5) for y in (-.36, .36)])
    return mb, [((-.54, -.42, .06), (.54, .42, T)), ((-.46, -.54, T), (.44, .57, T+.48))]

def hv_jar(mb, R, x, y, z, r, h, cloth=None, honey='#E8920E'):
    """Vasetto ambrato: vetro pieno di miele, collo, tappo di sughero o pezza legata."""
    k = [(0, 0, honey, .55), (r*.80, .0, honey, .6), (r, h*.10, honey, .75), (r*1.03, h*.40, honey, 1.0), (r, h*.66, '#F2AC28', 1.1), (r*.78, h*.78, '#F8C850', 1.05), (r*.60, h*.82, '#F6D27A', .95), (r*.66, h*.90, '#F8DC90', 1.0), (r*.56, h*.91, '#C89040', .8)]
    hv_turn(mb, (x, y, z), k, stripe=.55)
    if cloth:
        hv_turn(mb, (x, y, z), [(r*.86, h*.82, cloth, .75), (r*.70, h*.90, cloth, .95), (r*.74, h*.97, cloth, 1.1), (r*.40, h*1.02, cloth, 1.15), (0, h*1.04, cloth, 1.1)], n=L3(16, 9, 5))
        if C.lod < 2: cord(mb, [Vector((x+math.cos(6.283*i/10)*r*.75, y+math.sin(6.283*i/10)*r*.75, z+h*.89)) for i in range(11)], .006, HV_ROPE)
    else:
        hv_turn(mb, (x, y, z), [(r*.50, h*.89, '#A8743E', .8), (r*.55, h*1.02, '#C49256', 1.0), (0, h*1.03, '#D2A468', 1.1)], n=L3(12, 8, 5))

def hv_crock(mb, R, x, y, z, s, col=HV_CLAY, lid=True, open_=False):
    """Orcio di coccio panciuto con fascia dipinta, manici e coperchio di legno o miele a vista."""
    P_ = [(0, 0, col, .45), (.62, 0, col, .55), (.86, .14, col, .72), (1.0, .40, col, .95), (.99, .56, '#E0B060', 1.0), (.96, .62, col, 1.05), (.76, .84, col, 1.15), (.56, .93, col, .85), (.68, 1.02, col, 1.2), (.58, 1.06, col, .7)]
    hv_turn(mb, (x, y, z), [(a*s, b*s*1.25, c, k) for a, b, c, k in P_], stripe=.3)
    H = 1.06*s*1.25
    if open_: hv_turn(mb, (x, y, z), [(.58*s, H-.01*s, '#C87408', .8), (.3*s, H-.02*s, HV_HONEY, 1.1), (0, H-.015*s, '#F8B428', 1.15)])
    elif lid:
        hv_turn(mb, (x, y, z), [(.64*s, H-.02*s, '#8A5430', .7), (.66*s, H+.09*s, '#9A6036', 1.0), (.50*s, H+.11*s, '#B07444', 1.1), (0, H+.12*s, '#B07444', 1.05)])
        hv_turn(mb, (x, y, z), [(.12*s, H+.11*s, '#7A4A28', .9), (.17*s, H+.24*s, '#8A5430', 1.1), (0, H+.27*s, '#9A6036', 1.0)], n=L3(10, 7, 5))
    else: hv_turn(mb, (x, y, z), [(.58*s, H-.02*s, col, .4), (0, H-.04*s, col, .3)])
    if C.lod < 2:
        for sg in (-1, 1):
            cord(mb, [Vector((x+sg*s*a, y, z+s*1.25*b)) for a, b in ((.78, .80), (1.02, .84), (1.10, .72), (.98, .62))], .12*s, '#8A4024')

def hv_bucket(mb, R, x, y, z, r=.17, h=.28):
    """Secchio a doghe con due cerchi di ferro, manico e miele dentro."""
    n = L3(14, 9, 6)
    for i in range(n):
        a0, a1 = 6.283*i/n+.006, 6.283*(i+1)/n-.006; col = hv_col(R.choice(HV_WOOD), R.uniform(.95, 1.2))
        zt = h+R.uniform(-.008, .01)
        V = [Vector((x+math.cos(a)*q, y+math.sin(a)*q, z+zz)) for q, zz in ((r*.84, 0), (r, zt), (r-.028, zt), (r*.84-.028, .02)) for a in (a0, a1)]
        hv_add(mb, V, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], [col]*8, lambda c: Vector((0, 0, 1)) if abs(c.z-z-zt) < .02 else (c-Vector((x, y, c.z)))*(1 if math.hypot(c.x-x, c.y-y) > r*.91-.012 else -1), rct=CLEAN, smooth=False)
    for t in (.16, .76):
        q = r*lerp(.84, 1., t)+.006
        hv_turn(mb, (x, y, z), [(q-.002, h*t-.020, HV_IRON, .7), (q+.006, h*t-.016, HV_IRON, 1.0), (q+.010, h*t+.016, HV_IRON, 1.25), (q+.002, h*t+.022, HV_IRON, .8)], n=n)
    hv_turn(mb, (x, y, z), [(r-.026, h*.84, '#C87408', .8), (r*.5, h*.855, HV_HONEY, 1.1), (0, h*.85, '#F8B428', 1.15)], n=n)
    cord(mb, [Vector((x-r*.98*math.cos(a), y-r*.62*math.sin(a), z+h*.90+r*.55*math.sin(a))) for a in (math.pi*i/L3(12, 8, 4) for i in range(L3(12, 8, 4)+1))], .011, HV_IRON)

def hv_frame(mb, R, c, w=.30, h=.24, comb=True, rz=0):
    """Telaio di legno col favo, in piedi nel piano XZ."""
    with put(mb, c[0], c[1], c[2], rz):
        for z, l in ((h/2, w+.08), (-h/2, w)): hv_plank(mb, R, (0, 0, z), (l, .045, .028), col='#B27844', bev=.006)
        for sg in (-1, 1): hv_plank(mb, R, (sg*(w/2-.012), 0, 0), (.028, .045, h), long=2, col='#A06A3A', bev=.006)
        if comb: hv_comb(mb, R, (0, 0, -.002), w-.05, h-.028, cell=.022, th=.026, both=False)

# ---------- 3. banco del miele
def forest_honey_bench(R):
    mb = MB(); X = .86; Y = .37; T = .84
    hv_legs(mb, R, (-X+.08, X-.08), (-Y+.07, Y-.07), T-.06, .095)
    for y in (-Y+.07, Y-.07): hv_beam(mb, R, (-X+.02, y, T-.09), (X-.02, y, T-.09), .05, .085)
    for x in (-X+.08, X-.08):
        hv_beam(mb, R, (x, -Y+.07, T-.095), (x, Y-.07, T-.095), .05, .08); hv_beam(mb, R, (x, -Y+.07, .20), (x, Y-.07, .20), .055, .07)
    for j in range(5): hv_plank(mb, R, (R.uniform(-.015, .015), -Y+.075+j*.148, T-.028), (2*X+R.uniform(-.03, .05), .142, .056), col=R.choice(('#96602F', '#8A5430', '#A06A38')))
    for j in range(4): hv_plank(mb, R, (0, -.225+j*.15, .25), (2*X-.13+R.uniform(-.03, .03), .135, .030))
    for sg in (-1, 1): hv_beam(mb, R, (sg*(X-.11), -Y+.07, T-.34), (sg*(X-.31), -Y+.07, T-.10), .05)
    # torchio: vassoio, gabbia a doghe con cerchi, piatto, vite e traversa fra due montanti
    px, py = -.50, .04
    hv_plank(mb, R, (px, py, T+.022), (.44, .40, .045), col='#7A4A2A')
    for sg in (-1, 1):
        hv_plank(mb, R, (px, py+sg*.19, T+.06), (.44, .025, .04), col='#8A5430'); hv_plank(mb, R, (px+sg*.21, py, T+.06), (.025, .36, .04), long=1, col='#8A5430')
        hv_beam(mb, R, (px+sg*.19, py, T+.02), (px+sg*.19, py, T+.60), .060, col='#6E4026')
    hv_beam(mb, R, (px-.25, py, T+.575), (px+.25, py, T+.575), .075, .08, col='#86522E')
    n = L3(16, 10, 6)
    for i in range(n):
        a = 6.283*i/n; q = .128
        hv_plank(mb, R, (px+math.cos(a)*q, py+math.sin(a)*q, T+.175), (.022, 6.283*q/n*.68, .26), long=2, col=R.choice(('#A86C38', '#96602F')), rz=math.degrees(a), bev=.005)
    hv_turn(mb, (px, py, T), [(.11, .04, '#C87408', .7), (.11, .27, '#D8860C', .95), (0, .275, HV_HONEY, 1.0)])                          # la massa dei favi
    for z in (.105, .25): hv_turn(mb, (px, py, T), [(.140, z-.018, HV_IRON, .7), (.148, z-.012, HV_IRON, 1.0), (.149, z+.014, HV_IRON, 1.25), (.141, z+.019, HV_IRON, .8)])
    hv_turn(mb, (px, py, T), [(0, .305, '#6E4026', .8), (.115, .305, '#8A5430', .85), (.118, .345, '#A87040', 1.05), (0, .35, '#B07848', 1.1)])
    hv_turn(mb, (px, py, T), [(.030, .34, HV_IRON, .9), (.028, .66, HV_IRON, 1.1), (0, .665, HV_IRON, 1.2)], n=L3(10, 7, 5))
    if C.lod == 0: cord(mb, [Vector((px+math.cos(i*.9)*.032, py+math.sin(i*.9)*.032, T+.36+i*.0042)) for i in range(48)], .007, '#8A8A94')
    with tint(mb, '#9A6434'): log(mb, R, (px-.17, py-.01, T+.655), (px+.17, py+.01, T+.655), .022, .022, wob=.04, seg=1)
    for sg in (-1, 1): hv_blob(mb, (px+sg*.18, py+sg*.01, T+.655), .032, .032, .032, '#8A5430')
    hv_plank(mb, R, (px, py-.225, T+.042), (.075, .10, .020), col='#6E4026'); hv_drip(mb, px, py-.285, T+.048, .20, .012)
    hv_bucket(mb, R, px-.02, -Y-.17, 0, .175, .29)
    hv_drip(mb, px, -Y+.0, T-.002, .13, .010); hv_blob(mb, (px, -Y+.04, T+.001), .045, .05, .006, HV_HONEY, 1.05)
    # rastrelliera dei telai, in fondo al banco
    for x in (-.20, .46):
        for sg in (-1, 1): hv_plank(mb, R, (x, .21+sg*.075, T+.035), (.06, .05, .07), col='#7A4A2A')
        hv_plank(mb, R, (x, .21, T+.013), (.075, .22, .026), long=1, col='#86522E')
    hv_frame(mb, R, (-.035, .21, T+.170), .31, .27, rz=5); hv_frame(mb, R, (.305, .215, T+.170), .31, .27, rz=-4)
    # tagliere con un pezzo di favo e il coltello
    hv_plank(mb, R, (.02, -.14, T+.016), (.40, .25, .030), col='#C08A52', rz=-6, bev=.008)
    with put(mb, -.05, -.12, T+.060, -10, -82): hv_comb(mb, R, (0, 0, 0), .19, .14, cell=.020, th=.045)
    hv_blob(mb, (-.02, -.205, T+.034), .10, .045, .006, HV_HONEY, 1.1)
    with put(mb, .13, -.19, T+.040, 24):
        V = [Vector(p) for p in ((-.02, -.022, 0), (.13, -.020, 0), (.17, .004, 0), (.13, .016, 0), (-.02, .016, 0))]; V += [v+Vector((0, 0, .006)) for v in V]
        hv_add(mb, [mb_v for mb_v in V], [(5, 6, 7, 8, 9)]+[(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)], [hv_col('#B8BCC4', 1.05)]*10, lambda c: c-Vector((.06, -.002, -.01)), smooth=False)
        hv_plank(mb, R, (-.085, -.003, .004), (.125, .034, .026), col='#5E3620', bev=.008)
    # vasetti e orci
    hv_jar(mb, R, .50, -.17, T, .068, .17, cloth='#D8C49A'); hv_jar(mb, R, .65, -.21, T, .052, .125); hv_jar(mb, R, .36, -.24, T, .045, .11, cloth='#A8442C')
    hv_jar(mb, R, .645, -.04, T, .072, .19); hv_jar(mb, R, .50, .02, T, .050, .135, cloth='#5E7A48')
    hv_crock(mb, R, .70, .18, T, .115)
    hv_crock(mb, R, -.10, .0, .265, .15, lid=True); hv_crock(mb, R, .28, -.04, .265, .125, '#8E4A30', open_=True); hv_crock(mb, R, .62, .02, .265, .135, '#B06034')
    for x, y in ((-.55, .10), (-.40, -.09)): hv_jar(mb, R, x, y, .265, .058, .15, cloth='#D8C49A')
    # mestolo da miele nell'orcio aperto
    with tint(mb, '#B27844'): log(mb, R, (.29, -.05, .45), (.43, -.17, .60), .012, .010, wob=.03, seg=1)
    for p in ((-.12, -.06, T+.40), (.58, -.30, T+.34)): hv_bee(mb, R, p, 1.1)
    hv_bee(mb, R, (.06, -.09, T+.090), 1.0, 2.2, fly=False)
    for x, y in ((X-.02, -Y-.02), (-X+.02, Y)): hv_sprig(mb, R, x, y, .22, 5)
    hv_grass(mb, R, [(sx_*(X-.08), sy_*(Y-.07)) for sx_ in (-1, 1) for sy_ in (-1, 1)])
    return mb, [((-X-.02, -Y-.02, .06), (X+.02, Y+.02, T)), ((px-.25, -.20, T), (px+.25, .24, T+.70)), ((px-.20, -Y-.36, 0), (px+.16, -Y, .32))]

def hv_candle(mb, R, x, y, ztop, l, r, col):
    """Candela a immersione appesa per lo stoppino: fusto rastremato a colature."""
    z = ztop-l
    hv_turn(mb, (x, y, z), [(0, -.004, col, .7), (r*.85, 0, col, .8), (r*1.08, l*.10, col, .95), (r, l*.35, col, 1.08), (r*.86, l*.62, col, 1.1), (r*.62, l*.90, col, 1.15), (r*.25, l, col, 1.0)], n=L3(9, 6, 4), stripe=.25)

def hv_cake(mb, R, x, y, z, r, h, col=HV_WAX):
    """Pane di cera: forma tonda col bordo smussato e la faccia segnata al centro."""
    hv_turn(mb, (x, y, z), [(0, 0, col, .6), (r*.86, 0, col, .7), (r, h*.35, col, .9), (r*.97, h*.78, col, 1.0), (r*.86, h, col, 1.18), (r*.50, h*1.02, col, 1.08), (r*.44, h*.97, col, .9), (r*.36, h*1.03, col, 1.1), (0, h*1.04, col, 1.12)], n=L3(18, 10, 6))

def hv_smoker(mb, R):
    """Affumicatore: latta col cappuccio a becco, griglia di protezione e mantice di cuoio; origine a terra."""
    hv_turn(mb, (0, 0, 0), [(0, 0, HV_IRON, .5), (.092, 0, HV_IRON, .7), (.098, .03, '#8A8C94', 1.2), (.090, .045, '#74767E', 1.0), (.090, .25, '#80828A', 1.05), (.100, .265, '#8A8C94', 1.25), (.096, .29, HV_IRON, .8)], stripe=.4)
    with put(mb, 0, 0, .288, 0, 0, 0):
        hv_turn(mb, (0, 0, 0), [(.096, 0, '#74767E', .9), (.080, .05, '#80828A', 1.1), (.050, .095, '#8A8C94', 1.2), (.036, .11, HV_IRON, .9)], stripe=.4)
        with put(mb, 0, 0, .10, 0, 0, 38):
            hv_turn(mb, (0, 0, 0), [(.040, 0, '#74767E', .9), (.030, .085, '#80828A', 1.1), (.033, .10, '#8A8C94', 1.3), (.022, .101, '#201814', 1.0), (0, .09, '#140E0A', 1.0)], stripe=.3)
    if C.lod < 2:
        for i in range(5):
            a = math.radians(200+i*35); cord(mb, [Vector((math.cos(a)*.105, math.sin(a)*.105, z)) for z in (.05, .24)], .006, HV_IRON)
        for z in (.05, .24): cord(mb, [Vector((math.cos(a)*.106, math.sin(a)*.106, z)) for a in (math.radians(185+i*17) for i in range(11))], .007, HV_IRON)
    for x, t in ((.105, -6), (.200, 8)):                                                          # tavolette del mantice, con il cuoio a pieghe in mezzo
        with tint(mb, '#96602F'): plank(mb, R, (x, 0, .17), (.022, .14, .24), Matrix.Rotation(math.radians(t), 4, 'Y'), long=2, bev=.007)
    n = L3(7, 4, 2)
    for i in range(n):
        t = (i+.5)/n; z = .065+.21*t; w = lerp(.055, .12, t); q = .062 if i % 2 else .045
        hv_blob(mb, (.152, 0, z), w/2+.004, q, .21/n*.62, '#7A3A24', 1.15 if i % 2 else .8)
    with tint(mb, '#6E4026'): log(mb, R, (.085, 0, .07), (.11, 0, .07), .022, wob=.03, seg=1)

# ---------- 4. rastrelliera della cera e delle candele, con l'affumicatore appoggiato
def forest_wax_rack(R):
    mb = MB(); X = .66; Hh = 1.50
    for sg in (-1, 1):
        x = sg*X
        hv_beam(mb, R, (x*1.02, 0, -.05), (x, 0, Hh+.08), .095)
        hv_beam(mb, R, (x, -.34, .045), (x, .34, .045), .10, .085)                                 # piede a croce e saette
        for s2 in (-1, 1): hv_beam(mb, R, (x, s2*.27, .07), (x, s2*.035, .38), .055)
        for z in (Hh, 1.10, .56):
            if C.lod < 2: wrap(mb, x, 0, z, .068, 3, HV_ROPE)
    for y, z, r in ((0, Hh, .034), (0, 1.10, .030)):
        with tint(mb, '#96602F'): log(mb, R, (-X-.13, y, z), (X+.13, y, z), r, r*.95, wob=.06, seg=3)
    hv_beam(mb, R, (-X, .02, .30), (X, .02, .30), .06, .075)
    for sg in (-1, 1): hv_beam(mb, R, (sg*(X-.05), 0, 1.22), (sg*(X-.23), 0, Hh-.04), .045)
    # ripiano dei pani di cera
    for y in (-.20, .16): hv_beam(mb, R, (-X-.04, y, .53), (X+.04, y, .53), .05, .06)
    for sg in (-1, 1): hv_beam(mb, R, (sg*(X-.01), -.23, .48), (sg*(X-.01), .19, .48), .05, .05)
    for i in range(8): hv_plank(mb, R, (-X+.085+i*(2*X-.17)/7, -.02, .575), (.152, .46, .030), long=1, col=R.choice(('#96602F', '#8A5430', '#A06A38')))
    F = .59
    for x, y, r, k in ((-.45, -.04, .125, 2), (-.17, .03, .115, 2), (.13, -.08, .105, 1), (.42, .02, .130, 2), (.19, .11, .09, 1)):
        z = F
        for j in range(k):
            h = r*.52; hv_cake(mb, R, x+R.uniform(-.012, .012), y+R.uniform(-.012, .012), z, r*(1-.07*j), h, R.choice((HV_WAX, '#E4AC34', '#F4CC62'))); z += h*.96
    # candele a coppie sulle due stanghe
    for i, x in enumerate((-.50, -.33, -.16, .01, .18, .35, .50)):
        l = R.uniform(.22, .31); col = R.choice(('#F4D684', '#EEC258', '#F6E0A0'))
        for sg in (-1, 1):
            y = sg*.040; zt = Hh-.11-(.02 if sg > 0 else 0)
            cord(mb, [Vector((x+sg*.028, y, zt)), Vector((x+sg*.022, y, Hh+.01)), Vector((x, y*.4, Hh+.040))], .004, '#E8DCC0')
            hv_candle(mb, R, x+sg*.028, y, zt, l*R.uniform(.9, 1.08), .022, col)
    for x in (-.46, -.30, .30, .46):
        l = R.uniform(.15, .19); col = R.choice(('#EEC258', '#E4A83C'))
        for sg in (-1, 1):
            cord(mb, [Vector((x+sg*.022, -.035, 1.02)), Vector((x+sg*.018, -.034, 1.115)), Vector((x, -.01, 1.135))], .004, '#E8DCC0')
            hv_candle(mb, R, x+sg*.022, -.035, 1.02, l*R.uniform(.92, 1.06), .018, col)
    # al centro della stanga bassa, un grappolo di stampi di cera legati
    for x, z, r in ((-.07, .93, .068), (.10, .90, .078)):
        cord(mb, [Vector((x, -.035, z+r*.8)), Vector((x, -.03, 1.10))], .006, HV_ROPE)
        with put(mb, x, -.04, z, 0, 90): hv_cake(mb, R, 0, 0, -.025, r, .05, '#E4A83C')
    # affumicatore appoggiato al montante, orcio e secchio di cera grezza
    with put(mb, X+.13, -.20, .015, -20, 0, -8): hv_smoker(mb, R)
    hv_crock(mb, R, -X+.20, -.02, 0, .14, '#8E4A30', lid=False)
    for _ in range(L3(14, 7, 3)): hv_blob(mb, (-X+.20+R.uniform(-.06, .06), -.02+R.uniform(-.06, .06), .185+R.uniform(0, .025)), .035, .032, .024, R.choice((HV_WAX, '#C8861C', '#F4CC62')))
    hv_plank(mb, R, (0, -.01, .325), (2*X-.12, .22, .030))
    hv_cake(mb, R, .12, -.02, .34, .11, .055); hv_cake(mb, R, -.14, .03, .34, .095, .05, '#E4AC34')
    for p in ((-.62, -.22, 1.28), (.40, -.26, .86)): hv_bee(mb, R, p, 1.1)
    for x, y in ((-X-.08, -.12), (X-.02, .22)): hv_sprig(mb, R, x, y, .24, 5)
    moss_run(mb, R, lambda t: Vector(((-X if t < .5 else X), -.28 if (t*4) % 2 < 1 else .28, .0)), 8, (.04, .08))
    hv_grass(mb, R, [(sx_*X, sy_*.3) for sx_ in (-1, 1) for sy_ in (-1, 1)])
    return mb, [((-X-.14, -.10, .06), (X+.14, .10, Hh+.10)), ((-X, -.24, .06), (X, .20, .72)), ((X+.02, -.34, 0), (X+.36, -.08, .40))]

HIVES = {"forest_log_hives": forest_log_hives, "forest_log_hive_single": forest_log_hive_single, "forest_honey_bench": forest_honey_bench, "forest_wax_rack": forest_wax_rack}
