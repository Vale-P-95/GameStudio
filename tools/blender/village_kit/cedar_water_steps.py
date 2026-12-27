# ---------- Cedar Deep, tavola 103: letto di ruscello a gradoni, versione leggera (stessa sagoma e ingombro di cedar_flora.py).
# Si esegue dopo cedar_flora.py nello stesso namespace, in coda a build.py: rimpiazza il pezzo senza spostare ordine e seme.
# Risparmio: ciottoli sommersi e cuscini di muschio a pochi lati, radici e ceppi piu' radi, felci piene al posto di quelle con alpha, niente gonna d'erba.
def ws_cob(mb, R, p, size, rz, col):
    """Ciottolo sommerso: ellissoide squadrato a pochi lati, chiaro in cima."""
    n, m = L3(7, 6, 4), L3(3, 3, 2); r = S_PAINT[R.randrange(len(S_PAINT))]; sd = R.uniform(0, 90); M_ = Matrix.Rotation(math.radians(rz), 3, 'Z'); base = hx(col); V, cs, us = [], [], []
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n):
            th = 6.2832*i/n+(.5*j if 0 < j < m else 0); d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph))); k = sum(abs(q)**2.8 for q in d)**(-1/2.8); q = d*k*(1+.22*n3(d, 1.3, sd))
            V.append(Vector(p)+M_ @ Vector((q.x*size[0]/2, q.y*size[1]/2, q.z*size[2]/2))); g = .7*step01(.2, .8, d.z)*step01(-.25, .35, n3((V[-1].x*1.6, V[-1].y*1.6, sd), 1.)); cs.append(mix3(tuple(min(1, c*(.55+.55*step01(-.8, .7, d.z))) for c in base), MOSS_[1], g)); us.append(uv(r, .5+.42*d.x, .5+.42*d.y))
    F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(m) for i in range(n)]
    F = [(f[0], f[1], f[2]) if j_ == 0 else f for f, j_ in ((f, i//n) for i, f in enumerate(F))]                      # al polo alto due vertici coincidono: triangoli
    F = [(f[0], f[2], f[3]) if i//n == m-1 else f for i, f in enumerate(F)]
    F = [(f[0], f[1], f[2]) if i < n else f for i, f in enumerate(F)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, us, cs); mb.t = o
def ws_moss(mb, R, p, r, h, fuzz=1.):
    """Cuscino di muschio: la cupola di fl_mossball con meno lati e meta' delle zolle, un poco piu' grandi."""
    p = Vector(p); n, m = L3(10, 7, 5), L3(3, 2, 2); sd = R.uniform(0, 90); V, cs, us = [p+Vector((0, 0, h))], [fl_col(ST_MOSS[2])], [uv(S_PAINT[0], .5, .5)]
    def at(a, t):
        k = 1+.22*n3((math.cos(a)*1.7, math.sin(a)*1.7, sd+t), 1.); z = h*math.cos(t*1.45)*(1+.3*n3((math.cos(a)*2.5*t, math.sin(a)*2.5*t, sd+4), 1.)) if t < 1 else -.03
        return p+Vector((math.cos(a)*r*t*k, math.sin(a)*r*t*k, z))
    for j in range(1, m+1):
        for i in range(n):
            t = j/m; q = at(6.2832*i/n, t); V.append(q); g = min(1, max(0, 1-t*.8+.5*n3((q.x*4, q.y*4, q.z*4), 1., sd)))
            cs.append(fl_col(ST_MOSS[0], .9+.3*g) if g < .35 else fl_col(ST_MOSS[1], .8+.4*g) if g < .75 else fl_col(ST_MOSS[2], .85)); us.append(uv(S_PAINT[0], tri_wave(q.x*.9), tri_wave(q.y*.9)))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs); mb.t = o
    for _ in range(int(L3(48, 7, 0)*r*r*fuzz*1.6)+L3(2, 0, 0)):
        a, t = R.uniform(0, 6.28), math.sqrt(R.random())*.95; q = at(a, t); nn = Vector((q.x-p.x, q.y-p.y, h*.8*(1-t*t)+.15)).normalized()
        st_clump(mb, R, q-nn*.01, nn, R.uniform(.05, .1)*min(1.3, .6+r), R.choice(ST_MOSS[1:]+ST_MOSS[1:2]), h=.55)
def ws_root(mb, P_, rad, sd): great_root(mb, P_, rad, L3(7, 5, 4), L3(11, 6, 3), sd)
def ws_saw(mb, R, c, r, z, n):
    """Taglio di sega a quattro anelli chiari e scuri, senza spacchi."""
    sd = R.uniform(0, 90); K = L3(4, 2, 1); c = Vector(c); V, cs = [c+Vector((0, 0, z))], [fl_col('#8A5030')]
    for j in range(1, K+1):
        for i in range(n):
            a = -6.2832*i/n; q = r*j/K*(1+.07*n3((math.cos(a)*1.5, math.sin(a)*1.5, sd), 1.)); V.append(c+Vector((math.cos(a)*q, math.sin(a)*q, z))); cs.append(fl_col('#E8B878', (1.08 if j % 2 else .72) if j < K else .62))
    F = [(0, 1+(i+1) % n, 1+i) for i in range(n)]+[(1+(j-1)*n+i, 1+(j-1)*n+(i+1) % n, 1+j*n+(i+1) % n, 1+j*n+i) for j in range(1, K) for i in range(n)]
    if (V[F[0][1]]-V[F[0][0]]).cross(V[F[0][2]]-V[F[0][0]]).z < 0: F = [f[::-1] for f in F]
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, [uv(PLASTER, .5+.2*(v.x-c.x)/r, .5+.2*(v.y-c.y)/r) for v in V], cs, smooth=False); mb.t = o
def ws_splinters(mb, R, p, r, h):
    """Testa spezzata: schegge a tre facce."""
    p = Vector(p); k = L3(6, 4, 2)
    for i in range(k):
        a = 6.283*i/k+R.uniform(-.3, .3); b = p+Vector((math.cos(a)*r*.55, math.sin(a)*r*.55, -.03)); V = [b+Vector((math.cos(a+j*2.094)*r*.45, math.sin(a+j*2.094)*r*.45, 0)) for j in range(3)]
        tip = b+Vector((math.cos(a)*r*.15, math.sin(a)*r*.15, h*R.uniform(.35, 1.))); col = R.choice((ST_PALE, '#B8683C', '#C98A52'))
        for j in range(3): fl_tri(mb, [V[j], V[(j+1) % 3], tip], col, shades=(.7, .85, 1.2))
def ws_fern(mb, R, x, y, z, s):
    """Felce piena (senza alpha): fronde ad arco con i lobi a punta."""
    if C.lod == 2: return
    k, m = L3(7, 5, 0), L3(5, 3, 0); p = Vector((x, y, z))
    for i in range(k):
        a = 6.28*i/k+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); l = s*R.uniform(.7, 1.15); col = R.choice(FL_LEAF[:3])
        P_ = [p+d*l*t+Vector((0, 0, l*(1.1*t-1.05*t*t))) for t in (j/m for j in range(m+1))]
        for j in range(m):
            q = l*.22*math.sin(math.pi*min(1, (j+.8)/m))+.02; b, c = P_[j], P_[j+1]
            for sg in (-1, 1): fl_tri(mb, [b, b.lerp(c, .9)+w*sg*q-Vector((0, 0, q*.3)), c], col, shades=(.7, 1.2, .95))
def ws_stream_steps(R):
    """Letto di ruscello a quattro gradoni di scisto (scende verso -Y): canale largo 3 m, lungo 9,6. Piani d'acqua a z = 0,10 0,50 0,90 1,30, ciascuno lungo 2,4 m da y = -4,8."""
    mb = MB(); rg = st_sub(R); B = []; ST_CFG.update(dens=L3(1.6, 1.0, .7), cap=3, drapes=0, leaf=0.)
    for i in range(4):
        y = -4.8+i*2.4; z = .4*i; off = (.0, .2, -.15, .1)[i]
        x = -1.6+off
        while x < 1.55+off:                                                                       # soglia del salto
            w = rg.uniform(.6, .95); w = min(w, 1.65+off-x); fl_rock(mb, R, (x+w/2, y+2.2, z-.3), (w+.03, .62, .66 if i < 3 else .34), rz=rg.uniform(-6, 6), moss=.45 if rg.random() < .6 else 0, cuts=2, depth=(.03, .1)); x += w
        for _ in range(L3(14, 8, 3)):                                                             # meno ciottoli, un poco piu' larghi
            q = rg.uniform(.34, .66); ws_cob(mb, rg, (rg.uniform(-1.3, 1.3)+off, y+rg.uniform(.15, 1.9), z-.04), (q*1.25, q, q*.32), rg.uniform(0, 180), rg.choice(('#4A5266', '#5A6070', '#6A665E')))
        for sg in (-1, 1):
            fl_wall(mb, R, sg*1.95+off, sg*1.95+off+rg.uniform(-.15, .15), y+.05, y+2.35, z+.42, moss=.65, row=.45, wd=L3(.9, .95, 1.7))
            for _ in range(2): ws_moss(mb, R, (sg*(1.85+rg.uniform(0, .3))+off, y+rg.uniform(.3, 2.1), z+.4), rg.uniform(.28, .44), .15, .5)
        B.append(((-1.65+off, y, -.2), (1.65+off, y+2.4, max(.02, z))))
        for sg in (-1, 1): B.append(((min(sg*1.65, sg*2.3)+off, y, -.2), (max(sg*1.65, sg*2.3)+off, y+2.4, z+.42)))
    for sg, ys in ((1, (-2.6, 1.9)), (-1, (-.2, 3.5))):
        for k, y in enumerate(ys):
            z = .4*int((y+4.8)/2.4)+.45; cx, cy = sg*2.9, y+.75; deck = sg > 0 and k == 1; top = 1.66 if deck else z+1.15+.4*k
            fl_bark(mb, R, (cx, cy, -.2), (cx+sg*.05, cy+.05, top), .62, .46, caps=(0, 0), seg=L3(2, 1, 1))
            ws_saw(mb, R, (cx+sg*.05, cy+.05, 0), .47, top-.01, L3(16, 12, 8))
            if not deck: ws_splinters(mb, R, (cx+sg*.22, cy+.18, top-.1), .24, .34); ws_moss(mb, R, (cx-sg*.08, cy-.08, top-.06), .42, .18, .8); ws_moss(mb, R, (cx-sg*.42, cy-.2, top-.75), .24, .12, .7)
            B.append(((cx-.5, cy-.5, -.2), (cx+.5, cy+.5, top)))
            ws_root(mb, [(cx, cy, z+.75), (sg*2.35, y+.3, z+.25), (sg*1.95, y-.1, z-.05), (sg*1.55, y-.45, z-.42), (sg*1.3, y-.9, z-.6)], lambda t: .27*(1-.75*t), y*9+sg)
            ws_root(mb, [(cx, cy-.2, z+.5), (sg*2.55, y-.3, z+.05), (sg*2.45, y-.9, .25), (sg*2.8, y-1.3, -.15)], lambda t: .22*(1-.75*t), y*7)
            ws_root(mb, [(cx, cy, .9), (cx+sg*.55, cy+.2, .35), (cx+sg*1.05, cy+.45, -.15)], lambda t: .2*(1-.7*t), y*5)
    for x in (2.2, 3.15):                                                                         # pianerottolo di tronchi e assi
        with tint(mb, FL_WOOD): log(mb, st_sub(R), (x, 1.5, 1.74), (x, 4.6, 1.74), .13, .12, seg=2)
        st_lash(mb, x, 1.75, 1.74, .16, 3)
    for i in range(8):
        with tint(mb, rg.choice(('#B06A3C', '#9A5832', '#C07A48'))): plank(mb, st_sub(R), (2.68+rg.uniform(-.05, .05), 1.85+i*.36, 1.91), (1.5+rg.uniform(-.08, .1), .34, .08), long=1, bev=.02)
    B.append(((1.95, 1.65, 1.65), (3.4, 4.55, 1.95)))
    for x, y, z_ in ((-3.05, -4.35, .14), (-3.0, -4.0, .14), (-3.02, -4.18, .4)):
        fl_wood(mb, R, (x, y, z_), (x+1.6, y+.62, z_+.04), .16, .14, seg=2)
    st_lash(mb, -2.35, -3.9, .2, .34, 3)
    for x, y, s in ((-2.3, -3.6, .7), (2.35, -.8, .65), (-2.3, 1.2, .7), (2.3, 3.2, .7), (2.4, -4.3, .6)): ws_fern(mb, rg, x, y, .4*int((y+4.8)/2.4)+.4, s)
    st_grass(mb, R, [(-2.0, -4.55, .42), (2.0, -4.55, .42)], .9)                                  # solo due ciuffi d'erba (build.py vuole la superficie dell'erba)
    for _ in range(L3(10, 5, 0)):
        q = rg.uniform(.15, .4); ws_cob(mb, rg, (rg.uniform(-1.5, 1.5), rg.uniform(-5.6, -4.8), -.03), (q*1.3, q, q*.45), rg.uniform(0, 180), rg.choice(('#5A6070', '#74706A', '#8A7A62', '#4E5668')))
    st_leaves(mb, R, -2.0, 2.0, -5.5, -4.9, 16)
    return mb, B
stream_steps = forest_stream_steps = ws_stream_steps
FLORA['forest_stream_steps'] = ALL['forest_stream_steps'] = fl_piece(ws_stream_steps, 7300+13*23)   # stesso seme (14o pezzo di FLORA), stesso posto in ALL
BARE.add('forest_stream_steps')                                                                     # muschio e felci sono gia' nel pezzo: niente gonna d'erba con alpha
