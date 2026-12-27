# ---------- dettagli dei Narrows, tavola 5 "muri": 12 moduli di muro, tetto, scala e sostegno
# Quota 0 = terreno, fronte verso -Y, metri. Usa ashlar (coast_land), beam/plank/cord/ivy_leaf del kit.
DW_PINK, DW_WOOD, DW_WOOD2, DW_STONE, DW_ROCK = '#EC8C7C', '#AE7236', '#8C5A2E', ('#BC9C72', '#A88A66', '#C6A87C', '#9C8262'), ('#9C7C66', '#8A6E5E', '#AC8C70', '#7E6658')
DW_MOSS, DW_IRON, DW_ROPE, DW_TEAL = ('#93A012', '#A6AC18', '#748814'), '#4A3A32', '#C29A5C', '#2E8A84'

def dw_rock(mb, R, c, size, col=None, n=16):
    """Masso spigoloso a facce piane (inviluppo convesso di punti su un ellissoide squadrato)."""
    pts = []
    for _ in range(L3(n, 11, 8)):
        d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized(); k = sum(abs(q)**4 for q in d)**-.25*R.uniform(.82, 1.08)
        pts.append(Vector(c)+Vector((d.x*k*size[0]/2, d.y*k*size[1]/2, d.z*k*size[2]/2)))
    with tint(mb, col or R.choice(DW_ROCK)):
        bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
        cell = R.choice(STONES); ou, ov = R.uniform(.1, .3), R.uniform(.1, .3); vs, F, us, cs = [], [], [], []
        for f in bm.faces:
            nr = f.normal; i, j = [k for k in range(3) if k != max(range(3), key=lambda k: abs(nr[k]))]; k0 = len(vs); sh = 1.14 if nr.z > .6 else .76 if nr.z < -.3 else R.uniform(.88, 1.02)
            for v in f.verts: vs.append(v.co.copy()); us.append(uv(cell, ou+(v.co[i]-c[i])*.5+.25, ov+(v.co[j]-c[j])*.5+.2)); cs.append(sh)
            F.append(tuple(range(k0, len(vs))))
        bm.free(); mb.add(vs, F, us, cs, smooth=False)

def dw_block(mb, R, c, size, cols=DW_STONE, rz=0, ry=0, rx=0):
    with put(mb, c[0], c[1], c[2], rz, rx, ry), tint(mb, R.choice(cols)):
        if not C.lod: hewn_block(mb, R, (0, 0, 0), size); return
        h = [q/2 for q in size]; cell = R.choice(STONES); vs = [(x, y, z) for x in (-h[0], h[0]) for y in (-h[1], h[1]) for z in (-h[2], h[2])]   # da lontano una scatola
        for f, sh in (((0, 1, 3, 2), .9), ((4, 6, 7, 5), .9), ((0, 4, 5, 1), .96), ((2, 3, 7, 6), .9), ((1, 5, 7, 3), 1.08)):
            mb.add([vs[i] for i in f], [(0, 1, 2, 3)], [uv(cell, .2, .2), uv(cell, .7, .2), uv(cell, .7, .7), uv(cell, .2, .7)], [sh]*4, smooth=False)

def dw_tufts(mb, R, x, y, z, k=8, h=.18, r=.07):
    for _ in range(L3(k, max(2, k//2), 2)):
        blade(mb, R, (x+R.gauss(0, r), y+R.gauss(0, r), z), R.uniform(h*.5, h), L3(.028, .045, .08), R.uniform(.25, .75), R.uniform(0, 6.28), 0, .7)

def dw_moss(mb, R, c, rx, ry, h=.05, col=None, tuft=0):
    """Cuscino di muschio dal bordo frastagliato che ricade sul ciglio."""
    n = L3(9, 7, 5); c = Vector(c); a0 = R.uniform(0, 6); rad = [R.uniform(.78, 1.18)*(1 if i % 2 else .82) for i in range(n)]
    ring = lambda k, z, j=.012: [c+Vector((math.cos(a0+2*math.pi*i/n)*rx*rad[i]*k, math.sin(a0+2*math.pi*i/n)*ry*rad[i]*k, z+R.uniform(-j, j))) for i in range(n)]
    rings = [ring(1.02, -.035, .025), ring(.92, h*.45), ring(.55, h*.85)] if not C.lod else [ring(1., -.02), ring(.66, h*.8)]
    vs = [v for r_ in rings for v in r_]+[c+Vector((0, 0, h))]; m = len(rings)
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)]
    cs = [(.58, .9, 1.05)[min(j, 2)]*R.uniform(.92, 1.08) for j in range(m) for i in range(n)]+[1.1]
    with tint(mb, col or R.choice(DW_MOSS)): mb.add(vs, F, [uv(PLASTER, .5+(v.x-c.x)*.6, .5+(v.y-c.y)*.6) for v in vs], cs, smooth=True)
    if tuft: dw_tufts(mb, R, c.x, c.y, c.z+h*.6, tuft, .13, rx*.45)

def dw_flower(mb, R, p, k=3):
    p = Vector(p)
    for _ in range(L3(k, 2, 0)):
        q = p+Vector((R.gauss(0, .05), R.gauss(0, .05), R.gauss(0, .025))); s = .028
        with tint(mb, '#F2EAD2'):
            mb.add([q+Vector((-s, 0, 0)), q+Vector((0, -s, .006)), q+Vector((s, 0, 0)), q+Vector((0, s, .006))], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [1.1]*4, smooth=False)

def dw_vine(mb, R, pts, k, s=.11, n=(0, -1, .25), spread=.07):
    """Tralcio d'edera lungo una spezzata, con k foglie."""
    P_ = [Vector(p) for p in pts]
    for a, b in zip(P_, P_[1:]):
        if C.lod < 2: twig(mb, a, b, .013, .010)
    for i in range(L3(k, k*2//3, k//4)):
        t = (i+R.random())/max(1, L3(k, k*2//3, k//4))*(len(P_)-1); j = min(int(t), len(P_)-2); p = P_[j].lerp(P_[j+1], t-j)
        ivy_leaf(mb, R, p+Vector((R.gauss(0, spread), R.gauss(0, spread*.3), R.gauss(0, spread))), Vector(n)+Vector((R.gauss(0, .3), R.gauss(0, .3), R.gauss(0, .2))), s*R.uniform(.7, 1.3), R.choice(IVY), back=C.lod == 0)

def dw_sweep(mb, R, pts, w, t, side=(1, 0, 0), col=None, rect_=None, caps=True):
    """Trave a sezione rettangolare lungo una spezzata: w lungo `side`, t perpendicolare."""
    P_ = [Vector(p) for p in pts]; s_ = Vector(side).normalized(); vs = []; r = rect_ or None
    with tint(mb, col or DW_WOOD):
        r = r or R.choice(WOODS); D = 0.; us = []
        for i, p in enumerate(P_):
            d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); u = s_.cross(d).normalized()
            if i: D += (p-P_[i-1]).length
            vs.append([p+s_*a*w/2+u*b*t/2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        L = 0.
        for i, (A, B) in enumerate(zip(vs, vs[1:])):
            l = (P_[i+1]-P_[i]).length; u0, u1 = L/2.4 % .5, L/2.4 % .5+l/2.4; L += l
            for k in range(4):
                j = (k+1) % 4; sh = (.8, .94, 1.12, .94)[k]
                mb.add([A[k], A[j], B[j], B[k]], [(0, 1, 2, 3)], [uv(r, u0, .15), uv(r, u0, .85), uv(r, u1, .85), uv(r, u1, .15)], [sh]*4, smooth=False)
        if caps:
            er = R.choice(ENDS)
            for q, f in ((vs[0], (3, 2, 1, 0)), (vs[-1], (0, 1, 2, 3))):
                mb.add([q[i] for i in f], [(0, 1, 2, 3)], [uv(er, .15, .15), uv(er, .85, .15), uv(er, .85, .85), uv(er, .15, .85)], [.95]*4, smooth=False)

def dw_plank(mb, R, c, size, col=DW_WOOD, long=0, ry=0, rz=0, rx=0, bev=.018):
    with put(mb, c[0], c[1], c[2], rz, rx, ry), tint(mb, col): plank(mb, R, (0, 0, 0), size, long=long, bev=bev)

def dw_bolt(mb, x, y, z, r=.022, sg=-1, col=DW_IRON):
    """Testa di chiodo bombata che sporge verso sg*Y."""
    q = [Vector((x+math.cos(a)*r, y, z+math.sin(a)*r)) for a in (k*math.pi/3 for k in range(6))]; tip = Vector((x, y+sg*r*.8, z))
    F = [((k+1) % 6, k, 6) if sg > 0 else (k, (k+1) % 6, 6) for k in range(6)]
    with tint(mb, col): mb.add(q+[tip], F, [uv(IRON, .4, .4)]*7, [.8]*6+[1.5], smooth=False)

def dw_tube(mb, pts, r, col=DW_IRON, n=6, cell=None):
    P_ = [Vector(p) for p in pts]; vs = []; n = L3(n, 5, 3)
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 1, 0))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d)
        vs += [p+(s_*math.cos(2*math.pi*k/n)+t*math.sin(2*math.pi*k/n))*r for k in range(n)]
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(P_)-1) for k in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(P_)-1)*n, len(P_)*n))]
    with tint(mb, col): mb.add(vs, F, [uv(cell or IRON, .3+.04*(i % n), .5) for i in range(len(vs))], [1.+.25*(i % n == 1) for i in range(len(vs))])

def dw_base(mb, R, x0=-1.5, x1=1.5, d=.56, h=.3, k=6, z0=0., moss=7):
    """Zoccolo di conci con muschio ed erba al piede."""
    w = [R.uniform(.8, 1.2) for _ in range(k)]; s = (x1-x0)/sum(w); x = x0
    for q in w:
        dw_block(mb, R, (x+q*s/2, 0, z0+h/2-.02), (q*s-.008, d+R.uniform(-.04, .04), h+.04+R.uniform(-.015, .01))); x += q*s
    for _ in range(L3(moss, moss//2, 2)):
        x, sg = R.uniform(x0+.1, x1-.1), R.choice((-1, -1, 1))
        dw_moss(mb, R, (x, sg*d/2, z0+R.choice((0., 0., h-.02))), R.uniform(.09, .2), R.uniform(.05, .1), .045)
        dw_tufts(mb, R, x+R.uniform(-.1, .1), sg*(d/2+.05), z0, 7, .2)
    for sx in (x0, x1):
        dw_moss(mb, R, (sx, -d*.3, z0), .14, .14, .06); dw_tufts(mb, R, sx+(.04 if sx > 0 else -.04), -d*.4, z0, 9, .24)

def dw_plaster(mb, R, x0, x1, z0, z1, y, sg=-1, col=DW_PINK, patches=4):
    """Facciata d'intonaco corallo mossa, con scrostature chiare; sg = verso della faccia (-1 fronte, +1 retro)."""
    nx, nz = max(2, L3(int((x1-x0)/.22), int((x1-x0)/.5), 2)), max(2, L3(int((z1-z0)/.22), int((z1-z0)/.5), 2)); sd = R.uniform(0, 40)
    spots = [(R.uniform(x0, x1), R.choice((z0+R.uniform(0, .3), R.uniform(z0, z1))), R.uniform(.18, .42)) for _ in range(patches)]
    base, pale = hx(col, sat=.95), hx('#D8A878')
    vs, us, cs = [], [], []
    for i in range(nx+1):
        for j in range(nz+1):
            x, z = lerp(x0, x1, i/nx), lerp(z0, z1, j/nz)
            vs.append((x, y+sg*.014*n3((x*2+sd, z*2, sg), 1.5), z)); us.append(uv(PLASTER, tri_wave((x+sd)/2.6), tri_wave((z+sd)/1.9)))
            m = 0.
            for px, pz, pr in spots: m = max(m, min(1, max(0, (pr-math.hypot(x-px, (z-pz)*1.3))/.08+.5*n3((x*3, z*3, sd), 2.5))))
            sh = (.82+.18*min(1, (z-z0)/.6))*(1+.09*n3((x+sd, z, 2), 2.4))
            cs.append(tuple(lerp(a, b, m)*sh for a, b in zip(base, pale)))
    m = nz+1; F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nx) for j in range(nz)]
    mb.add(vs, F if sg < 0 else [f[::-1] for f in F], us, cs)

def dw_frame(mb, R, W=3.0, H=2.6, D=.34, z0=.28, caps=True, braces=True, plaster=True):
    """Telaio di legno del muro, finito sui due lati: montanti, soglia, architrave con le teste quadrate, saette."""
    xp = W/2-.14
    for x in (-xp, xp): dw_plank(mb, R, (x, 0, (z0+H-.2)/2), (.22, D+.06, H-.2-z0), DW_WOOD2, long=2)
    dw_plank(mb, R, (0, 0, z0+.1), (W-.04, D+.1, .2), DW_WOOD)
    dw_plank(mb, R, (0, 0, H-.13), (W+.02, D+.06, .22), DW_WOOD)
    for x in (-xp-.02, xp+.02):
        if caps: dw_plank(mb, R, (x, 0, H-.11), (.24, D+.26, .24), '#C08A48', long=1)
    for y, sg in ((-D/2-.05, -1), (D/2+.05, 1)):
        for x in (-xp, xp):
            for z in (z0+.1, H-.13): dw_bolt(mb, x, y+sg*.002, z, .028, sg)
    if plaster:
        for sg in (-1, 1): dw_plaster(mb, R, -xp, xp, z0+.19, H-.23, sg*(D/2-.07), sg)
    if braces:
        for sg in (-1, 1):
            for sy in (-1, 1):
                a, b = Vector((sg*(xp-.08), sy*(D/2-.04), H-.82)), Vector((sg*(xp-.62), sy*(D/2-.04), H-.22))
                v = b-a; dw_plank(mb, R, (a+b)/2, (v.length+.08, .07, .13), DW_WOOD, ry=-math.degrees(math.atan2(v.z, v.x)), bev=.012)

def dw_ends(mb, R, W=3.0, H=2.6, D=.34, z0=.28):
    """Fianchi del modulo: intonaco dal bordo sbreccato dietro il montante."""
    n = L3(9, 5, 2); base = hx(DW_PINK, sat=.95)
    for sg in (-1, 1):
        x = sg*(W/2-.022); zs = [lerp(z0+.2, H-.24, i/n) for i in range(n+1)]; edge = [R.uniform(-.09, .03) for _ in zs]
        for i in range(n):
            q = [(x, edge[i], zs[i]), (x, D/2, zs[i]), (x, D/2, zs[i+1]), (x, edge[i+1], zs[i+1])]
            mb.add(q, [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], [uv(PLASTER, tri_wave(v[1]+.5), tri_wave(v[2]/1.9)) for v in q], [tuple(c*R.uniform(.9, 1.02) for c in base)]*4, smooth=False)

# ---------- moduli
def dw_wall_rockstair(R):
    mb = MB(); n, ris, run, x0, x1, y0 = 13, .2, .28, -.25, 1.6, -1.95
    boxes = []
    for i in range(n):
        za, ya = (i+1)*ris, y0+i*run; boxes.append(((x0, ya, 0), (x1, ya+run, za)))
        q = R.uniform(.35, .65); xs = [x0, lerp(x0, x1, q), x1]
        for a, b in zip(xs, xs[1:]): dw_block(mb, R, ((a+b)/2, ya+run/2+.03+R.uniform(-.02, .02), za-.085), (b-a-.008, run+.09, .17))
        with tint(mb, DW_ROCK[3]): quad(mb, [(x0, ya+.02, 0), (x1, ya+.02, 0), (x1, ya+.02, za-.1), (x0, ya+.02, za-.1)], STONES[0], .8)
        if i % 3 == 1: dw_moss(mb, R, (R.choice((x0+.08, x1-.08)), ya+.1, za-.005), .16, .11, .05, tuft=5)
    # fianco destro: scogli bassi che seguono la scala
    for i in range(7):
        y = y0+.3+i*.55; top = min(2.5, max(.25, (y-y0)/run*ris+.05))
        z = 0.
        while z < top-.12:
            h = min(R.uniform(.5, .8), top-z+.1); dw_rock(mb, R, (x1+.14+R.uniform(-.04, .06), y+R.uniform(-.08, .08), z+h/2-.04), (R.uniform(.34, .48), R.uniform(.66, .8), h*1.14)); z += h*.92
        if i % 2 == 0: dw_moss(mb, R, (x1+.16, y, z+.02), .22, .28, .08, tuft=9)
    # massa di roccia a sinistra e dietro: pilastri alti e spigolosi
    def column(x, y, top, sx, sy):
        z = -.05
        while z < top-.2:
            h = min(R.uniform(.8, 1.15), top-z); h = top-z if top-z-h < .35 else h
            dw_rock(mb, R, (x+R.uniform(-.07, .07), y+R.uniform(-.07, .07), z+h/2), (sx*R.uniform(.92, 1.14), sy*R.uniform(.92, 1.14), h*1.16), n=18); z += h*.95
        return z
    tops = [(-1.3, -1.45, 1.95), (-.62, -1.25, 1.35), (-1.35, -.6, 2.75), (-.62, -.45, 2.15), (-1.38, .3, 2.85), (-.68, .4, 2.6), (-1.3, 1.2, 2.7), (-.58, 1.3, 2.6), (.3, 1.95, 2.5), (1.2, 1.95, 2.4), (-1.0, -1.85, .8), (-1.95, -.9, 1.45), (-1.95, .2, 1.9)]
    for x, y, top in tops:
        z = column(x, y, top, .82, .9)
        dw_moss(mb, R, (x+R.uniform(-.06, .06), y, z-.01), R.uniform(.42, .52), R.uniform(.4, .5), .11, tuft=12)
        if C.lod == 0 and x < -1:
            zz = z*R.uniform(.35, .7); dw_moss(mb, R, (x-.36, y-R.uniform(.0, .3), zz), .18, .24, .1, tuft=8)
    for x, y, z in ((-.5, .9, 2.55), (-1.0, -.1, 2.5), (.25, 1.95, 2.52)): dw_moss(mb, R, (x, y, z), .5, .5, .1, tuft=10)
    for _ in range(L3(16, 8, 3)):   # sassi e ciottoli al piede
        x, y = R.choice(((R.uniform(x0-.5, x1+.3), R.uniform(y0-.3, y0-.05)), (R.uniform(x1+.35, x1+.5), R.uniform(y0, 0.)), (R.uniform(-1.8, -1.2), R.uniform(-2.0, -1.6))))
        s = R.uniform(.08, .2); dw_rock(mb, R, (x, y, s*.25), (s*1.3, s, s*.8), n=10)
    for x, y in ((x1+.28, y0+.05), (x0-.15, y0-.1), (x1+.42, -.6), (-1.7, -1.6), (-.55, -1.95)): dw_tufts(mb, R, x, y, 0, 16, .42, .08)
    for x, y, z, k in ((x0+.02, -.35, 1.35, .42), (x0, .55, 1.95, .5), (x1-.02, .9, 2.15, .36)):   # massi che invadono i bordi alti della scala
        dw_rock(mb, R, (x, y, z), (k, k*1.2, k)); dw_moss(mb, R, (x, y, z+k*.42), k*.45, k*.5, .07, tuft=6)
    boxes += [((-2.3, -1.3, 0), (-1.8, .7, 1.5)), ((-1.8, -.95, 0), (x0, 2.4, 2.6)), ((x0, y0+n*run, 0), (x1+.4, 2.4, 2.6)), ((-1.8, -2.05, 0), (x0, -.95, 1.2)), ((x1, -.6, 0), (x1+.38, y0+n*run, 1.2))]
    return mb, boxes

def dw_wall_quay(R):
    mb = MB(); W, D, H = 3.0, .8, 2.0; cap = .27; ch = (H-cap)/4
    for r in range(4):
        x = -W/2
        ws = [.42, .62, .55, .6, .44, .37] if r % 2 else [.66, .58, .64, .55, .57]
        s = W/sum(ws)
        for q in ws:
            dw_block(mb, R, (x+q*s/2, R.uniform(-.015, .015), ch*r+ch/2), (q*s-.004, D-.02, ch+.004)); x += q*s
    for i, q in enumerate((.72, .8, .74, .74)):
        x = -W/2-.04+sum((.72, .8, .74, .74)[:i])*(W+.08)/3.0
        dw_block(mb, R, (x+q*(W+.08)/6.0, -.02, H-cap/2), (q*(W+.08)/3.0-.008, D+.16, cap))
    # bitta a corna sul capitello sinistro
    bx, by = -1.12, -.2
    with put(mb, bx, by, H-.01), tint(mb, DW_IRON): lathe(mb, [(.11, 0, .8), (.11, .03, 1.2), (.055, .06, .9), (.05, .17, 1.1), (.075, .2, 1.2), (0, .21, 1)], IRON, n=L3(10, 7, 5))
    dw_tube(mb, [(bx-.2, by, H+.24), (bx-.13, by, H+.19), (bx, by, H+.2), (bx+.13, by, H+.19), (bx+.2, by, H+.24)], .04)
    # anelli di ferro con cima
    yf = -D/2-.01
    for x, z, l in ((-.72, 1.32, 1.22), (.9, 1.45, 1.05)):
        dw_bolt(mb, x, yf, z+.17, .075, -1)
        dw_tube(mb, [(x, yf-.05, z+.17), (x, yf-.09, z+.11)], .028)
        dw_tube(mb, [(x+math.sin(a)*.16, yf-.075, z-.05+math.cos(a)*.16) for a in (2*math.pi*i/L3(18, 12, 8) for i in range(L3(18, 12, 8)+1))], .028, n=6)
        for k in range(2): cord(mb, [Vector((x+(k-.5)*.03+math.cos(a)*.008, yf-.085+math.sin(a)*.055, z-.2+math.cos(a)*.05)) for a in (2*math.pi*i/8 for i in range(9))], .022, DW_ROPE)
        cord(mb, [Vector((x, yf-.11, z-.24)), Vector((x+.015, yf-.06, z-.6)), Vector((x-.01, yf-.05, z-.95)), Vector((x+.02, yf-.07, z-l))], .032, DW_ROPE)
        for k in range(3): cord(mb, [Vector((x+.02, yf-.07, z-l)), Vector((x+.02+R.uniform(-.06, .06), yf-.1, z-l-R.uniform(.07, .14)))], .012, '#8A8A48')
    for _ in range(L3(14, 7, 3)):   # muschio nei giunti bassi e sul capitello
        sg = R.choice((-1, -1, -1, 1)); dw_moss(mb, R, (R.uniform(-1.4, 1.4), sg*(D/2-.02), R.choice((0, 0, ch))), R.uniform(.1, .22), .06, .06)
    for x, y in ((-1.35, -.38), (1.3, .1), (1.42, -.25), (.2, -.36), (-.3, .34)): dw_moss(mb, R, (x, y, H), .14, .1, .035, tuft=4)
    for x in (-1.45, -.9, -.2, .55, 1.1, 1.48): dw_tufts(mb, R, x, -D/2-.05, 0, 7, .17)
    return mb, [((-W/2-.04, -D/2-.1, 0), (W/2+.04, D/2+.08, H))]

def dw_wall_plaster(R):
    mb = MB(); dw_base(mb, R); dw_frame(mb, R); dw_ends(mb, R)
    dw_vine(mb, R, [(-1.3, -.34, .02), (-1.22, -.3, .4), (-1.36, -.26, .75), (-1.3, -.23, 1.05)], 16, .15)
    dw_vine(mb, R, [(-1.2, -.33, .05), (-1.0, -.28, .35), (-1.02, -.2, .75), (-.86, -.17, 1.1), (-.8, -.16, 1.35)], 14, .14)
    dw_vine(mb, R, [(-1.52, -.02, .2), (-1.55, .02, .7), (-1.53, -.05, 1.0)], 7, .11, (-1, -.3, .2))
    dw_vine(mb, R, [(1.1, .34, .05), (1.25, .25, .6)], 10, .12, (0, 1, .2))
    for x in (-1.25, -1.1, -.95): dw_flower(mb, R, (x, -.36, .14+R.uniform(0, .1)), 3)
    return mb, [((-1.55, -.3, 0), (1.55, .3, 2.6))]

def dw_wall_plank(R):
    mb = MB(); W, H, D, z0 = 3.0, 2.6, .3, .28; dw_base(mb, R, moss=6); dw_frame(mb, R, W, H, D, z0, caps=False, braces=False, plaster=False)
    dw_plank(mb, R, (0, 0, H-.11), (W+.14, D+.18, .2), '#AE7438')
    xp = W/2-.14; k = 11; w = (2*xp-.22)/k
    for i in range(k):
        dw_plank(mb, R, (-xp+.11+w*(i+.5), (.012 if i % 2 else -.012), (z0+H-.2)/2+.06), (w-.014, .13, H-.3-z0), ('#5A4A42', '#4C403C', '#625046', '#52463F')[i % 4], long=2, bev=.014)
    for sg in (-1, 1):
        for z in (.88, 1.9):
            dw_plank(mb, R, (0, sg*(D/2-.045), z), (2*xp-.18, .07, .16), DW_WOOD)
            for x in (-xp+.22, -.42, .38, xp-.22): dw_bolt(mb, x, sg*(D/2-.008), z, .03, sg)
        for x in (-xp, xp):
            for z in (.9, 1.9): dw_bolt(mb, x, sg*(D/2+.032), z, .028, sg)
    for x in (-1.35, -.95, 1.45, 1.2): dw_tufts(mb, R, x, -.33, 0, 12, .42, .05)
    return mb, [((-1.57, -.3, 0), (1.57, .3, 2.6))]

def dw_wall_ropefence(R):
    mb = MB(); W, D, H = 3.0, .7, .4
    for r, h, z in ((0, .2, .1), (1, .2, .3)):
        for sy in (-1, 1):
            x = -W/2+(.0 if r else -.03)
            while x < W/2-.05:
                q = min(R.uniform(.34, .55), W/2-x); q = W/2-x if W/2-x-q < .2 else q
                dw_block(mb, R, (x+q/2, sy*D/4+R.uniform(-.015, .015), z+(R.uniform(-.015, .02) if r else 0)), (q-.01, D/2-.01, h)); x += q
    for x in (-1.25, 1.25):
        dw_block(mb, R, (x, 0, .41), (.46, .5, .06))
        with put(mb, x, 0, .36, R.uniform(0, 90)), tint(mb, '#86603E'):
            lathe(mb, [(.135, 0, .7), (.128, .3, .95), (.132, .75, 1.), (.122, 1.1, 1.05), (.135, 1.14, 1.15), (.12, 1.2, .9)], WOODS[0], n=L3(12, 8, 6), wob=.07, rep=3)
            mb.add([(math.cos(2*math.pi*i/10)*.12, math.sin(2*math.pi*i/10)*.12, 1.2) for i in range(10)], [tuple(range(10))], [uv(ENDS[0], .5+.44*math.cos(2*math.pi*i/10), .5+.44*math.sin(2*math.pi*i/10)) for i in range(10)], [1.25]*10, smooth=False)
        for z, k in ((.5, 3), (1.26, 3), (.98, 2)): wrap(mb, x, 0, z, .14, k, DW_ROPE)
    for z, s in ((1.27, .22), (.98, .26)): cord(mb, sag((-1.13, -.05, z), (1.13, -.05, z), s), .038, DW_ROPE)
    for _ in range(L3(10, 5, 2)):
        dw_moss(mb, R, (R.uniform(-1.4, 1.4), R.choice((-.34, -.3, .3, .1)), R.choice((0, .4, .4))), R.uniform(.1, .22), R.uniform(.07, .12), .05)
    for x, y in ((-1.52, -.3), (-.62, -.42), (1.5, -.28), (1.3, -.42), (-1.45, .2), (.3, .4)):
        dw_tufts(mb, R, x, y, 0, 13, .27, .07)
        for i in range(L3(7, 4, 0)): ivy_leaf(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .03), R.uniform(.05, .2)), (R.gauss(0, .4), -.5, .8), .09, R.choice(IVY), back=False)
        dw_flower(mb, R, (x, y-.02, .25), 3)
    return mb, [((-1.52, -.36, 0), (1.52, .36, .42)), ((-1.4, -.15, 0), (-1.1, .15, 1.56)), ((1.1, -.15, 0), (1.4, .15, 1.56)), ((-1.1, -.09, .65), (1.1, -.01, 1.3))]

def dw_lantern(mb, R, x, y, z):
    """Lanterna accesa (z = fondo): gabbia di ferro, vetro caldo, cappello a punta."""
    with put(mb, x, y, z, 45):
        with tint(mb, '#FFC058'): lathe(mb, [(.085, .03, 1.1), (.105, .25, 1.25)], FIRE, n=4)
        with tint(mb, '#6A5040'):
            lathe(mb, [(0, -.03, .8), (.11, 0, .9), (.11, .035, 1.1), (.085, .04, .8)], IRON, n=4)
            lathe(mb, [(.12, .24, .8), (.15, .265, 1.1), (.04, .36, 1.2), (.02, .39, 1), (0, .4, 1)], IRON, n=4)
        for k in range(4):
            a = k*math.pi/2; dw_tube(mb, [(math.cos(a)*.092, math.sin(a)*.092, .02), (math.cos(a)*.114, math.sin(a)*.114, .26)], .011, n=4)

def dw_wall_door(R):
    mb = MB(); W, H, D, z0 = 3.0, 2.6, .34, .28
    for x0, x1 in ((-1.5, -.62), (.62, 1.5)): dw_base(mb, R, x0, x1, h=.3, k=2, moss=3)
    dw_base(mb, R, -.62, .62, d=.56, h=.16, k=2, moss=0)
    xp = W/2-.14
    for x in (-xp, -.66, .66, xp): dw_plank(mb, R, (x, 0, (z0+H-.2)/2), (.2 if abs(x) < 1 else .22, D+.06, H-.2-z0), DW_WOOD2, long=2)
    for x in (-.66, .66): dw_plank(mb, R, (x, 0, .22), (.2, D+.06, .14), DW_WOOD2, long=2)
    dw_plank(mb, R, (0, 0, H-.11), (W+.14, D+.2, .24), '#B47A3A')
    dw_plank(mb, R, (0, 0, H-.29), (1.2, D+.04, .12), DW_WOOD2)
    for sg in (-1, 1):
        x = sg*1.05
        dw_plank(mb, R, (x, 0, z0+.09), (.72, D+.08, .18), DW_WOOD)
        for sy in (-1, 1): dw_plaster(mb, R, x-.32, x+.32, z0+.17, H-.22, sy*(D/2-.07), sy, patches=2)
    for sy in (-1, 1):
        a, b = Vector((-1.26, sy*(D/2-.04), 1.6)), Vector((-.74, sy*(D/2-.04), 2.3)); v = b-a
        dw_plank(mb, R, (a+b)/2, (v.length+.08, .07, .13), DW_WOOD, ry=-math.degrees(math.atan2(v.z, v.x)))
        for x in (-xp, xp):
            for z in (z0+.1, H-.11): dw_bolt(mb, x, sy*(D/2+.104 if z > 1 else D/2+.04), z, .028, sy)
    # porta a doghe verde acqua con gli angoli alti smussati
    k = 6; w = 1.14/k; top = lambda x: 2.32-max(0, abs(x)-.36)*.85
    for i in range(k):
        x = -.57+w*(i+.5)
        for sy in (-1, 1):
            h = top(abs(x)+w*.2)-.17; dw_plank(mb, R, (x, sy*.075, .17+h/2), (w-.012, .07, h), ('#2E8A84', '#287C78', '#359690')[i % 3], long=2, bev=.014)
    for sg in (-1, 1):   # cornice smussata
        dw_plank(mb, R, (sg*.48, 0, 2.29), (.34, D, .11), DW_WOOD2, ry=sg*40)
    yf = -.12
    for z in (.55, 1.9):   # bandelle
        dw_sweep(mb, R, [(-.56, yf, z), (.0, yf, z)], .02, .085, (0, 1, 0), DW_IRON, IRON)
        dw_sweep(mb, R, [(0, yf, z), (.1, yf, z)], .018, .045, (0, 1, 0), DW_IRON, IRON)
        for x in (-.48, -.28, -.08): dw_bolt(mb, x, yf-.012, z, .022, -1, '#8A7058')
    bx, bz = -.04, 1.38
    dw_bolt(mb, bx, -.11, bz+.14, .06, -1, '#A8804A'); dw_tube(mb, [(bx+math.sin(a)*.13, -.165, bz+math.cos(a)*.13) for a in (2*math.pi*i/L3(16, 10, 7) for i in range(L3(16, 10, 7)+1))], .026, '#8A6840')
    dw_tube(mb, [(bx, -.12, bz+.15), (bx, -.165, bz+.13)], .03, '#8A6840')
    px, pz = .33, 1.2   # piastra della serratura
    with tint(mb, '#8A6840'):
        pl = [(-.07, -.19), (0, -.23), (.07, -.19), (.055, -.05), (.08, .08), (.05, .2), (0, .23), (-.05, .2), (-.08, .08), (-.055, -.05)]
        mb.add([(px+a, -.128, pz+b) for a, b in pl], [tuple(range(10))], [uv(IRON, .5+a, .5+b) for a, b in pl], [1.3]*10, smooth=False)
    dw_tube(mb, [(px+math.sin(a)*.055, -.155, pz-.04+math.cos(a)*.07) for a in (2*math.pi*i/10 for i in range(11))], .016)
    for z in (pz+.17, pz-.17): dw_bolt(mb, px, -.128, z, .02, -1)
    # gradino
    dw_block(mb, R, (-.29, -.48, .07), (.56, .34, .15)); dw_block(mb, R, (.3, -.48, .07), (.58, .34, .15))
    # lanterna sul pannello destro
    yb = -D/2-.02
    dw_plank(mb, R, (.86, yb-.02, 2.12), (.07, .05, .46), DW_WOOD2, long=2)
    dw_tube(mb, [(.86, yb, 2.3), (1.0, yb-.1, 2.31), (1.1, yb-.17, 2.27), (1.1, yb-.18, 2.18)], .022)
    dw_tube(mb, [(.86, yb, 2.0), (.95, yb-.07, 2.15), (1.02, yb-.11, 2.29)], .016)
    dw_lantern(mb, R, 1.1, yb-.18, 1.75); dw_tube(mb, [(1.1, yb-.18, 2.13), (1.1, yb-.18, 2.2)], .012)
    dw_vine(mb, R, [(-1.0, -.42, .02), (-1.05, -.3, .4), (-1.28, -.27, .75), (-1.22, -.25, 1.15), (-1.36, -.23, 1.35)], 46, .12)
    dw_vine(mb, R, [(-.9, -.38, .05), (-.75, -.3, .3), (-.9, -.22, .7)], 16, .1)
    for x in (-1.2, -.95, -.78): dw_flower(mb, R, (x, -.38, .1+R.uniform(0, .12)), 3)
    return mb, [((-1.57, -.3, 0), (1.57, .3, 2.6)), ((-.58, -.65, 0), (.6, -.3, .15))]

def dw_disc(mb, R, x, z, y, r, sg):
    """Vista dall'oblo': cielo, orizzonte netto, mare a righe e riflesso caldo, dipinti nei vertici."""
    nx = L3(10, 6, 4); hz = .18
    sky, pale, sea, deep, foam, warm = hx('#7FB8E0'), hx('#CDE8EE'), hx('#2386B4'), hx('#0E4C74'), hx('#8FD0DA'), hx('#F6A848')
    rows = [(1., sky), (.66, sky), (.44, foam), (hz+.02, pale), (hz, deep), (.0, sea), (-.14, foam), (-.2, sea), (-.44, deep), (-.52, foam), (-.6, sea), (-1., deep)]
    vs, cs = [], []
    for h, col in rows:
        half = r*math.sqrt(max(0., 1-h*h))
        for i in range(nx+1):
            dx = lerp(-half, half, i/nx); c = col
            if dx*(-sg) > r*.3 and h < hz: c = tuple(lerp(a_, b_, min(1, (dx*(-sg)/r-.3)*1.8)) for a_, b_ in zip(c, warm))
            vs.append((x+dx, y, z+h*r)); cs.append(c)
    m = nx+1; F = [(j*m+i, (j+1)*m+i, (j+1)*m+i+1, j*m+i+1) for j in range(len(rows)-1) for i in range(nx)]
    mb.add(vs, F if sg < 0 else [f[::-1] for f in F], [uv(PLASTER, .5, .5)]*len(vs), cs)

def dw_wall_porthole(R):
    mb = MB(); W, H, D = 3.0, 2.6, .34; dw_base(mb, R); dw_frame(mb, R); dw_ends(mb, R)
    cz = 1.42; n = L3(22, 14, 8)
    for sg in (-1, 1):
        y = sg*(D/2-.07)
        dw_disc(mb, R, 0, cz, y+sg*.03, .5, sg)
        with put(mb, 0, y, cz, 0 if sg < 0 else 180, 90), tint(mb, '#8E6036'):
            lathe(mb, [(.75, -.02, .65), (.72, .13, 1.1), (.54, .12, 1.0), (.5, .16, 1.2), (.43, .02, .55)], WOODS[1], n=n, rep=6)
        for i in range(8):
            a = 2*math.pi*(i+.5)/8; dw_bolt(mb, math.cos(a)*.63, y+sg*.125, cz+math.sin(a)*.63, .045, sg, '#6A5446')
        with tint(mb, '#FFC864'): mb.add([(-sg*.3+a, y+sg*.045, cz+b) for a, b in ((-.05, -.08), (.05, -.08), (.05, .08), (-.05, .08))], [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], [uv(LITC, .7, .5)]*4, [1.]*4, smooth=False)
        for a, b in (((-.07, -.1), (.07, -.1)), ((-.08, .1), (.08, .1)), ((-.06, -.1), (-.06, .1)), ((.06, -.1), (.06, .1)), ((0, .1), (0, .19))):
            dw_tube(mb, [(-sg*.3+a[0], y+sg*.055, cz+a[1]), (-sg*.3+b[0], y+sg*.055, cz+b[1])], .012, n=4)
    dw_vine(mb, R, [(-1.0, -.36, .02), (-1.15, -.27, .35), (-1.3, -.25, .65), (-1.22, -.24, 1.0), (-1.42, -.23, 1.25)], 11, .17)
    dw_vine(mb, R, [(-1.1, -.33, .1), (-.9, -.2, .4), (-.72, -.18, .55)], 4, .14)
    dw_vine(mb, R, [(-1.52, -.02, .5), (-1.55, .02, 1.3), (-1.52, -.04, 1.75)], 4, .13, (-1, -.3, .2))
    for x in (-1.15, -.95): dw_flower(mb, R, (x, -.37, .18), 3)
    return mb, [((-1.55, -.3, 0), (1.55, .3, 2.6))]

def dw_wall_tileroof(R):
    mb = MB(); X = 1.38; yE, yR, zE, zR = -1.05, .85, 1.34, 2.38
    zf = lambda s: zE+(zR-zE)*(max(0, s)**1.45)-min(0, s)*.25
    P_ = lambda x, s, up=0.: Vector((x, lerp(yE, yR, s), zf(s)+up))
    # muri sotto la falda: fronte basso, fianchi a mezzo timpano, retro alto
    def base_row(a, b, rz):
        a, b = Vector(a), Vector(b); n = 5
        for i in range(n):
            p = a.lerp(b, (i+.5)/n); dw_block(mb, R, (p.x, p.y, .12), ((b-a).length/n-.008, .32, .28), rz=rz)
    base_row((-X, -.72, 0), (X, -.72, 0), 0); base_row((-X, .72, 0), (X, .72, 0), 0)
    for sx in (-1, 1): base_row((sx*X, -.58, 0), (sx*X, .58, 0), 90)
    zs = lambda y: zf((y-yE)/(yR-yE))-.14
    dw_plaster(mb, R, -X, X, .24, zs(-.72), -.72, -1, patches=2); dw_plaster(mb, R, -X, X, .24, zs(.72), .72, 1, patches=2)
    for sx in (-1, 1):
        ys = [lerp(-.72, .72, i/8) for i in range(9)]; base = hx(DW_PINK, sat=.95)
        for a, b in zip(ys, ys[1:]):
            q = [(sx*X, a, .24), (sx*X, b, .24), (sx*X, b, zs(b)), (sx*X, a, zs(a))]
            mb.add(q, [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], [uv(PLASTER, tri_wave(p[1]/2.6), tri_wave(p[2]/1.9)) for p in q], [tuple(c*k for c in base) for k in (.82, .82, 1., 1.)])
        for y in (-.72, .72):
            h = zs(y); dw_plank(mb, R, (sx*X, y, (.24+h)/2), (.2, .2, h-.22), DW_WOOD2, long=2)
        dw_plank(mb, R, (sx*(X+.02), 0, .34), (.12, 1.5, .16), DW_WOOD, long=1)
        a, b = Vector((sx*(X+.02), .66, .5)), Vector((sx*(X+.02), -.05, 1.42)); v = b-a
        dw_plank(mb, R, (a+b)/2, (.08, v.length, .13), DW_WOOD, long=1, rx=math.degrees(math.atan2(v.z, v.y)))
    for y in (-.76, .76):
        dw_plank(mb, R, (0, y, .33), (2*X+.1, .14, .15)); dw_plank(mb, R, (0, y, zs(y)-.08), (2*X+.28, .18, .17))
    for x in (-1.0, -.34, .34, 1.0):   # teste dei travetti sotto la gronda
        dw_sweep(mb, R, [(x, -.6, zs(-.6)-.12), (x, -1.06, zs(-.8)-.2)], .17, .17, (1, 0, 0), '#BC8444')
    # tavolato sotto i coppi
    with tint(mb, DW_WOOD2):
        for i in range(L3(8, 5, 3)):
            n = L3(8, 5, 3); a, b = i/n, (i+1)/n
            for up, fl in ((-.02, False), (-.1, True)):
                q = [P_(-X, a, up), P_(X, a, up), P_(X, b, up), P_(-X, b, up)]
                mb.add(q, [(3, 2, 1, 0) if fl else (0, 1, 2, 3)], [uv(WOODS[1], 0, .1), uv(WOODS[1], 1, .1), uv(WOODS[1], 1, .9), uv(WOODS[1], 0, .9)], [.6]*4, smooth=False)
    dw_plank(mb, R, (0, yE+.02, zf(0)-.08), (2*X+.06, .12, .12), DW_WOOD2)
    # coppi
    rows, cols = 7, L3(9, 9, 5); w = (2*X-.06)/cols; na = L3(4, 2, 2)
    for r in range(rows):
        s0, s1 = r/rows-(.02 if r == 0 else .0), min(1, (r+1.22)/rows)
        for i in range(cols):
            x = -X+.03+w*(i+.5)+R.uniform(-.008, .008); ds = R.uniform(-.012, .008); vs = []
            for s, k, up in ((s0+ds, 1.02, .085), (s1, .86, .025)):
                vs += [P_(x+w*.5*k*math.cos(math.pi*(1-j/na)), s, up+.075*math.sin(math.pi*j/na)) for j in range(na+1)]
            m = na+1
            with tint(mb, R.choice(('#B4603A', '#A4532F', '#C07044', '#8E5038', '#7E6458', '#B8683C'))):
                cell = R.choice(STONES)
                mb.add(vs, [(j, j+1, m+j+1, m+j) for j in range(na)], [uv(cell, .3+.4*(q % m)/na, .2+.5*(q//m)) for q in range(2*m)], [1.12]*m+[.86]*m, smooth=True)
                lip = [v+Vector((0, .004, -.045)) for v in vs[:m]]
                mb.add(vs[:m]+lip, [(m+j, m+j+1, j+1, j) for j in range(na)], [uv(cell, .5, .5)]*(2*m), [.66]*(2*m), smooth=False)
    # tavole di bordo curve con le punte rialzate, colmo a coppi
    for sx in (-1, 1):
        pts = [Vector((sx*(X+.08), yE-.22, zf(0)+.11)), Vector((sx*(X+.08), yE-.08, zf(0)+.02))]+[P_(sx*(X+.08), i/6, .04) for i in range(7)]
        dw_sweep(mb, R, pts, .2, .19, (1, 0, 0), '#B0743A')
        dw_sweep(mb, R, [(p.x, p.y, p.z-.19) for p in pts[1:]], .11, .13, (1, 0, 0), DW_WOOD2)
    dw_sweep(mb, R, [(x, yR+.04, zR+.02+z) for x, z in ((-1.72, .17), (-1.5, .04), (-.8, -.02), (0, -.03), (.8, -.02), (1.5, .04), (1.72, .17))], .24, .2, (0, 1, 0), '#B0743A')
    for i in range(8):
        x = -1.25+i*.357
        with put(mb, x, yR+.03, zR+.11, 0, 0, 90), tint(mb, R.choice(('#B4603A', '#A4532F', '#C07044'))):
            lathe(mb, [(.11, 0, .8), (.125, .05, 1.15), (.1, .34, .95)], STONES[0], n=L3(10, 7, 5))
    for x, y in ((-1.4, -.85), (1.42, -.8), (1.45, .7), (-1.45, .75), (.5, -.9)):
        dw_moss(mb, R, (x, y, 0), .17, .13, .07, tuft=8)
    boxes = [((-X-.1, -.88, 0), (X+.1, .88, 1.3))]
    boxes += [((-X-.15, lerp(yE, yR, i/3), 1.3), (X+.15, lerp(yE, yR, (i+1)/3), zf((i+1)/3)+.1)) for i in range(3)]
    return mb, boxes

def dw_wall_slateroof(R):
    mb = MB(); X, Y0, Y1 = 1.55, -1.0, 1.0; zE, zR = 1.42, 2.42
    zf = lambda s: zE+(zR-zE)*(max(0, s)**1.25)-min(0, s)*.25
    P_ = lambda sg, y, s, up=0.: Vector((sg*X*(1-s), y, zf(s)+up))
    wx, wy = 1.22, .72
    for y in (-wy, wy):
        for i in range(5): dw_block(mb, R, (-wx+(i+.5)*2*wx/5, y, .12), (2*wx/5-.008, .3, .28))
    for x in (-wx, wx):
        for i in range(3): dw_block(mb, R, (x, -.57+i*.57, .12), (.56, .3, .28), rz=90)
    zw = lambda x: zf(1-abs(x)/X)-.16
    for sg in (-1, 1):
        y = sg*wy
        xs = [-wx, -.8, -.4, 0, .4, .8, wx]; base = hx(DW_PINK, sat=.95)
        for a, b in zip(xs, xs[1:]):
            q = [(a, y, .24), (b, y, .24), (b, y, zw(b)), (a, y, zw(a))]
            mb.add(q, [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], [uv(PLASTER, tri_wave(p[0]/2.6), tri_wave(p[2]/1.9)) for p in q], [tuple(c*k for c in base) for k in (.82, .82, 1., 1.)])
        yy = y+sg*.03
        for x in (-wx+.03, -.42, .42, wx-.03): dw_plank(mb, R, (x, yy, (.24+zw(x))/2), (.15, .16, zw(x)-.22), DW_WOOD2, long=2)
        dw_plank(mb, R, (0, yy, .34), (2*wx+.06, .18, .16)); dw_plank(mb, R, (0, yy+sg*.02, 1.3), (2*wx+.24, .18, .17))
        for a, b in (((-wx+.1, .46), (-.46, 1.18)), ((wx-.1, .46), (.46, 1.18))):
            v = Vector((b[0]-a[0], 0, b[1]-a[1])); dw_plank(mb, R, ((a[0]+b[0])/2, yy, (a[1]+b[1])/2), (v.length, .1, .12), DW_WOOD, ry=-math.degrees(math.atan2(v.z, v.x)))
        dw_plank(mb, R, (0, yy, 1.78), (.14, .15, .85), DW_WOOD2, long=2)
    for sx in (-1, 1):   # fianchi
        q = [(sx*wx, -wy, .24), (sx*wx, wy, .24), (sx*wx, wy, zw(wx)), (sx*wx, -wy, zw(wx))]; base = hx(DW_PINK, sat=.95)
        mb.add(q, [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], [uv(PLASTER, tri_wave(p[1]/2.6), tri_wave(p[2]/1.9)) for p in q], [tuple(c*k for c in base) for k in (.8, .8, 1., 1.)])
        dw_plank(mb, R, (sx*wx, 0, zw(wx)-.05), (.18, 2*wy+.3, .15), DW_WOOD, long=1); dw_plank(mb, R, (sx*wx, 0, .34), (.14, 2*wy, .16), DW_WOOD, long=1)
    # falde: tavolato e scandole d'ardesia dal bordo tondo
    rows, cols = 6, L3(8, 6, 4)
    for sg in (-1, 1):
        with tint(mb, DW_WOOD2):
            for i in range(L3(5, 4, 2)):
                n = L3(5, 4, 2); a, b = i/n, (i+1)/n
                for up, fl in ((-.02, sg > 0), (-.11, sg < 0)):
                    q = [P_(sg, Y0, a, up), P_(sg, Y1, a, up), P_(sg, Y1, b, up), P_(sg, Y0, b, up)]
                    fl = fl if up < -.05 else sg < 0
                    mb.add(q, [(3, 2, 1, 0) if fl else (0, 1, 2, 3)], [uv(WOODS[1], 0, .1), uv(WOODS[1], 1, .1), uv(WOODS[1], 1, .9), uv(WOODS[1], 0, .9)], [.6]*4, smooth=False)
        dw_plank(mb, R, (sg*(X-.02), 0, zE-.08), (.12, Y1-Y0, .13), DW_WOOD2, long=1)
        for r in range(rows):
            s0, s1 = r/rows, min(1, (r+1.4)/rows); w = (Y1-Y0)/cols; off = .5*(r % 2)
            for i in range(-1 if off else 0, cols):
                ya, yb = max(Y0, Y0+w*(i+off)+.008), min(Y1, Y0+w*(i+off+1)-.008)
                if yb-ya < .08: continue
                d = R.uniform(-.015, .012); ym = (ya+yb)/2
                q = [P_(sg, ya, s0+d+.045, .09), P_(sg, lerp(ya, ym, .45), s0+d, .1), P_(sg, lerp(yb, ym, .45), s0+d, .1), P_(sg, yb, s0+d+.045, .09), P_(sg, yb, s1, .022), P_(sg, ya, s1, .022)]
                lip = [v+Vector((0, 0, -.045)) for v in q[:4]]
                with tint(mb, R.choice(('#4E6684', '#425874', '#5A708C', '#4A5A70', '#566A80'))):
                    cell = R.choice(STONES); F = [(0, 1, 2, 3, 4, 5)]; L_ = [(1, 0, 6, 7), (2, 1, 7, 8), (3, 2, 8, 9)]
                    if sg < 0: F = [F[0][::-1]]; L_ = [f[::-1] for f in L_]
                    k = R.uniform(.88, 1.1)
                    mb.add(q+lip, F, [uv(cell, .2+.6*(v.y-ya)/(yb-ya), .3+.3*(v.x*sg)) for v in q+lip], [1.18*k]*4+[.82*k]*2+[.6]*4, smooth=False)
                    mb.add(q+lip, L_, [uv(cell, .5, .5)]*10, [.6]*10, smooth=False)
        for y in (Y0-.04, Y1+.04):   # tavole di bordo, punta rialzata
            pts = [Vector((sg*(X+.2), y, zE+.08)), Vector((sg*(X+.04), y, zE-.01))]+[P_(sg, y, i/5, .03) for i in range(1, 6)]
            dw_sweep(mb, R, pts, .15, .16, (0, 1, 0), '#AA7038')
    # colmo con la punta intagliata
    dw_sweep(mb, R, [(0, y, zR+z) for y, z in ((Y0-.42, .27), (Y0-.25, .13), (Y0, .07), (0, .03), (Y1, .07), (Y1+.2, .17))], .26, .22, (1, 0, 0), '#AA7038')
    for y, rx_ in ((-.65, .2), (.2, .16), (.9, .2)): dw_moss(mb, R, (R.uniform(-.05, .05), y, zR+.15), rx_, .28, .1, tuft=9)
    for sg, y in ((-1, -.85), (1, -.7), (-1, .8)): dw_moss(mb, R, P_(sg, y, .04, .1), .2, .16, .08, tuft=8)
    # mensola di ferro e lanterna sotto il timpano
    yl = -wy-.14
    dw_tube(mb, [(-.02, yl+.05, 1.93), (0, yl-.14, 1.93), (0, yl-.25, 1.86), (0, yl-.24, 1.77)], .024)
    dw_tube(mb, [(0, yl+.03, 1.62), (0, yl-.04, 1.79), (0, yl-.16, 1.83), (0, yl-.13, 1.73), (0, yl-.07, 1.75)], .018)
    dw_lantern(mb, R, 0, yl-.24, 1.32); dw_tube(mb, [(0, yl-.24, 1.7), (0, yl-.24, 1.79)], .012)
    # spalla di muro in pietra dietro a sinistra
    z = 0.
    for r in range(7):
        h = .27; x = -1.62
        for q in ((.42, .38) if r % 2 else (.3, .5)):
            dw_block(mb, R, (x+q/2, 1.12, z+h/2), (q-.008, .32, h+.004)); x += q
        z += h
    dw_moss(mb, R, (-1.3, 1.12, z), .3, .14, .07, tuft=8)
    for x, y in ((-1.3, -.8), (1.3, -.75), (1.35, .6)): dw_moss(mb, R, (x, y, 0), .16, .12, .07, tuft=8)
    return mb, [((-wx-.12, -wy-.14, 0), (wx+.12, wy+.14, 1.4)), ((-X, Y0, 1.4), (X, Y1, 1.75)), ((-.75, Y0, 1.75), (.75, Y1, 2.3)), ((-1.62, .96, 0), (-.82, 1.28, 1.9))]

def dw_wall_stonestair(R):
    mb = MB(); n, ris, run, hw, y0, land = 10, .2, .3, .91, -1.95, .9; t = .36; yt = y0+n*run; yb = yt+land; H = n*ris
    boxes = []
    for i in range(n):
        za, ya = (i+1)*ris, y0+i*run; boxes.append(((-hw, ya, 0), (hw, ya+run, za)))
        w = [R.uniform(.75, 1.3) for _ in range(2+i % 2)]; s = 2*hw/sum(w); x = -hw
        with tint(mb, '#8C7456'): quad(mb, [(-hw, ya+.015, 0), (hw, ya+.015, 0), (hw, ya+.015, za-.12), (-hw, ya+.015, za-.12)], STONES[0], .75); quad(mb, [(-hw, ya, za-.14), (hw, ya, za-.14), (hw, ya+run+.03, za-.14), (-hw, ya+run+.03, za-.14)], STONES[0], .6)
        for q in w: dw_block(mb, R, (x+q*s/2, ya+run/2+.02, za-.1), (q*s-.004, run+.09, .2), ('#C4A67C', '#B29670', '#D0B288')); x += q*s
        if C.lod < 2 and i % 3 == 0: dw_moss(mb, R, (R.choice((-1, 1))*(hw-.08), ya+.12, za-.008), .1, .08, .03, tuft=4); dw_flower(mb, R, (R.choice((-1, 1))*(hw-.06), ya+.1, za+.09), 2)
    boxes.append(((-hw, yt, 0), (hw, yb, H)))
    for i in range(3):   # pianerottolo
        for j in range(2): dw_block(mb, R, (-hw+(i+.5)*2*hw/3, yt+(j+.5)*land/2, H-.09), (2*hw/3-.008, land/2-.008, .18))
    for sx in (-1, 1):
        x = sx*(hw+t/2); ch = .4
        for r in range(5):
            z = r*ch; ya = y0-.12+max(0, (z+ch*.3))/ris*run; y = ya if r else y0-.14
            off = .3 if r % 2 else 0; q = y
            while q < yb-.05:
                l = .32 if off and q == y else R.uniform(.45, .68); l = yb-q if yb-q-l < .25 else l
                top = min(z+ch, max(.2, (q+l*.3-y0)/run*ris+.08)); h = max(.16, top-z)
                dw_block(mb, R, (x, q+l/2, z+h/2), (t-.01, l-.008, h)); q += l
        # copertina inclinata in conci
        k = 5; a, b = Vector((x, y0-.06, .34)), Vector((x, yt-.02, H+.2))
        for i in range(k):
            p, q = a.lerp(b, i/k), a.lerp(b, (i+1)/k); v = q-p
            dw_block(mb, R, (p+q)/2, (t+.08, v.length+.01, .2), ('#CAAC82', '#BA9C74', '#D4B68A'), rx=math.degrees(math.atan2(v.z, v.y)))
        for j in range(2): dw_block(mb, R, (x, yt+(j+.5)*land/2, H+.06), (t+.08, land/2-.008, .22), ('#CAAC82', '#BA9C74'))
        dw_block(mb, R, (x, y0-.14, .17), (t+.1, .34, .36))
        for i in range(k): boxes.append(((x-t/2-.03, lerp(y0-.3, yt, i/k), 0), (x+t/2+.03, lerp(y0-.3, yt, (i+1)/k), min(H+.17, .2+(i+1)*H/k+.2))))
        boxes.append(((x-t/2-.03, yt, 0), (x+t/2+.03, yb, H+.17)))
        for i in (1, 3):
            p = a.lerp(b, (i+R.random())/k); dw_moss(mb, R, (p.x+sx*.12, p.y, p.z+.1), .13, .2, .05, tuft=5)
        for y in (y0-.3, R.uniform(-.8, 0), R.uniform(.5, 1.4)):
            dw_moss(mb, R, (sx*(hw+t+.0), y, 0), .14, .22, .06); dw_tufts(mb, R, sx*(hw+t+.07), y, 0, 9, .28); dw_flower(mb, R, (sx*(hw+t+.08), y, .22), 2)
        dw_moss(mb, R, (x, yb-.2, H+.17), .18, .18, .04, tuft=6)
    for i in range(3):
        for r in range(4): dw_block(mb, R, (-hw+(i+.5)*2*hw/3, yb-.14, r*.45+.22), (2*hw/3-.006, .27, .445))
    dw_tufts(mb, R, -.6, y0-.1, 0, 8, .16)
    return mb, boxes

def dw_wall_pierposts(R):
    mb = MB()
    def post(x, y, h, r):
        n = L3(13, 8, 6)
        with tint(mb, R.choice(('#6E4E38', '#7A563C', '#664836'))):
            lathe(mb, [(r*1.14, 0, .55), (r*1.04, .25, .7), (r, .8, .9), (r*.97, 1.5, 1.), (r*.93, h-.07, 1.08), (r*.99, h-.03, 1.25), (r*.86, h, 1.)], WOODS[0], c=(x, y, 0), n=n, wob=.09, rep=4)
        k = L3(12, 8, 6); er = R.choice(ENDS)
        with tint(mb, '#C09264'):
            mb.add([(x+math.cos(2*math.pi*i/k)*r*.87, y+math.sin(2*math.pi*i/k)*r*.87, h+.004) for i in range(k)], [tuple(range(k))], [uv(er, .5+.45*math.cos(2*math.pi*i/k), .5+.45*math.sin(2*math.pi*i/k)) for i in range(k)], [1.15]*k, smooth=False)
        for _ in range(L3(7, 4, 0)):   # denti di cane e muschio sul fusto
            a = R.uniform(3.3, 6.1); z = R.uniform(.2, 1.1)**1.4+R.choice((0, 0, .7))
            with put(mb, x+math.cos(a)*r*1.02, y+math.sin(a)*r*1.02, z, math.degrees(a)+90, 90), tint(mb, R.choice(('#D8CCAA', '#8A8A44', '#72803A'))): lathe(mb, [(.032, -.01, .8), (.022, .02, 1.15), (0, .012, .5)], PLASTER, n=5)
    post(-.82, -.3, 2.3, .17); post(.05, -.55, 2.6, .19); post(.82, .25, 2.15, .17)
    for x, y, z, r, k in ((-.82, -.3, 1.82, .19, 5), (.05, -.55, 1.45, .215, 5), (.82, .25, 1.9, .19, 2)): wrap(mb, x, y, z, r, k, DW_ROPE)
    cord(mb, [Vector((-.14, -.73, 1.33)), Vector((.05, -.77, 1.45)), Vector((.25, -.7, 1.6))], .03, DW_ROPE)
    # piattaforma di assi su due travi
    for y in (-.3, .42): dw_plank(mb, R, (0, y, 1.62), (2.05, .16, .2), DW_WOOD2)
    for i in range(6): dw_plank(mb, R, (-.9+i*.36, .07+R.uniform(-.03, .03), 1.78), (.345, 1.06+R.uniform(-.08, .08), .1), ('#8E6238', '#9C6E40', '#7E5632')[i % 3], long=1)
    a, b = Vector((-.8, -.46, .8)), Vector((-.02, -.56, 1.58)); v = b-a
    dw_plank(mb, R, (a+b)/2, (v.length+.1, .08, .15), DW_WOOD, ry=-math.degrees(math.atan2(v.z, v.x))); dw_bolt(mb, a.x+.06, -.52, a.z+.06, .03)
    a, b = Vector((.1, .4, .5)), Vector((.8, .28, 1.55)); v = b-a
    dw_plank(mb, R, (a+b)/2, (v.length, .08, .13), DW_WOOD2, ry=-math.degrees(math.atan2(v.z, v.x)))
    for _ in range(L3(26, 14, 6)):   # scogli al piede
        x, y = R.uniform(-1.1, 1.1), R.uniform(-.85, .65); s = R.uniform(.16, .34)
        dw_rock(mb, R, (x, y, s*.18), (s*1.3, s, s*.65), n=12)
    rope_coil(mb, R, .42, -.66, .1, .2, 3); cord(mb, [Vector((.6, -.66, .14)), Vector((.72, -.45, .2)), Vector((.5, -.3, .1))], .026, DW_ROPE)
    for _ in range(L3(8, 4, 2)): dw_moss(mb, R, (R.uniform(-1.0, 1.0), R.uniform(-.8, .5), R.uniform(.08, .16)), .16, .12, .06, tuft=4)
    for x, y in ((-1.1, -.2), (1.05, .5), (-.5, -.8)): dw_tufts(mb, R, x, y, 0, 10, .34)
    return mb, [((-1.0, -.48, 0), (-.64, -.12, 2.3)), ((-.15, -.75, 0), (.25, -.35, 2.6)), ((.64, .07, 0), (1.0, .43, 2.15)), ((-1.08, -.46, 1.52), (1.08, .6, 1.83))]

def dw_wall_hangingbox(R):
    mb = MB(); H = 2.6; px = .42
    # spalla di muro a destra: montante, travi, saetta e intonaco sui due lati
    for x, w in ((px, .24), (1.46, .16)): dw_plank(mb, R, (x, 0, (.5+H)/2), (w, .34, H-.5), '#805230', long=2)
    dw_plank(mb, R, (.94, 0, H-.1), (1.22, .36, .2), '#8C5A34'); dw_plank(mb, R, (.94, 0, .6), (1.14, .36, .18), '#8C5A34')
    for sg in (-1, 1):
        dw_plaster(mb, R, .5, 1.42, .66, H-.18, sg*.1, sg, '#C9707A', 3)
        a, b = Vector((.52, sg*.14, 1.62)), Vector((1.32, sg*.14, 2.42)); v = b-a
        dw_plank(mb, R, (a+b)/2, (v.length+.06, .08, .13), '#8C5A34', ry=-math.degrees(math.atan2(v.z, v.x)))
        for z in (.6, H-.1): dw_bolt(mb, px, sg*(.18), z, .028, sg)
    dw_base(mb, R, .28, 1.55, d=.42, h=.27, k=3, moss=3); dw_base(mb, R, .28, 1.55, d=.4, h=.26, k=2, z0=.26, moss=0)
    # mensola di ripiano in basso
    dw_plank(mb, R, (1.12, -.36, .66), (.8, .4, .07), '#A8844E'); dw_plank(mb, R, (1.12, -.2, .5), (.1, .2, .26), DW_WOOD2, long=1)
    # braccio di legno, ricciolo e volute di ferro
    za = 2.3
    dw_sweep(mb, R, [(px, 0, za), (-.1, 0, za-.03), (-.72, 0, za-.07)], .1, .12, (0, 1, 0), '#6E4A34')
    dw_tube(mb, [(-.72, 0, za-.07)]+[(-.83+.1*math.cos(a)*(1-a/11), 0, za-.04+.1*math.sin(a)*(1-a/11)) for a in (-math.pi/2+i*-.5 for i in range(0, 11))], .042)
    spiral = lambda cx, cz, r0, a0, a1: [(cx+math.cos(a)*r0*(1-.55*i/12), 0, cz+math.sin(a)*r0*(1-.55*i/12)) for i, a in ((i, lerp(a0, a1, i/12)) for i in range(13))]
    dw_plank(mb, R, (px-.15, 0, 1.95), (.05, .09, .95), DW_IRON, long=2)
    dw_tube(mb, [(-.45, 0, za-.11), (-.2, 0, za-.17), (.0, 0, 2.02), (.1, 0, 1.78), (px-.17, 0, 1.6)], .028)
    dw_tube(mb, spiral(-.34, 2.1, .12, 1.7, 7.0), .024); dw_tube(mb, spiral(.12, 2.1, .11, 2.6, -2.8), .022); dw_tube(mb, spiral(.13, 1.62, .11, .3, 5.6), .024)
    # cassetta appesa: gancio, nodo, due cime
    bx, bz, s, h = -.62, 1.06, .62, .4
    dw_tube(mb, [(bx+math.sin(a)*.06, 0, za-.1+math.cos(a)*.085) for a in (2*math.pi*i/10 for i in range(11))], .02)
    top = Vector((bx, 0, za-.3)); cord(mb, [Vector((bx, 0, za-.17)), top], .034, DW_ROPE); wrap(mb, bx, 0, za-.3, .042, 3, DW_ROPE)
    with put(mb, bx, 0, bz, 28):
        for sg in (-1, 1):
            for z in (.07, .2, .33):
                dw_plank(mb, R, (0, sg*(s/2-.02), z), (s*(.9+.1*z/h), .035, .122), '#80583A'); dw_plank(mb, R, (sg*(s/2-.02), 0, z), (.035, s*(.9+.1*z/h), .122), '#6E4A32', long=1)
            for sy in (-1, 1):
                dw_plank(mb, R, (sg*(s/2-.015), sy*(s/2-.015), h/2), (.07, .07, h+.03), '#8E6440', long=2)
                dw_bolt(mb, sg*(s/2-.015), sy*(s/2+.022), h*.75, .018, sy)
        dw_plank(mb, R, (0, 0, .02), (s-.06, s-.06, .04), DW_WOOD2)
        with tint(mb, '#4A3424'): mb.add([(-s/2, -s/2, .28), (s/2, -s/2, .28), (s/2, s/2, .28), (-s/2, s/2, .28)], [(0, 1, 2, 3)], [uv(PLASTER, q[0], q[1]) for q in ((.2, .2), (.4, .2), (.4, .4), (.2, .4))], [.7]*4, smooth=False)
        ends = [mb.M @ Vector((sg*(s/2-.03), 0, h+.02)) for sg in (-1, 1)]
    for e in ends:
        cord(mb, [top, top.lerp(e, .5), e], .03, DW_ROPE); wrap(mb, e.x, e.y, e.z, .055, 3, DW_ROPE)
    for e, sg in zip(ends, (-1, 1)):
        for k in range(3):
            x, y = e.x+R.uniform(-.08, .08)+sg*.05, e.y-.12-.1*k+R.uniform(-.05, .05)
            dw_vine(mb, R, [(e.x, e.y, bz+h), (x, y, bz+h+.02), (x+sg*.05, y-.05, bz+R.uniform(-.3, .15))], 8, .1, (sg*.4, -1, .3), .04)
        dw_flower(mb, R, (e.x, e.y-.2, bz+h+.03), 5)
    dw_vine(mb, R, [(bx-.1, -.34, bz+h+.02), (bx+.08, -.36, bz+h-.14)], 9, .08, spread=.04); dw_flower(mb, R, (bx, -.38, bz+h), 5)
    dw_vine(mb, R, [(.3, -.22, .5), (.33, -.2, .85)], 10, .09)
    return mb, [((.28, -.22, 0), (1.55, .22, H)), ((bx-.42, -.42, bz), (bx+.42, .42, bz+h)), ((.72, -.56, .6), (1.52, -.22, .7))]

for _f in (dw_wall_rockstair, dw_wall_quay, dw_wall_plaster, dw_wall_plank, dw_wall_ropefence, dw_wall_door, dw_wall_porthole, dw_wall_tileroof, dw_wall_slateroof, dw_wall_stonestair, dw_wall_pierposts, dw_wall_hangingbox):
    DETAIL["coast_"+_f.__name__[3:]] = _f
BARE.update(k for k in DETAIL if k.startswith("coast_wall_"))   # erba e muschio sono gia' dentro i pezzi: niente ciuffi automatici dentro i gradini
