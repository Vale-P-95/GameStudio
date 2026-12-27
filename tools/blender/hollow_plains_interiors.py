"""Interni arredati di Hollow Plains costruiti in Blender (D-055, zero crediti).
Uso: python tools/blender/hollow_plains_interiors.py <cartella atlante case> <uscita> [stanza ... | furniture]   (Blender 5.3 come modulo bpy)
Riusa le primitive di hollow_plains_house_kit.py e village_kit/parts.py. Scrive <uscita>/<stanza>/<stanza>.glb e
<stanza>_collision.glb, furniture/<arredo>.glb, interiors.json (luci, ingressi, uscite, triangoli) e furniture.json (misure).
Ogni GLB di stanza ha nodi separati: Base (pavimento e arredi), WallBack, WallLeft, WallRight, WallFront, Ceiling. Le pareti
guardano solo verso l'interno, quindi una telecamera fuori dalla stanza ci vede attraverso. Porta sulla parete davanti (-Y).
Con la variabile d'ambiente MAPPA=1 stampa la pianta dei passaggi liberi di ogni stanza."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ONLY = sys.argv[3:]; sys.argv = sys.argv[:3]
_src = open(f"{HERE}/hollow_plains_house_kit.py").read(); exec(compile(_src[:_src.index("\nFAST = ")], "hollow_plains_house_kit.py", "exec"), globals())
TILES = {}                                                                                                  # contatore usato dalle coperture del kit del villaggio
for path in ("village_kit/parts.py", "hollow_plains_furniture.py", "hollow_plains_furniture_2.py", "hollow_plains_furniture_3.py", "hollow_plains_interior_light.py", "hollow_plains_furniture_4.py", "hollow_plains_interior_life.py"): exec(compile(open(f"{HERE}/{path}").read(), path, "exec"), globals())
GROUPS = ("Base", "WallBack", "WallLeft", "WallRight", "WallFront", "Ceiling", "Lamps", "Props")
class Room:
    def __init__(s, name): s.name = name; s.g = {k: MB() for k in GROUPS}; s.col = []; s.lights = []; s.exits = []; s.info = {}
    def put(s, piece, x, y, rz=0, z=0., g='Base', solid=True, sc=1.):
        """Posa un arredo; se e' solido e sta all'altezza del corpo ne registra la scatola di collisione."""
        merge(s.g['Lamps' if getattr(piece, 'hung', False) else g], piece, x, y, z, rz, sc)                # i lumi appesi stanno a parte: la loro luce nasce dalle fiamme e non li abbaglia
        if not solid or not piece.v: return
        lo = [min(v[i] for v in piece.v)*sc for i in range(3)]; hi = [max(v[i] for v in piece.v)*sc for i in range(3)]
        if lo[2]+z < 1.5 and hi[2]+z > .28: s.col.append((Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'), lo, hi))
    def box(s, a, b): s.col.append((Matrix(), list(a), list(b)))
    def open_front(s, frame, h):
        """Lato aperto di una tettoia: da qui entra la luce del giorno nel calcolo dei rimbalzi."""
        x, y, rz, w = frame; s.open = [(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Translation((w/2, 0, .1)), w*.94, h*.9)]; s.info_sky = .55
    def light(s, kind, pos, col, energy, rng, flicker=False, **k): s.lights.append(dict(kind=kind, pos=[round(pos[0], 3), round(pos[2], 3), round(-pos[1], 3)], color=col, energy=energy, range=rng, flicker=flicker, **k))
# ---------- gusci
def clip(poly, bound):
    """Ritaglia un poligono convesso dentro il contorno convesso bound (antiorario)."""
    for (ax, ay), (bx, by) in zip(bound, bound[1:]+bound[:1]):
        out = []; ins = lambda p: (bx-ax)*(p[1]-ay)-(by-ay)*(p[0]-ax) >= -1e-6
        for p, q in zip(poly, poly[1:]+poly[:1]):
            a, b = ins(p), ins(q)
            if a: out.append(p)
            if a != b:
                d1 = (bx-ax)*(p[1]-ay)-(by-ay)*(p[0]-ax); d2 = (bx-ax)*(q[1]-ay)-(by-ay)*(q[0]-ax); t = d1/(d1-d2); out.append((lerp(p[0], q[0], t), lerp(p[1], q[1], t)))
        poly = out
        if len(poly) < 3: return []
    return poly
def tile(mb, R, poly, col, reg, z=0., bev=.018, h=.03, gap=.006, wood=False, var=.13):
    """Piastrella, lastra o asse di pavimento: bordo smussato e fuga scura."""
    if len(poly) < 3: return
    if reg is S_PAINT: reg = [S_PAINT[i] for i in (0, 1, 2, 3, 5, 6)]                               # senza le due pietre a righe, che sembrano assi
    cx, cy = sum(p[0] for p in poly)/len(poly), sum(p[1] for p in poly)/len(poly); n = len(poly); rad = max(math.dist(p, (cx, cy)) for p in poly)
    if rad < .03: return
    def ring(ins, zz): return [Vector((cx+(p[0]-cx)*max(0, 1-ins/max(.02, math.dist(p, (cx, cy)))), cy+(p[1]-cy)*max(0, 1-ins/max(.02, math.dist(p, (cx, cy)))), zz)) for p in poly]
    dz = R.uniform(-.004, .004); A, B, T = ring(gap, z-h), ring(gap+.004, z-bev*.6+dz), ring(gap+bev, z+dz); q = R.uniform(1-var, 1+var*.5); w = R.uniform(-.05, .05); base = (q*(1+w), q, q*(1-w)); reg = R.choice(reg) if isinstance(reg, list) else reg
    if wood: e = max(zip(poly, poly[1:]+poly[:1]), key=lambda g: math.dist(*g)); an = math.atan2(e[1][1]-e[0][1], e[1][0]-e[0][0])
    else: an = R.uniform(0, 6.28)
    ca, sa = math.cos(an), math.sin(an); ou, ov = R.uniform(.25, .75), R.uniform(.35, .65)
    def U(p): x, y = p.x-cx, p.y-cy; a, b = x*ca+y*sa, -x*sa+y*ca; return uv(reg, tri_wave(ou+a/2.1), tri_wave(ov+b/.45)) if wood else uv(reg, tri_wave(ou+a/.9), tri_wave(ov+b/.9))
    if h > .1:                                                                                     # blocco alto: i fianchi hanno UV proprie lungo il bordo
        run = 0
        for i in range(n):
            j = (i+1) % n; L = math.dist(poly[i], poly[j]); q_ = lambda a, p: uv(reg, tri_wave(ou+a/.9), tri_wave(ov+(p.z-z)/.9))
            with tint(mb, col): mb.add([A[i], A[j], B[j], B[i]], [(0, 1, 2, 3)], [q_(run, A[i]), q_(run+L, A[j]), q_(run+L, B[j]), q_(run, B[i])], [tuple(.70*k for k in base)]*2+[tuple(.86*k for k in base)]*2, smooth=False)
            run += L
        with tint(mb, col): mb.add(B+T, [tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [U(p) for p in B+T], [tuple(.86*k for k in base)]*n+[base]*n, smooth=False)
        return
    tops = [tuple(range(2*n, 3*n))]; X = []
    if wood and n == 4:                                                                            # assi lunghe a tratti di 35 cm, per raccogliere le ombre dei mobili
        i = 0 if math.dist(poly[0], poly[1]) > math.dist(poly[1], poly[2]) else 1; a0, a1, b1, b0 = (T[(i+j) % 4] for j in range(4)); k = round(math.dist(a0, a1)/.35)
        if k > 1: X = [q for j in range(1, k) for q in (a0.lerp(a1, j/k), b0.lerp(b1, j/k))]; L_ = [(2*n+i, 2*n+(i+3) % 4)]+[(3*n+2*j, 3*n+2*j+1) for j in range(k-1)]+[(2*n+(i+1) % 4, 2*n+(i+2) % 4)]; tops = [(p[0], q[0], q[1], p[1]) for p, q in zip(L_, L_[1:])]
    with tint(mb, col): mb.add(A+B+T+X, tops+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n+(i+1) % n, 2*n+i) for i in range(n)], [U(p) for p in A+B+T+X], [tuple(.35*k for k in base)]*n+[tuple(.62*k for k in base)]*n+[base]*(n+len(X)), smooth=False)
def rect_poly(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def ngon(r, n, off=0.): return [(r*math.cos(2*math.pi*(i+off)/n), r*math.sin(2*math.pi*(i+off)/n)) for i in range(n)]
def under(mb, bound, col='#4A3A30', z=-.025):
    with tint(mb, col): mb.add([(x, y, z) for x, y in bound], [tuple(range(len(bound)))], [uv(PLASTER, .5+.05*x, .5+.05*y) for x, y in bound], [1.]*len(bound), smooth=False)
def fl_hex(mb, R, bound, s, cols):
    under(mb, bound); e = max(max(abs(x), abs(y)) for x, y in bound)+s; n = int(e/s)+2
    for i in range(-n, n+1):
        for j in range(-n, n+1): cx, cy = 1.5*s*i, math.sqrt(3)*s*(j+.5*(i % 2)); p = clip([(cx+s*math.cos(math.pi*k/3), cy+s*math.sin(math.pi*k/3)) for k in range(6)], bound); tile(mb, R, p, R.choice(cols), PLASTER)
def fl_slabs(mb, R, bound, s, cols, jit=.30, gap=.012, keep=lambda x, y: True, wide_=1.35):
    """Lastre irregolari su corsi sfalsati."""
    e = max(max(abs(x), abs(y)) for x, y in bound); y = -e
    while y < e:
        h = s*R.uniform(.75, 1.25); x = -e-R.uniform(0, s); sk0 = 0
        while x < e:
            w = s*wide_*R.uniform(.7, 1.35); sk = R.uniform(-jit, jit)*s*.5; c = (x+w/2, y+h/2); b_ = min(w, h)*.10
            if keep(*c): tile(mb, R, clip([(x+sk0+b_, y), (x+w+sk-b_, y), (x+w+sk*.6, y+b_), (x+w-sk*.6, y+h-b_), (x+w-sk-b_, y+h), (x-sk0+b_, y+h), (x-sk0*.6, y+h-b_), (x+sk0*.6, y+b_)], bound), R.choice(cols), S_PAINT, gap=gap, bev=.03)
            x += w; sk0 = sk
        y += h
def fl_checker(mb, R, bound, s, c0, c1):
    under(mb, bound, '#8A6A54'); e = max(max(abs(x), abs(y)) for x, y in bound); n = int(e/s)+1
    for i in range(-n, n+1):
        for j in range(-n, n+1): tile(mb, R, clip(rect_poly(i*s, i*s+s, j*s, j*s+s), bound), c0 if (i+j) % 2 else c1, PLASTER, gap=.004, bev=.012, var=.10)
def fl_planks(mb, R, bound, w, cols, along='y', z=0., L=(1.4, 2.6)):
    under(mb, bound, '#3A2A20', z-.025); e = max(max(abs(x), abs(y)) for x, y in bound); a = -e
    while a < e:
        ww = w*R.uniform(.82, 1.15); t = -e-R.uniform(0, 1.5)
        while t < e: l = R.uniform(*L); tile(mb, R, clip(rect_poly(a, a+ww, t, t+l) if along == 'y' else rect_poly(t, t+l, a, a+ww), bound), R.choice(cols), W_PAINT, z, bev=.010, gap=.003, wood=True, var=.16); t += l
        a += ww
def fl_ring_planks(mb, R, bound, w, r0, r1, cols):
    under(mb, bound, '#3A2A20'); r = r0; turn(mb, [(r0, 0, .8), (0, .001, 1)], cols[0], n=20)
    while r < r1:
        n = max(6, round(2*math.pi*(r+w)/1.05)); off = R.random()
        for i in range(n):
            a0, a1 = 2*math.pi*(i+off)/n, 2*math.pi*(i+1+off)/n; am = (a0+a1)/2; tile(mb, R, clip([(r*math.cos(a0), r*math.sin(a0)), ((r+w)*math.cos(a0), (r+w)*math.sin(a0)), ((r+w)*math.cos(am), (r+w)*math.sin(am)), ((r+w)*math.cos(a1), (r+w)*math.sin(a1)), (r*math.cos(a1), r*math.sin(a1)), (r*math.cos(am), r*math.sin(am))], bound), R.choice(cols), W_PAINT, bev=.010, gap=.003, wood=True, var=.16)
        r += w
def fl_earth(mb, R, x0, x1, y0, y1, col, col2):
    """Terra battuta mossa con macchie."""
    nx, ny = round((x1-x0)/.16), round((y1-y0)/.16); a, b = hx(col), hx(col2)
    def cs(u, v): t = min(1, max(0, .5+1.6*n3((u*(x1-x0), v*(y1-y0), 3), .9))); g = .88+.35*n3((u*(x1-x0), v*(y1-y0), 9), 4.5); return tuple(min(1, lerp(p, q, t)*g) for p, q in zip(a, b))
    sheet(mb, lambda u, v: Vector((lerp(x0, x1, u), lerp(y0, y1, v), -.012+.018*n3((u*(x1-x0), v*(y1-y0), 0), 1.8))), nx, ny, PLASTER, cs, lambda u, v: (tri_wave(u*(x1-x0)/1.6), tri_wave(v*(y1-y0)/1.1)), flip=False)
def wall_frames(x0, x1, y0, y1):
    """Pareti viste da dentro: X locale lungo il muro, -Y verso la stanza."""
    return {'WallBack': (x0, y1, 0, x1-x0), 'WallRight': (x1, y1, -90, y1-y0), 'WallFront': (x1, y0, 180, x1-x0), 'WallLeft': (x0, y0, 90, y1-y0)}
def wall_plaster_in(mb, R, w, h, col, foot=.80, z0=0.):
    with tint(mb, col): plaster_wall(mb, R, w, h, z0, foot=foot, st=.22)
def bare_stones(mb, R, w, h, k, col):
    """Gruppi di pietre che affiorano dall'intonaco."""
    with tint(mb, col):
        for _ in range(k):
            x, z = R.uniform(.15, w-.8), R.uniform(.25, h-.4)
            for q in range(R.choice((2, 3, 3, 4))): stone(mb, R, x+.24*(q % 2)+R.uniform(-.04, .04), z+.16*(q//2), R.uniform(.20, .30), R.uniform(.13, .17), .035, .012)
def wall_planks_in(mb, R, w, h, cols, z0=0., pw=.22, mat_dark='#3A3430'):
    with tint(mb, mat_dark): quad(mb, [(0, .02, z0), (w, .02, z0), (w, .02, z0+h), (0, .02, z0+h)], PLASTER, .8)
    x = 0
    while x < w-.02: ww = min(pw*R.uniform(.75, 1.2), w-x); ww = w-x if w-x-ww < .08 else ww; box(mb, R, (x+ww/2, 0, z0+h/2), (ww-.008, .04, h), R.choice(cols), 2, bev=.007); x += ww
def frame_in(mb, R, w, h, z0=0., n=3, col=HONEY, t=.16, braces=True, plate=True, ends=True):
    """Ossatura a vista: ritti, trave alta e bassa, saette curve."""
    xs = [w*i/n for i in range(n+1)]
    for i, x in enumerate(xs):
        if not ends and i in (0, n): continue
        x_ = min(max(x, t/2), w-t/2); box(mb, R, (x_, -.03, z0+h/2), (t, .16, h), col, 2, bev=.02)
    if plate: box(mb, R, (w/2, -.04, z0+h-.08), (w, .20, .18), col, bev=.025); box(mb, R, (w/2, -.03, z0+.06), (w, .13, .12), col, bev=.018)
    if braces:
        for i in range(n):
            a, b = xs[i], xs[i+1]
            for x, sg in ((a+t*.5, 1), (b-t*.5, -1)):
                p = [(x, z0+h-.72), (x+sg*.13, z0+h-.42), (x+sg*.46, z0+h-.14)]
                for (xa, za), (xb, zb) in zip(p, p[1:]): L = math.hypot(xb-xa, zb-za); box(mb, R, ((xa+xb)/2, -.045, (za+zb)/2), (L+.05, .10, .10), col, 0, Matrix.Rotation(-math.atan2(zb-za, xb-xa), 4, 'Y'))
def window_in(mb, R, x, z, w, h, frame=HONEY, arch=False, sill=None, curtains=None, muntins=(1, 2)):
    """Finestra a luce propria con telaio spesso, traversini e davanzale."""
    with put(mb, x, 0, z):
        with put(mb, 0, -.045, 0): view(mb, w, h, x)
        for sx in (-1, 1): box(mb, R, (sx*(w/2+.03), -.08, h/2), (.10, .17, h+.10), frame, 2, bev=.018)
        box(mb, R, (0, -.09, h+.05), (w+.30, .20, .13), frame, bev=.025); box(mb, R, (0, -.13, -.05), (w+.26, .30, .08), frame, bev=.02)
        for i in range(muntins[0]): box(mb, R, (-w/2+w*(i+1)/(muntins[0]+1), -.07, h/2), (.045, .05, h), frame, 2, bev=.008)
        for i in range(muntins[1]): box(mb, R, (0, -.07, h*(i+1)/(muntins[1]+1)), (w, .05, .04), frame, bev=.008)
        if sill: [plant(mb, R, -w/2+w*(i+.5)/3, -.17, -.01, .72, sill if isinstance(sill, str) else None) for i in range(3)]
        if curtains:
            rod(mb, (-w/2-.35, -.16, h+.20), (w/2+.35, -.16, h+.20), .018, frame); [soft(mb, (s_*(w/2+.38), -.16, h+.165), (.07, .07, .07), BRASS, 2) for s_ in (-1, 1)]
            for s_ in (-1, 1): curtain(mb, s_*(w/2+.02), h+.19, .46, h+.45, curtains, s_, -.17)
def round_window_in(mb, R, z, r, frame):
    with put(mb, 0, 0, z):
        o = getattr(mb, 'sky', False); mb.sky = True; WINDOWS.append((mb.M @ Matrix.Translation((0, -.04, -r)), 1.7*r, 2*r))
        with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(0, -.04, 0)]+[(q*r*math.cos(.2618*i), -.04, q*r*math.sin(.2618*i)) for q in (.5, 1.) for i in range(24)], [(0, 1+i, 1+(i+1) % 24) for i in range(24)]+[(1+i, 25+i, 25+(i+1) % 24, 1+(i+1) % 24) for i in range(24)], [(0, 0)]*49, [(.5, .5, .3)]+[(.5+.5*q*math.cos(.2618*i), .5+.5*q*math.sin(.2618*i), .3) for q in (.5, 1.) for i in range(24)], smooth=False)
        mb.sky = o
        for i in range(12):
            a = 2*math.pi*(i+.5)/12
            with put(mb, r*1.10*math.cos(a), -.05, r*1.10*math.sin(a), 0, 0, -math.degrees(a)): box(mb, R, (0, -.02, 0), (.15, .17, 2*math.pi*r*1.16/12), frame, 2, bev=.02)
        for a in (0, 90):
            with put(mb, 0, -.065, 0, 0, 0, a): box(mb, R, (0, 0, 0), (2*r, .05, .05), frame, bev=.008)
        box(mb, R, (0, -.13, -r*1.12), (r*1.7, .22, .06), frame, bev=.02)
def door_in(mb, R, x, w=1.1, h=2.1, col='#8A5A34', arch=True, frame=None, stones='#C9B592'):
    """Porta vista da dentro, con cerniere di ferro, anello e chiavistello."""
    k0 = len(DOORS)
    with put(mb, x, -.03, 0):
        if arch and not frame:
            with tint(mb, stones): door(mb, R, w, h, True, col, True, False)
        else: door(mb, R, w, h, arch, col, False, False)
        o = mb.M; mb.M = Matrix(); [merge(mb, d[0], *d[1], d[2]) for d in DOORS[k0:]]; del DOORS[k0:]; mb.M = o                    # il kit mette l'anta in un file a parte: qui resta chiusa al suo posto
        for z in (.45, h*.66): box(mb, R, (-w*.10, -.125, z), (w*.74, .018, .07), IRONC, bev=.005); [soft(mb, (-w*.4+w*.2*i, -.14, z-.012), (.03, .02, .03), '#6A6866', 2, 0, 6, 4) for i in range(4)]
        n = 10; [rod(mb, (w*.30+.06*math.cos(6.283*i/n), -.14, h*.47+.06*math.sin(6.283*i/n)), (w*.30+.06*math.cos(6.283*(i+1)/n), -.14, h*.47+.06*math.sin(6.283*(i+1)/n)), .009, n=5) for i in range(n)]
        if frame:
            r = w/2+.08; k = 11 if arch else 0
            for s_ in (-1, 1): box(mb, R, (s_*r, -.06, (h-r*.9 if arch else h)/2), (.17, .20, h-r*.9 if arch else h), frame, 2, bev=.025)
            for i in range(k):
                a = math.pi*(i+.5)/k
                with put(mb, r*math.cos(a), -.06, h-r*.92+r*math.sin(a), 0, 0, -math.degrees(a)): box(mb, R, (0, 0, 0), (.17, .20, math.pi*(r+.09)/k), frame, 2, bev=.02)
            if not arch: box(mb, R, (0, -.07, h+.08), (w+.55, .22, .19), frame, bev=.03)
def radial_wall(mb, R, r, h, col, a0, a1, foot=.78):
    """Muro tondo visto da dentro tra gli angoli a0 e a1 (gradi)."""
    n = max(4, round((a1-a0)/7))
    f = lambda u, v: (lambda a, k: Vector((math.cos(a)*k, math.sin(a)*k, h*v)))(math.radians(lerp(a0, a1, u)), r-.035*n3((math.cos(math.radians(lerp(a0, a1, u)))*3, math.sin(math.radians(lerp(a0, a1, u)))*3, v*3), 1.5))
    with tint(mb, col): sheet(mb, f, n, 12, PLASTER, lambda u, v: lerp(foot, 1, min(1, v*2.2)), lambda u, v: (tri_wave(math.radians(lerp(a0, a1, u))*r/4), v*.95), flip=True)
def gable_boards(mb, R, x, f, y0, y1, zf, col, z0=0., n=16, t=.05):
    """Tavole verticali di un timpano sul piano X = x, viste dal lato f (+1 o -1), con la cima tagliata sulla linea zf(y)."""
    with tint(mb, '#2E2420'):                                                                     # fondo scuro: tra una tavola e l'altra non si vede il cielo
        K = 40; Q = [(y0, z0), (y1, z0)]+[(lerp(y1, y0, i/K), max(z0+.01, zf(lerp(y1, y0, i/K)))) for i in range(K+1)]; Q = Q if f > 0 else Q[::-1]
        mb.add([(x-f*(t/2+.012), y, z) for y, z in Q], [tuple(range(len(Q)))], [uv(W_PAINT[0], .3, .5)]*len(Q), [.35]*len(Q))
    for i in range(n):
        a, b = lerp(y0, y1, i/n)+.004, lerp(y0, y1, (i+1)/n)-.004; c = R.choice(col) if isinstance(col, (list, tuple)) else col; m = (a+b)/2; P = [(a, z0), (b, z0), (b, zf(b))]+([(m, zf(m))] if zf(m) > max(zf(a), zf(b)) else [])+[(a, zf(a))]
        P = P if f > 0 else P[::-1]; reg = R.choice(W_PAINT); q = R.uniform(.84, 1.); k = len(P); U = [uv(reg, .1+.4*(z-z0), .15+.7*(y-a)/(b-a)) for y, z in P]
        with tint(mb, c): mb.add([(x+f*t/2, y, z) for y, z in P]+[(x-f*t/2, y, z) for y, z in P], [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(k+j, k+(j+1) % k, (j+1) % k, j) for j in range(k)], U*2, [q]*k+[.6*q]*k, smooth=False)
def on_in(mb, r, deg, z=0.): a = math.radians(deg); return put(mb, r*math.cos(a), r*math.sin(a), z, deg-90)
def rim(rm, R, bound, col, stones=None, t=.22, skip_door=None, hole=None):
    """Bordo basso della stanza: trave o corso di pietre, perche' il taglio a pareti nascoste resti finito."""
    mb = rm.g['Base']; kx, ky = (1+.18/max(abs(q[i]) for q in bound) for i in (0, 1))
    if stones and hole:                                                                             # il fondo lascia aperto il vano della scala, altrimenti copre i gradini
        ex, ey = (max(abs(q[i]) for q in bound)*k for i, k in ((0, kx), (1, ky)))
        for f in ((-ex, hole[0], -ey, ey), (hole[1], ex, -ey, ey), (hole[0], hole[1], -ey, hole[2]), (hole[0], hole[1], hole[3], ey)): under(mb, rect_poly(*f), '#4A4038', -.045)
    elif stones: under(mb, [(x*kx, y*ky) for x, y in bound], '#4A4038', -.045)
    for a, b in zip(bound, bound[1:]+bound[:1]):
        L = math.dist(a, b); an = math.atan2(b[1]-a[1], b[0]-a[0]); nx, ny = math.sin(an), -math.cos(an)
        if stones:
            with put(mb, a[0]+nx*t*.4, a[1]+ny*t*.4, 0, math.degrees(an)), tint(mb, stones): stone_field(mb, R, -.03, L+.03, -.30, .02, .16, row=(.3, .32), wd=(.25, .5))
        else: box(mb, R, ((a[0]+b[0])/2+nx*t*.45, (a[1]+b[1])/2+ny*t*.45, -.09), (L+t*.5, t, .22), col, 0, Matrix.Rotation(an, 4, 'Z'), .03)
def room_box(rm, x0, x1, y0, y1, h, z0=0.):
    t = .3; rm.box((x0-t, y0-t, z0-.3), (x1+t, y1+t, z0))
    for a, b in (((x0-t, y0-t), (x0, y1+t)), ((x1, y0-t), (x1+t, y1+t)), ((x0, y0-t), (x1, y0)), ((x0, y1), (x1, y1+t))): rm.box((*a, z0), (*b, z0+h))
def poly_box(rm, bound, h):
    e = max(max(abs(x), abs(y)) for x, y in bound); rm.box((-e, -e, -.3), (e, e, 0))
    for a, b in zip(bound, bound[1:]+bound[:1]): L = math.dist(a, b); an = math.atan2(b[1]-a[1], b[0]-a[0]); rm.col.append((Matrix.Translation((a[0], a[1], 0)) @ Matrix.Rotation(an, 4, 'Z'), [-.1, -.3, 0], [L+.1, 0, h]))
def on_wall(rm, frames, g, piece, t, z=0., out=0., solid=True):
    """Appoggia un pezzo alla parete g, a t metri dall'inizio della parete."""
    x, y, rz, w = frames[g]; a = math.radians(rz); rm.put(piece, x+math.cos(a)*t+math.sin(a)*out, y+math.sin(a)*t-math.cos(a)*out, rz, z, g if z > .3 else 'Base', solid)
def beams_ceiling(rm, R, x0, x1, y0, y1, h, n, col, plank_cols, main=True):
    mb = rm.g['Ceiling']
    with tint(mb, plank_cols[0]):
        k = round((x1-x0)/.24)
        for i in range(k): plank(mb, R, (x0+(x1-x0)*(i+.5)/k, (y0+y1)/2, h+.05), ((x1-x0)/k-.008, y1-y0, .05), long=1, bev=.008)
    for i in range(n): x = lerp(x0, x1, (i+.5)/n); box(mb, R, (x, (y0+y1)/2, h-.08), (.17, y1-y0, .19), col, 1, bev=.025)
    if main: box(mb, R, ((x0+x1)/2, (y0+y1)/2, h-.27), (x1-x0, .24, .24), col, 0, bev=.035)
# ---------- stanze
def bakery(R):
    rm = Room('bakery'); r, h = 3.0, 2.55; b = rm.g['Base']; B = ngon(r, 32); lime = '#EAD9B5'
    fl_hex(b, R, B, .30, ('#B5623A', '#BE6C40', '#A95A36', '#C27448')); rim(rm, R, B, OAK, t=.24); dust(b, R, .1, -.75, .006, 2.6, 1.5, ground='#B5623A', k=900); dust(b, R, -.3, 1.0, .006, 1.8, .9, ground='#B5623A', k=420); poly_box(rm, B, 3.)
    for g, a0, a1 in (('WallBack', 0, 180), ('WallFront', 180, 360)):
        mb = rm.g[g]; radial_wall(mb, R, r, h, lime, a0, a1)
        with tint(mb, '#D9C49A'):
            for _ in range(15):
                a = R.uniform(a0+6, a1-6)
                if g == 'WallFront' and 255 < a < 285: continue
                with on_in(mb, r+.02, a, R.uniform(.2, h-.45)): [stone(mb, R, -.3+.25*q, R.uniform(-.03, .03)+.17*(q % 2), R.uniform(.20, .28), .16, .05) for q in range(R.choice((2, 3)))]
        n = 11
        for i in range(n):                                                                       # trave ad anello e puntoni
            a = lerp(a0, a1, (i+.5)/n)
            with on_in(mb, r-.03, a, h+.04): box(mb, R, (0, 0, .08), (math.pi*r/n+.06, .26, .42), OAK, bev=.03)
        n = 9; roof = 'WallBack' if g == 'WallBack' else 'Ceiling'; mc = rm.g[roof]; top = 1.95
        for i in range(n+1):
            if i == n and g == 'WallFront': continue
            a = math.radians(lerp(a0, a1, i/n)); c, s_ = math.cos(a), math.sin(a); 
            with tint(mc, OAK): log(mc, R, (c*r*1.0, s_*r*1.0, h+.16), (c*.45, s_*.45, h+top), .075, .065, wob=.12)
        f = lambda u, v: (lambda a, q: Vector((math.cos(a)*q, math.sin(a)*q, h+.24+top*v)))(math.radians(lerp(a0, a1, u)), lerp(r+.12, .42, v))
        k = 8
        for j in range(k):
            g_ = lambda u, v, j=j: f(u, (j+v)/k)+Vector((0, 0, -.05*(1-v)-.02*math.sin(u*60+j)))
            with tint(mc, '#D9AE58', False): sheet(mc, g_, 40, 2, THATCH, lambda u, v: lerp(.62, 1, v), lambda u, v, j=j: (tri_wave(u*4+j*.3), lerp(.65, 1, v)), flip=True)
        with tint(mc, OAK): [log(mc, R, tuple(f((i)/12, q)-Vector((0, 0, .06))), tuple(f((i+1)/12, q)-Vector((0, 0, .06))), .028, seg=1, ends=(0, 0)) for q in (.3, .62) for i in range(12)]
    with on_in(rm.g['WallFront'], r-.02, 270): door_in(rm.g['WallFront'], R, 0, 1.15, 2.1, '#8A5A34', stones='#D9C6A0')
    def at(p, deg, inset, z=0., g=None, solid=True, rz=0): a = math.radians(deg); rm.put(p, (r-inset)*math.cos(a), (r-inset)*math.sin(a), deg-90+rz, z, g or ('Base' if z < .3 else 'WallBack' if deg <= 180 else 'WallFront'), solid)
    at(p_bread_oven(R), 83, .98); at(p_bread_rack(R), 128, .42); at(p_hatch(R), 171, .10, 0, 'Base'); at(p_logs(R, .85, 5), 107.5, .02)
    for d, m in ((58, 1), (54, 0)): at(p_peel(R, m), d, .26, solid=False)
    at(p_dough_trough(R), 22, .36); at(p_basket(R, .32, .40, 'straw'), 348, .48); at(p_wall_lantern(R), 143, .02, 2.1); at(p_wall_lantern(R), 12, .02, 2.1); at(p_straw(R, 'ring'), 113, .02, 2.15, solid=False)
    with on_in(rm.g['WallBack'], r-.03, 37): round_window_in(rm.g['WallBack'], R, 1.62, .36, OAK)
    at(p_pegs(R, .7, ((-.15, .22, .6, STRAWC), (.14, .20, .55, '#C99A3E'))), 16, .02, 1.75, solid=False)
    for deg, q, s_ in ((41, .55, 1.), (35, .86, .92), (46, .95, .85)): m = MB(); sack(m, R, 0, 0, s_); at(m, deg, q)
    m = MB(); jar(m, 0, 0, 0, '#D9C6A8', .50, .21, .55); at(m, 0, .40); rm.put(p_kneading_table(R), .05, -.45, 12)
    for d, q, s_ in ((197, .30, 1.3), (146, .32, .9)): m = MB(); plant(m, R, 0, 0, 0, s_); at(m, d, q, solid=False)
    at(p_bench(R, 1.0, .28, .42), 187, 1.0, rz=0)
    rm.light('omni', (.3, 1.35, 1.35), '#FF9A4A', 3.2, 4.5, True); rm.light('omni', (-2.1, 1.6, 2.0), '#FFC27A', 1.3, 3.2); rm.light('omni', (2.4, .6, 1.95), '#FFC27A', 1.1, 3.0); rm.light('omni', (-2.0, .2, 1.6), '#DCE8F6', 1.6, 3.5)
    at(p_ladder(R, h+.1, .50, .62), 200, .10); rm.put(p_trapdoor(R, .85), -1.05, -2.05, 26, solid=False)                    # soffitta e cantina
    rm.exits += [dict(to='outside', at=[0, 0, 2.85]), dict(to='bakery_loft', at=[-2.25, 0, .82]), dict(to='bakery_cellar', at=[-1.05, 0, 2.05])]
    rm.info = dict(size=[6., 6., 4.5], spawn=[0, .05, 2.3], cam='front'); return rm
def smithy(R):
    rm = Room('smithy'); x0, x1, y0, y1, h = -3.4, 3.4, -2.5, 2.5, 2.75; b = rm.g['Base']; F = wall_frames(x0, x1, y0, y1); stonec, wood = '#7A706A', '#6E4C34'
    fl_earth(b, R, x0-.15, x1+.15, y0-.15, y1, '#5E4A3E', '#4A3C36'); B = rect_poly(x0, x1, y0, y1); room_box(rm, x0, x1, y0, y1, h); rm.open_front(F['WallFront'], h)
    def path(x, y): return (abs(x-1.2-y*.25) < .85 and y < -.2) or (x < -.2 and y < -1.6 and x > -2.4)
    with put(b, 0, 0, .012): fl_slabs(b, R, B, .52, ('#7E7672', '#8A8078', '#6E6A6A'), .5, .03, path)
    drops(b, -1.4, -.3, .006, 2., 1.5, '#38302E', 10, R)
    for g in ('WallBack', 'WallLeft', 'WallRight'):
        x, y, rz, w = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            wall_plaster_in(mb, R, w, h, '#75665E', .62); bare_stones(mb, R, w, h, 11, stonec)
            with tint(mb, stonec): stone_field(mb, R, 0, w, -.1, .55, .10, row=(.22, .32), wd=(.3, .6), top_jag=.25)
            frame_in(mb, R, w, h, 0, 3 if g == 'WallBack' else 2, wood, .20)
    mb = rm.g['WallFront']
    for x in (x0+.1, -.9, 1.3, x1-.1): box(mb, R, (x, y0+.05, h/2), (.22, .22, h), wood, 2, bev=.03)
    box(mb, R, (0, y0+.05, h-.05), (x1-x0+.4, .24, .24), wood, bev=.03)
    zr = h+1.55
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):                                             # tetto di ardesia con puntoni
        mc = rm.g[g]; n = 8
        for i in range(n): x = lerp(x0+.15, x1-.15, i/(n-1)); box(mc, R, (x, sg*(y1+.35)/2, (h+zr)/2+.02), (.13, math.hypot(y1+.35, zr-h)+.1, .15), wood, 1, Matrix.Rotation(-sg*math.atan2(zr-h, y1+.35), 4, 'X'), .02)
        box(mc, R, (0, sg*(y1+.10), h+.17), (x1-x0+.3, .06, .42), wood)
        roof_face(mc, R, gable_f(x0-.35, x1+.35, sg*(y1+.55), h+.02, zr+.24), 'slate', '#5A6472', su=.40, sv=.32, T=.07)
    box(rm.g['WallBack'], R, (0, 0, zr-.06), (x1-x0+.5, .20, .24), wood, bev=.03)
    for g, x in (('WallLeft', x0), ('WallRight', x1)):
        mc = rm.g[g]; gable_boards(mc, R, x, 1 if x < 0 else -1, y0, y1, lambda y: h+(zr-h)*(1-abs(y)/(y1+.35)), '#6A5444', h, 14)
        box(mc, R, (x, 0, h+(zr-h)/2), (.18, .18, zr-h), wood, 2); [box(mc, R, (x, s_*1.0, h+.42), (.14, 1.35, .13), wood, 1, Matrix.Rotation(-s_*.62*-1, 4, 'X')) for s_ in (-1, 1)]
    on_wall(rm, F, 'WallLeft', p_forge(R), 2.35, out=.0); on_wall(rm, F, 'WallBack', p_bellows(R), 1.05, out=.95); on_wall(rm, F, 'WallBack', p_coal_bin(R), 2.35, out=.50)
    rm.put(p_anvil(R), -.55, -.55, 20); on_wall(rm, F, 'WallBack', p_barrel(R, .42, .82, '#5E7C8C'), 4.35, out=.62); on_wall(rm, F, 'WallBack', p_logs(R, .8, 3), 3.35, out=.05); on_wall(rm, F, 'WallBack', p_grindstone(R), 5.75, out=.85)
    m = p_smith_bench(R); on_wall(rm, F, 'WallRight', m, 3.55, out=.50); on_wall(rm, F, 'WallRight', p_bucket(R, .2, .36, '#4A5A66'), 4.75, out=.45)
    on_wall(rm, F, 'WallBack', p_tool_rail(R, ('hammer', 'tongs', 'tongs', 'blade', 'hammer', 'mallet', 'tongs'), 2.1, .46), 3.35, 2.05, solid=False); on_wall(rm, F, 'WallBack', p_tool_rail(R, ('blade',)*3, .95, .72), 5.55, 2.05, solid=False); on_wall(rm, F, 'WallBack', p_tool_rail(R, ('shoe',)*4, .8, .3), 3.3, 1.38, solid=False); on_wall(rm, F, 'WallLeft', p_tool_rail(R, ('hammer', 'tongs', 'tongs', 'hammer', 'tongs'), 1.2, .40), 4.05, 1.95, solid=False)
    on_wall(rm, F, 'WallBack', p_straw(R, 'ring'), 6.42, 1.95, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 6.42, 2.45, solid=False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), .75, 2.1, solid=False)
    with tint(b, '#403A3E'): [boulder(b, R, (x0+1.5+R.gauss(0, .35), -.95+R.gauss(0, .25), 0), (.12, .11, .09), .2) for _ in range(26)]; [boulder(b, R, (-.9+R.gauss(0, .45), y1-.9+R.gauss(0, .18), 0), (.11, .10, .08), .2) for _ in range(16)]
    for x, y, a in ((.7, 1.1, 20), (1.0, .9, 130), (.2, 1.2, 250)):
        with put(b, x, y, .02, a, -90): hang_tool(b, R, 'shoe')
    rm.light('omni', (-2.5, -.1, 1.45), '#FF7A2A', 4.5, 5.0, True); rm.light('omni', (3.0, 2.1, 2.2), '#FFC27A', 1.5, 3.4); rm.light('omni', (-3.0, -1.8, 2.0), '#FFC27A', 1.2, 3.); rm.light('omni', (1., -2.2, 2.4), '#CFE0F2', 2.0, 5.5)
    rm.exits.append(dict(to='outside', at=[.2, 0, 2.6]))
    rm.info = dict(size=[6.8, 5., 4.3], spawn=[.2, .05, 2.0], cam='corner'); return rm
def dyer(R):
    rm = Room('dyer'); a = 2.6; h = 2.75; z2 = h+.22; h2 = 2.7; b = rm.g['Base']; F = wall_frames(-a, a, -a, a); B = rect_poly(-a, a, -a, a); blue = ('#5F78AC', '#5670A6', '#6A82B2', '#546AA0', '#6F88B4'); wood = '#8A5F3C'
    under(b, B, '#5E5248'); fl_slabs(b, R, B, .42, ('#A8997F', '#B3A48A', '#9A8E7A', '#A39070'), .35, .012); rim(rm, R, B, wood)
    for x, y, c, k in ((-.2, -1.0, '#5F74B4', 6), (.5, -1.7, '#5F74B4', 5), (1.1, -.6, '#B0627A', 4), (-.9, .2, '#8A7AA8', 4)): drops(b, x, y, .006, .9, .7, c, k, R)
    with put(b, .75, -1.75, .008): box(b, R, (0, 0, 0), (.62, .42, .02), '#3A302A'); [box(b, R, (-.24+.08*i, 0, .012), (.035, .40, .02), IRONC, 1, bev=.005) for i in range(7)]; box(b, R, (0, -.5, .0), (.18, .8, .02), '#6A5A4C', 1)
    room_box(rm, -a, a, -a, a, 6.)
    for g in ('WallBack', 'WallLeft', 'WallRight', 'WallFront'):
        x, y, rz, w = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz): wall_planks_in(mb, R, w, z2+h2, blue); frame_in(mb, R, w, h, 0, 2, wood); frame_in(mb, R, w, h2, z2, 2, wood)
    with put(rm.g['WallFront'], a, -a, 0, 180): door_in(rm.g['WallFront'], R, 1.35, 1.0, 2.05, '#7A5238', False, wood)
    x, y, rz, w = F['WallLeft']
    with put(rm.g['WallLeft'], x, y, 0, rz): window_in(rm.g['WallLeft'], R, 1.35, z2+.95, .85, 1.0, wood)
    x, y, rz, w = F['WallRight']
    with put(rm.g['WallRight'], x, y, 0, rz): window_in(rm.g['WallRight'], R, 2.6-1.25, z2+.95, .85, 1.0, wood); window_in(rm.g['WallRight'], R, 4.0, 1.0, .8, .9, wood)
    # solaio con vano scala sul lato destro in fondo
    hx0, hx1, hy0, hy1 = .75, a, -1.35, 1.05; U = 'Base'; mu = rm.g[U]
    for P in (rect_poly(-a, hx0, -.55, a), rect_poly(hx0, a, hy1, a)): fl_planks(mu, R, P, .24, ('#C99A5E', '#D3A468', '#BE8E54'), 'y', z2)
    for i in range(5): y_ = lerp(-.45, a-.12, i/4); x_ = hx0 if y_ < hy1 else a; box(mu, R, ((-a+x_)/2, y_, h+.06), (x_+a, .15, .20), wood, bev=.025)
    box(mu, R, ((-a+hx0)/2, -.58, h+.10), (hx0+a, .12, .30), wood, bev=.03); box(mu, R, (hx0, (hy1-.55)/2, h+.10), (.12, hy1+.55, .30), wood, 1, bev=.03); box(mu, R, ((hx0+a)/2, hy1, h+.10), (a-hx0, .12, .30), wood, bev=.03)
    rm.box((-a, -.6, h), (hx0, a, z2)); rm.box((hx0, hy1+.06, h), (a, a, z2))
    for p, q in (((-a+.1, -.5), (hx0, -.5)), ((hx0, -.5), (hx0, .30))):
        L = math.dist(p, q); n = max(1, round(L/.8)); [box(mu, R, (lerp(p[0], q[0], i/n), lerp(p[1], q[1], i/n), z2+.45), (.085, .085, .92), wood, 2) for i in range(n+1)]; an = Matrix.Rotation(math.atan2(q[1]-p[1], q[0]-p[0]), 4, 'Z'); [box(mu, R, ((p[0]+q[0])/2, (p[1]+q[1])/2, z2+z_), (L+.1, .07, .08), wood, 0, an) for z_ in (.48, .90)]
        rm.box((min(p[0], q[0])-.05, min(p[1], q[1])-.05, z2), (max(p[0], q[0])+.05, max(p[1], q[1])+.05, z2+.95))
    # scala ripida: da (2.05, -1.9) a (2.05, 1.05)
    p0, p1 = Vector((2.02, -1.72, 0)), Vector((2.02, hy1, z2)); n = 12; v = p1-p0; pitch = math.atan2(v.z, v.y)
    for sx in (-1, 1): box(mu, R, tuple((p0+p1)/2+Vector((sx*.45, 0, 0))), (.07, v.length+.1, .20), wood, 1, Matrix.Rotation(pitch, 4, 'X'), .02); rod(mu, p0+Vector((sx*.47, .1, .95)), p1+Vector((sx*.47, .0, .92)), .032, wood, reg=W_PAINT[1]); [rod(mu, p0+v*t+Vector((sx*.47, 0, 0)), p0+v*t+Vector((sx*.47, 0, .95)), .025, wood) for t in (.06, .5, .94)]
    for i in range(1, 12): q, t = p0+v*i/12, p0+v*(i+1)/12; rm.box((q.x-.52, q.y, q.z), (q.x-.46, t.y, t.z+.85))      # il corrimano tiene davvero: di lato non si cade
    for i in range(n): p = p0+v*(i+.6)/n; box(mu, R, tuple(p), (.88, .22, .05), '#A67A4C')
    rm.info['ramp'] = [list(p0), list(p1+v*.015), .9]                                          # quattro dita oltre il bordo: chi sale non batte contro lo spigolo del solaio
    on_wall(rm, F, 'WallLeft', p_cauldron_stove(R), 1.75, out=.75); on_wall(rm, F, 'WallLeft', p_basket(R, .36, .40, 'wool'), .5, out=.48); on_wall(rm, F, 'WallLeft', p_basket(R, .27, .30, 'wool'), .42, out=1.15)
    rm.put(p_dye_tub(R, '#3E57B0'), .25, .55, 200); rm.put(p_dye_tub(R, '#B8365A', .56, .55), 1.05, -.55, -60); rm.put(p_bucket(R, .17, .28, '#3E57B0'), .1, -.42); rm.put(p_bucket(R, .16, .26, '#B8365A'), .30, -1.15)
    m = p_table(R, 1.35, .5, .72, '#8A5F3C', 'log'); 
    with put(m, .1, -.26, .725): drape(m, .30, .30, '#3E57A6', .30, 0, 2, .012)
    with put(m, .42, -.26, .725): drape(m, .28, .36, '#B4475A', .30, 0, 2, .012, 3)
    on_wall(rm, F, 'WallBack', m, 3.05, out=.36); on_wall(rm, F, 'WallBack', p_shelf(R, 1.35, 2, .22, .36, wood, fill_pigments), 3.05, 1.45, solid=False); on_wall(rm, F, 'WallBack', p_logs(R, .6, 3), 2.0, out=.05); on_wall(rm, F, 'WallBack', p_barrel(R, .24, .5, '#6A4A7A', True), 1.5, out=.45); 
    with put(rm.g['WallBack'], -a, a): door_in(rm.g['WallBack'], R, .80, .95, 2.0, '#8A5F3C', True, wood)
    on_wall(rm, F, 'WallLeft', p_cloth_pole(R, .9, ('#3E57A6', '#4A62B0', '#B4475A'), .85), .85, 2.0, out=.22, solid=False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 3.6, 2.1, solid=False)
    # piano di sopra
    rm.put(p_loom(R), -.75, 1.05, 90, z2); rm.put(p_spinning_wheel(R), 1.15, 1.75, 20, z2); rm.put(p_stool(R, .20, .42, OAK, '#D9C7A4'), 1.75, 1.42, 0, z2); on_wall(rm, F, 'WallBack', p_fabric_rack(R), 4.45, z2, out=.22)
    rm.put(p_basket(R, .24, .26, '#7A6A8A'), .35, .15, 0, z2); rm.put(p_rug(R, 2.0, 1.2, (CREAM, '#3E57A6', '#B4475A', '#6E9A4E', '#D9C7A4')), -.9, .3, 0, z2+.004, solid=False)
    for t, y_, cs in ((1.0, .0, ('#3E57A6', '#B4475A', '#7E9A4E', '#D3A03C')), (1.9, 0, ('#B4475A', '#3E57A6', CREAM, '#E6D6B4'))): rm.put(p_cloth_pole(R, 1.3, cs, 1.15), -a+.45+(.5 if t > 1.5 else 0), -a+t+.75, 90, z2+2.15, 'WallLeft', False)
    for t, z_ in ((2.35, 1.95), (2.95, 1.75)): on_wall(rm, F, 'WallBack', p_straw(R, 'disc'), t, z2+z_, solid=False)
    on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.55, z2+2.0, solid=False)
    mc = rm.g['Ceiling']; [box(mc, R, (0, lerp(-a, a, (i+.5)/6), z2+h2+.05), (2*a, .15, .18), wood) for i in range(6)]; [box(mc, R, (-a+2*a*(i+.5)/20, 0, z2+h2+.16), (2*a/20-.008, 2*a, .04), '#9A744C', 1) for i in range(20)]
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): box(mc, R, (sx*(a-.02), sy*(a-.02), z2+h2+.08), (.14 if sx else 2*a, .14 if sy else 2*a, .24), wood)   # fascia tra parete e soffitto
    rm.light('omni', (-1.85, -.7, 1.25), '#FF8A3A', 2.6, 3.6, True); rm.light('omni', (-2.1, 1.0, 1.95), '#FFC27A', 1.4, 3.2); rm.light('omni', (1.0, 2.1, z2+1.8), '#FFC27A', 1.6, 3.6); rm.light('omni', (-1.7, -1.4, z2+1.7), '#DCE8F6', 2.2, 4.2); rm.light('omni', (1.2, -1.6, 1.9), '#DCE8F6', 1.6, 4.)
    on_wall(rm, F, 'WallLeft', p_ladder(R, h2+.05, .50, .60), 4.55, z2, out=.12); rm.exits += [dict(to='outside', at=[1.25, 0, 2.55]), dict(to='dyer_attic', at=[-2.1, z2, -1.95])]
    rm.info.update(size=[5.2, 5.2, 5.9], spawn=[1.2, .05, 2.0], cam='corner'); return rm
def potter(R):
    rm = Room('potter'); x0, x1, y0, y1, h = -3.3, 3.3, -2.4, 2.4, 2.65; b = rm.g['Base']; clay = '#C97A50'; rc = .7
    def rr(ins=0, k=7): return [(sx*(x1-rc)+(rc-ins)*math.cos(math.radians(a0+90*i/k)), sy*(y1-rc)+(rc-ins)*math.sin(math.radians(a0+90*i/k))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(k+1)]
    B = rr(); fl_checker(b, R, B, .40, '#E8D6B4', '#C2683E'); poly_box(rm, B, h)
    def shell(pts, mb):
        """Parete d'argilla continua con angoli tondi e labbro in cima."""
        L = [0]; [L.append(L[-1]+math.dist(p, q)) for p, q in zip(pts, pts[1:])]
        def P(u): 
            t = u*L[-1]; i = max(0, min(len(L)-2, next((k for k in range(len(L)-1) if L[k+1] >= t), len(L)-2))); q = (t-L[i])/(L[i+1]-L[i]); return Vector((lerp(pts[i][0], pts[i+1][0], q), lerp(pts[i][1], pts[i+1][1], q), 0))
        n = round(L[-1]/.2)
        def f(u, v): p = P(u); c = Vector((0, 0, 0)); d = (c-p).normalized(); return p+d*.045*n3((p.x, p.y, v*h), 1.1)+Vector((0, 0, v*h))
        with tint(mb, clay):
            sheet(mb, f, n, 12, PLASTER, lambda u, v: lerp(.74, 1, min(1, v*2)), lambda u, v: (tri_wave(u*L[-1]/3.2), v*.95), flip=True)
            sheet(mb, lambda u, v: P(u)*(1+.075*v)+Vector((0, 0, h+.04*math.sin(v*math.pi))), n, 4, PLASTER, 1., lambda u, v: (tri_wave(u*L[-1]/3.2), .2+.1*v), flip=True)
    k = 8; TR, TL, BL, BR = B[:k], B[k:2*k], B[2*k:3*k], B[3*k:]
    shell(TR[4:]+TL[:4+1], rm.g['WallBack']); shell(TL[4:]+BL[:5], rm.g['WallLeft']); shell(BL[4:]+BR[:5], rm.g['WallFront']); shell(BR[4:]+TR[:5], rm.g['WallRight'])
    with tint(b, clay):                                                                          # cordolo d'argilla a terra
        o = B+B[:1]; [sheet(b, lambda u, v, p=p, q=q: Vector((lerp(p[0], q[0], u), lerp(p[1], q[1], u), 0))*(1+.075*v)+Vector((0, 0, .05*math.sin(min(1, v*1.0)*math.pi)+.02)), 1, 4, PLASTER, 1., lambda u, v: (.3+.1*u, .3+.1*v), flip=True) for p, q in zip(o, o[1:])]
        [quad(b, [(q[0]*1.075, q[1]*1.075, .02), (p[0]*1.075, p[1]*1.075, .02), (p[0]*1.075, p[1]*1.075, -.28), (q[0]*1.075, q[1]*1.075, -.28)], PLASTER, .8) for p, q in zip(o, o[1:])]
    F = wall_frames(x0, x1, y0, y1)
    def niche(g, t, z, w, hh, items):
        x, y, rz, _ = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz), put(mb, t, -.06, z):
            n = 12; arc = [(w/2*math.cos(math.pi*i/n), hh-w/2+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]; P = [(w/2, 0)]+arc+[(-w/2, 0)]
            with tint(mb, '#8E4E32'): mb.add([(px, 0, pz) for px, pz in P], [tuple(range(len(P)))], [uv(PLASTER, .5+.3*px, .3+.3*pz) for px, pz in P], [lerp(.55, .95, pz/hh) for px, pz in P], smooth=False)
            for p, q in zip(P, P[1:]+P[:1]): L = math.dist(p, q); box(mb, R, ((p[0]+q[0])/2, -.03, (p[1]+q[1])/2), (L+.05, .11, .09), '#D58A5E', 0, Matrix.Rotation(-math.atan2(q[1]-p[1], q[0]-p[0]), 4, 'Y'), .03)
            if hh > .9: box(mb, R, (0, -.06, hh*.48), (w, .16, .04), OAK)
            for px, pz, c, s_ in items: jar(mb, px, -.08, pz+.045, c, .24*s_, .085*s_, .5)
    niche('WallLeft', .95, 1.05, .62, .80, ((-.12, 0, TEAL, 1.), (.13, 0, CREAM, 1.25))); niche('WallBack', 1.95+.15, 1.0, .85, 1.15, ((-.25, 0, '#A9583A', 1.), (0, 0, TEAL, 1.2), (.25, 0, CREAM, .9), (-.22, .57, TEAL, .8), (.02, .57, CREAM, .85), (.25, .57, '#A9583A', .9)))
    x, y, rz, w = F['WallFront']
    with put(rm.g['WallFront'], x, y+.02, 0, rz): door_in(rm.g['WallFront'], R, 2.3, 1.0, 2.0, '#8A5A3A', stones='#D9A27A'); window_in(rm.g['WallFront'], R, 5.2, 1.05, .6, .65, '#7A5238')
    x, y, rz, w = F['WallLeft']; wl = rm.g['WallLeft']
    with put(wl, x+.05, y, 0, rz): door_in(wl, R, 4.05-.35, .92, 1.95, '#7A5238', True, '#B9683F')
    on_wall(rm, F, 'WallLeft', p_shelf(R, 1.75, 3, .34, .46, '#7A5638', fill_pots(('#B5653E', '#C0744A', '#A9583A', '#CDA27C', CREAM, TEAL, '#B5653E'))), 2.25, .72, out=.06); on_wall(rm, F, 'WallLeft', p_logs(R, 1.3, 2), 2.25, out=.02, solid=False)
    on_wall(rm, F, 'WallBack', p_kiln(R), 4.30, out=.10); rm.put(p_tile_rack(R), x1-.75, y1-.95, -38); on_wall(rm, F, 'WallBack', p_logs(R, .85, 4), 2.1, out=.05); on_wall(rm, F, 'WallBack', p_table(R, .7, .45, .55, '#7A5638', 'log'), 3.0, out=.62)
    rm.put(p_clay_table(R), -.85, -.15, 75); rm.put(p_kick_wheel(R), .75, -.45); rm.put(p_stool(R, .22, .42, '#7A5638', '#D3BC96'), .55, -1.35); rm.put(p_big_jar(R), x0+.55, y0+.85); rm.put(p_bucket(R, .20, .36, '#CDBEA8'), -1.35, 1.0); rm.put(p_bucket(R, .16, .28), 1.75, -.35)
    for x_, y_, c, h_, r_ in ((1.6, -.85, '#7E766E', .13, .17), (.1, -1.0, '#7E766E', .12, .15)): bowl(b, x_, y_, 0, r_, c, '#A9A096')
    [box(b, R, (2.0+.23*i, .25+.1*(j % 2), .05+.10*j), (.21, .12, .095), '#B9603C') for j in range(3) for i in range(3-j)]
    for x_, y_, a_ in ((1.55, .15, 12), (1.0, -1.75, -8)):
        with put(b, x_, y_, .004, a_): [box(b, R, (-.36+.036*i, 0, .008), (.032, .45, .014), R.choice((STRAWC, '#C9A24A')), 1, bev=.004) for i in range(21)]
    on_wall(rm, F, 'WallLeft', p_straw(R, 'disc'), 1.70, 2.22, solid=False)
    for t in (.55, .40): m = MB(); plant(m, R, 0, 0, 0, 1.2, None, 1.6); rm.put(m, x0+.42, y0+1.55 if t > .5 else y0+.35, solid=False)
    mc = rm.g['Ceiling']
    for i in range(15):
        x_ = lerp(x0+.25, x1-.25, i/14)
        with tint(mc, OAK): log(mc, R, (x_, y0-.1, h-.10), (x_, y1+.1, h-.10), .075, wob=.12)
    with tint(mc, '#C9A06A'): quad(mc, [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)], WICK, .7)
    box(rm.g['WallBack'], R, (0, y1-.42, h-.28), (x1-x0-.5, .20, .22), OAK, bev=.03)
    with tint(rm.g['WallBack'], OAK): [log(rm.g['WallBack'], R, (lerp(x0+.7, x1-.7, i/10), y1-.75, h-.10), (lerp(x0+.7, x1-.7, i/10), y1+.12, h-.10), .07, wob=.12) for i in range(11)]
    for x_ in (-1.6, .1, 2.55): rm.put(p_hanging_lantern(R, .22), x_, y1-.52, 0, h-.38, 'WallBack', False)
    rm.light('omni', (1.0, .75, 1.2), '#FF8A3A', 3.6, 4.6, True); rm.light('omni', (-1.6, 1.75, 1.75), '#FFC27A', 1.5, 3.4); rm.light('omni', (.1, 1.75, 1.75), '#FFC27A', 1.0, 3.); rm.light('omni', (2.55, 1.75, 1.75), '#FFC27A', 1.5, 3.6); rm.light('omni', (-1.6, -1.9, 1.9), '#DCE8F6', 2.0, 4.5)
    rm.put(p_trapdoor(R, .90, '#7A5638'), 2.45, -1.60, 0, solid=False); rm.exits += [dict(to='outside', at=[1.0, 0, 2.35]), dict(to='potter_cellar', at=[2.45, 0, 1.60])]
    rm.info = dict(size=[6.6, 4.8, 2.7], spawn=[1.0, .05, 1.75], cam='corner'); return rm
def herbalist(R):
    rm = Room('herbalist'); r, h = 3.1, 2.45; b = rm.g['Base']; B = ngon(r, 8, .5); ap = r*math.cos(math.pi/8); W = 2*r*math.sin(math.pi/8); green = '#7F9A4A'; wood = '#7E4E32'
    fl_ring_planks(b, R, B, .20, 1.0, r+.1, ('#8E5C3A', '#99663F', '#84532F', '#A06E46')); fl = p_rug_round(R, 1.45, ('#5E8A4A', '#7E9A4E', '#4E7A5A', '#93A860', '#6E9058')); merge(b, fl, 0, .05, .004); rim(rm, R, B, OAK, '#C9B592', .22); poly_box(rm, B, h)
    face = lambda i: 45*i                                                                # facce a 0,45,...: 270 e' la porta
    for i in range(8):
        a = 45*i; g = 'WallBack' if 0 <= a <= 180 else 'WallFront'; mb = rm.g[g]
        with on_in(mb, ap, a), put(mb, -W/2, 0, 0):
            wall_plaster_in(mb, R, W, h, '#E2CDA2', .82)
            with tint(mb, '#C4B08C'): stone_field(mb, R, 0, W, -.05, .62 if a not in (0, 270) else .25, .09, row=(.18, .27), wd=(.25, .55), top_jag=.2, hole=(W/2-.62, W/2+.62, -1, 3) if a == 270 else (W/2-.8, W/2+.8, -1, 3) if a == 0 else None)
            box(mb, R, (W/2, -.05, h-.04), (W+.12, .20, .20), green, bev=.03)
        p = B[i]
        with on_in(mb, r-.03, 45*i+22.5): box(mb, R, (0, 0, h/2), (.17, .17, h), green, 2, bev=.025)
        prof = [(1., 0), (.86, .52), (.66, 1.12), (.40, 1.72), (.10, 2.10)]; a_ = math.radians(45*i+22.5); gr = 'WallBack' if g == 'WallBack' else 'Ceiling'; mc = rm.g[gr]                      # costole curve
        for (q0, z0), (q1, z1) in zip(prof, prof[1:]):
            v0, v1 = Vector((math.cos(a_)*(r*q0), math.sin(a_)*(r*q0), h+.05+z0)), Vector((math.cos(a_)*(r*q1), math.sin(a_)*(r*q1), h+.05+z1)); v = v1-v0
            o = mc.M.copy(); mc.M = o @ Matrix.Translation((v0+v1)/2) @ Matrix.Rotation(a_, 4, 'Z') @ Matrix.Rotation(-math.atan2(v.z, -math.hypot(v.x, v.y)), 4, 'Y'); box(mc, R, (0, 0, 0), (v.length+.06, .15, .17), green, bev=.03); mc.M = o
        ms = rm.g['Ceiling']; b0, b1 = math.radians(45*i-22.5), math.radians(45*i+22.5)
        for (q0, z0), (q1, z1) in zip(prof, prof[1:]):
            P = [Vector((math.cos(t)*r*q*1.04, math.sin(t)*r*q*1.04, h+.16+z)) for t, q, z in ((b0, q0, z0), (b1, q0, z0), (b1, q1, z1), (b0, q1, z1))]
            K = [p*1.015+Vector((0, 0, .02)) for p in P]                                                  # fondo scuro dietro le tavole: niente luce dalle fughe
            with tint(ms, '#4A3826'): quad(ms, [K[1], K[0], K[3], K[2]], WICK, .7)
            if q0 == 1.:                                                                                 # chiusura tra trave e gronda
                with tint(ms, green): quad(ms, [Vector((p.x*.965, p.y*.965, h-.02)) for p in (P[1], P[0])]+[K[0], K[1]], W_PAINT[0], .7)
            for j in range(3):
                for l in range(4):
                    u0, u1, w0, w1 = l/4, (l+.97)/4, j/3, (j+1)/3; pt = lambda u, w: P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), w)
                    with tint(ms, R.choice(('#8A6A46', '#7E6040', '#96744E'))): quad(ms, [pt(u1, w0), pt(u0, w0), pt(u0, w1), pt(u1, w1)], R.choice(W_PAINT), R.uniform(.8, 1.))
    turn(rm.g['WallBack'], [(.36, h+2.02, .7), (.36, h+2.16, 1), (.16, h+2.24, .9), (.20, h+2.36, 1), (.08, h+2.46, .9), (.12, h+2.56, 1), (0, h+2.66, 1)], '#A9743E', n=16)
    def at(p, deg, inset, z=0., g=None, solid=True, rz=0, side=0.): t = math.radians(deg); q = ap-inset; rm.put(p, q*math.cos(t)+side*math.sin(t), q*math.sin(t)-side*math.cos(t), deg-90+rz, z, g or ('Base' if z < .3 else 'WallBack' if deg <= 180 else 'WallFront'), solid)
    wb, wf = rm.g['WallBack'], rm.g['WallFront']
    with on_in(wf, ap, 270): door_in(wf, R, 0, 1.1, 2.05, '#8A6238', True, green)
    with on_in(wb, ap, 135): round_window_in(wb, R, 1.55, .46, green)
    with on_in(wf, ap, 315): round_window_in(wf, R, 1.6, .36, green)
    at(p_apothecary(R), 90, .02); at(p_shelf(R, 1.75, 4, .24, .37, wood, fill_bottles), 45, .02, .62, 'WallBack'); at(p_small_fireplace(R), 180, .0); at(p_greenhouse(R, 1.7, 1.15, 1.95), 0, .0, rz=0, g='Base')
    rm.put(p_herbal_counter(R), .48, .20, 0); rm.put(p_armchair(R), -1.88, -.98, 62); m = p_stool(R, .20, .48, wood); cup(m, 0, .02, .485, '#D9C7A4', 1.2); book(m, R, -.05, -.06, .485, '#6E5A3E', (.18, .13, .03), 20); rm.put(m, .95, -1.45)
    at(p_pot_iron(R, .9), 180, .85, side=-.75, solid=False); at(p_basket(R, .30, .30, 'logs'), 135, .42, side=.35); at(p_logs(R, .5, 3), 180, .03, side=.92, solid=False)
    m = p_basket(R, .30, .34); plant(m, R, 0, 0, .18, 1.5, '#9A6AC0', 1.3); at(m, 315, .50)
    for deg, q, sd, s_, f_ in ((135, .30, -.75, 1.5, None), (180, .45, -1.05, 1.2, None), (225, .40, 0, 1.4, None), (225, .5, .6, 1.0, '#E6C86A')): m = MB(); plant(m, R, 0, 0, 0, s_, f_, 1.4); at(m, deg, q, side=sd, solid=False)
    cols = ('#9A62C4', '#8A9A4A', '#6E9A4A', '#9A62C4', '#A772CE', '#6E9A4A', '#7E9A5A', '#D9A23A', '#A772CE', '#C9B04A')
    for i, c in enumerate(cols):
        t = math.radians(8+164*i/9); q = r*(.80 if i % 2 else .62); z = h+.05+(.70 if i % 2 else 1.22)-.10; m = MB(); bunch(m, R, 0, 0, 0, c, .58, .17); rm.put(m, q*math.cos(t), q*math.sin(t), 0, z, 'WallBack', False)
    rm.put(p_straw(R, 'broom'), 0, .12, 0, h+1.95, 'WallBack', False, 1.5)
    for deg, z_, s_ in ((112.5, 1.9, 0), (157.5, 1.75, 0)):
        t = math.radians(deg); rm.put(p_wall_lantern(R), (r-.14)*math.cos(t), (r-.14)*math.sin(t), deg-90, z_, 'WallBack', False)
    def fw(u, v): q = 45 if u < .5 else 0; t = math.radians(q+(u*2 % 1-.5)*40); rr = ap/math.cos(math.radians((u*2 % 1-.5)*40))-.06; return (math.cos(t)*rr, math.sin(t)*rr, h-.05-(.65*v*v)), (-math.cos(t), -math.sin(t), 0)
    leaves(wb, R, fw, 260, .11)
    rm.light('omni', (-2.1, 0, .75), '#FF8A3A', 2.8, 3.6, True); rm.light('omni', (-1.9, 1.5, 1.6), '#FFC27A', 1.0, 2.8); rm.light('omni', (-1.0, 2.2, 1.7), '#FFC27A', 1.2, 3.); rm.light('omni', (2.6, 0, 1.5), '#DDF0DC', 2.2, 4.2); rm.light('omni', (0, 0, 3.3), '#FFE2B4', 1.4, 4.5)
    rm.put(p_trapdoor(R, .85, wood), -.95, -1.85, -24, solid=False); rm.exits += [dict(to='outside', at=[0, 0, 2.75]), dict(to='herbalist_cellar', at=[-.95, 0, 1.85])]
    rm.info = dict(size=[6.2, 6.2, 5.1], spawn=[0, .05, 2.2], cam='front'); return rm
def cartwright(R):
    rm = Room('cartwright'); x0, x1, y0, y1, h = -4., 4., -2.7, 2.7, 2.7; b = rm.g['Base']; F = wall_frames(x0, x1, y0, y1); grey = ('#A3A2A0', '#959492', '#AEACA8', '#8C8C8E'); wood = '#8E6238'; room_box(rm, x0, x1, y0, y1, h); rm.open_front(F['WallFront'], h)
    fl_earth(b, R, x0-.15, x1+.15, y0-.15, y1, '#C9A878', '#B08E64'); rim(rm, R, rect_poly(x0, x1, y0, y1), '#A8845A')
    with put(b, 0, 0, .025):
        for i in range(13): x = -.9+.25*i; box(b, R, (x+R.uniform(-.01, .01), -1.75+R.uniform(-.06, .06), 0), (.235, 1.35, .05), R.choice(('#C99A58', '#D3A664', '#BE8E50')), 1)
    for g in ('WallBack', 'WallLeft', 'WallRight'):
        x, y, rz, w = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz): wall_planks_in(mb, R, w, h, grey, pw=.25); n = 4 if g == 'WallBack' else 2; [box(mb, R, (min(max(w*i/n, .1), w-.1), -.04, h/2), (.19, .18, h), '#B0AEAA', 2, bev=.025) for i in range(n+1)]; box(mb, R, (w/2, -.06, h-.10), (w+.1, .22, .22), wood, bev=.03)
    mb = rm.g['WallFront']; [box(mb, R, (x, y0+.05, h/2), (.24, .24, h), '#B0AEAA', 2, bev=.03) for x in (x0+.1, -1.35, 1.35, x1-.1)]; box(mb, R, (0, y0+.05, h-.05), (x1-x0+.4, .24, .24), wood, bev=.03)
    rz_ = 1.9; prof = [(1.0, 0), (.90, .52), (.70, 1.05), (.40, 1.55), (0, rz_)]; zf = lambda q: next(lerp(z0, z1, (p0-q)/(p0-p1)) for (p0, z0), (p1, z1) in zip(prof, prof[1:]) if p1-1e-6 <= q <= p0+1e-6)
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):                                              # carena rovesciata
        mc = rm.g[g]
        for i in range(7):
            x = lerp(x0+.1, x1-.1, i/6)
            for (p0, za), (p1, zb) in zip(prof, prof[1:]): v = Vector((0, sg*(p1-p0)*y1, zb-za)); box(mc, R, (x, sg*(p0+p1)/2*y1, h+(za+zb)/2), (.13, v.length+.07, .17), wood, 1, Matrix.Rotation(math.atan2(v.z, v.y), 4, 'X'), .025)
        f = lambda u, v, sg=sg: Vector((lerp(x0-.4, x1+.4, u), sg*y1*lerp(1.12, 0, v)*1.0, h+.12+(zf(min(1, lerp(1.12, 0, v))) if lerp(1.12, 0, v) <= 1 else -.35*(lerp(1.12, 0, v)-1)/.12)))
        roof_face(mc, R, f, 'shingle', '#A9ABAE', su=.42, sv=.36, T=.06)
        for q in (.82, .5): box(mc, R, (0, sg*q*y1, h+zf(q)-.02), (x1-x0, .12, .12), wood, bev=.02)
    box(rm.g['WallBack'], R, (0, 0, h+rz_-.02), (x1-x0+.7, .20, .26), wood, bev=.03)
    for g, x in (('WallLeft', x0), ('WallRight', x1)):
        mc = rm.g[g]; gable_boards(mc, R, x, 1 if x < 0 else -1, -y1, y1, lambda y: h+zf(min(1, abs(y)/y1)), grey, h, 22)
        box(mc, R, (x+(.05 if x < 0 else -.05), 0, h+.0), (.16, 2*y1, .18), wood, 1)
    on_wall(rm, F, 'WallLeft', p_joiner_bench(R), 1.75, out=.50); on_wall(rm, F, 'WallLeft', p_stool(R, .17, .36), 1.55, out=1.25); on_wall(rm, F, 'WallLeft', p_tool_rail(R, ('saw', 'saw', 'blade', 'hammer', 'tongs', 'mallet', 'saw', 'blade', 'hammer'), 1.75, .46, True), 1.75, 1.95, out=.02, solid=False)
    on_wall(rm, F, 'WallLeft', p_straw(R, 'broom'), 3.45, 2.05, solid=False, out=.05); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), .45, 1.95, solid=False)
    on_wall(rm, F, 'WallBack', p_lumber_rack(R, 1.7), 1.15, out=.05)
    for t, z_, r_ in ((2.75, 1.75, .44), (3.75, 1.68, .38), (4.55, 1.72, .28), (3.3, .55, .36), (4.15, .62, .30)): on_wall(rm, F, 'WallBack', p_wheel(R, r_), t, z_, out=.06, solid=False)
    on_wall(rm, F, 'WallBack', p_pit_saw(R), 5.55, out=.03, solid=False); on_wall(rm, F, 'WallRight', p_shaving_horse(R), 1.75-.2, out=1.35); on_wall(rm, F, 'WallRight', p_wheel_stand(R), 3.0, out=.55); on_wall(rm, F, 'WallBack', p_logs(R, .8, 3), 7.2, out=.05)
    rm.put(p_cart(R), -.35, -.35, -12); rm.put(p_spoke_barrel(R), 2.55, -1.75); rm.put(p_paint_bucket(R), 1.95, -2.15)
    rm.put(p_sawhorses(R), 1.25, 1.25, 8); rm.put(p_timber_stack(R, 1.7), -1.75, 2.28, 0)
    [shaving_heap(b, R, x_, y_, w_, h_, k_) for x_, y_, w_, h_, k_ in ((-2.75, -.35, 1.3, .16, 170), (1.5, .72, 1.5, .13, 170), (2.45, .35, 1.0, .10, 100), (-.4, .75, 1.1, .08, 90))]
    shavings(b, R, -2.2, -.6, .0, 2.2, 3.4, 150); shavings(b, R, .6, .3, .0, 5, 3.0, 170); shavings(b, R, 2.4, -.6, 0, 2, 3, 60)
    for x_, y_, s_ in ((-.62, 2.38, 1.), (2.35, 2.35, 1.1)): plant(b, R, x_, y_, 0, s_)
    for x_, y_, a_ in ((2.3, -2.4, 20), (1.6, -1.9, 70)):
        with put(b, x_, y_, .012, a_): soft(b, (0, 0, 0), (.42, .30, .035), '#A89878', 5, .25)
    rm.put(p_hanging_lantern(R, .35), .2, 1.95, 0, h+1.0, 'WallBack', False)
    rm.light('omni', (-3.5, -2.1, 1.9), '#FFC27A', 1.6, 3.6); rm.light('omni', (.2, 1.7, 2.9), '#FFC27A', 2.2, 4.6); rm.light('omni', (0, -2.3, 2.6), '#E6EEF8', 3.0, 7.0); rm.light('omni', (2.8, 1.0, 2.6), '#FFE6C0', 1.4, 4.4)
    rm.exits.append(dict(to='outside', at=[-1.9, 0, 2.8]))
    rm.info = dict(size=[8., 5.4, 4.6], spawn=[-1.9, .05, 2.2], cam='corner'); return rm
def lived_in_inn(rm, R, F, wb, x0, x1, y0, y1, h):
    """La locanda a meta' pomeriggio: qualcuno ha appena mangiato, qualcuno sta per arrivare."""
    b = rm.g['Base']; T = lambda p, x, y, rz=0, z=0., g='Base': rm.put(p, x, y, rz, z, g, False)
    T(p_napkin(R, '#8A4A78'), -1.55+.425, -1.40, 90, .78); T(p_napkin(R, '#9A5A86', -9), -1.55+.425, -1.02, 90, .78); m = MB(); feast(m, R, .79, (('plate', -.86, .20, 'stew'), ('spoon', -.72, .24, 80), ('tankard', -.95, -.08, 20), ('plate', .84, -.20, 'bones'), ('knife', .70, -.24, 100), ('tankard', .98, .08, 200), ('jug', .30, -.20, 140), ('tankard', .02, .28, 90, 0), ('apple', -.28, .24), ('apple', -.34, .17), ('crumbs', -.50, -.12), ('crumbs', .62, -.05), ('spill', 1.02, -.08), ('plate', .60, .26, 'cheese'), ('coins', -1.02, .22), ('grapes', .56, .02))); T(m, -1.55, -.65, 90)
    T(p_tossed_cloak(R), -.87, -.55, 90); T(p_bar_rag(R), x1-1.00, y1-1.45-.95-.13, 0, 1.085)
    m = MB(); [tankard(m, R, x, y, 0, a, f) for x, y, a, f in ((0, 0, 20, True), (.17, .05, 140, True), (-.52, .03, 250, False), (-.40, .10, 80, False), (-.46, .06, 10, False))]; coins(m, R, .34, -.02, 0, 6); spill(m, R, .10, -.10, 0, .30, .14); book(m, R, .62, .06, 0, '#7A4A34', (.24, .18, .035), 10); crumbs(m, R, -.2, -.04, 0, .3, .1, 20, '#9A6A3A'); [bottle(m, x, y, 0, c, .27, .045) for x, y, c in ((-.70, .12, '#4E7A4A'), (-.60, .16, '#6E4A2E'), (-.66, .03, '#4A6A9A'))]; candle(m, R, -.24, .10, 0, .15); T(m, x1-.95, y1-2.30, 0, 1.085)
    on_wall(rm, F, 'WallRight', p_notice_board(R), 3.05, 1.72, out=.06, solid=False); on_wall(rm, F, 'WallBack', p_pan_rack(R), 5.55, 2.30, out=.04, solid=False)
    T(p_hanging_food(R, 1.9), 2.9, 1.42, 0, h-.17, 'WallBack'); T(p_hanging_food(R, 1.3, ('herb', 'garlic', 'herb', 'onion', 'herb')), x0+.95, 1.55, 90, h-.17, 'WallBack')
    on_wall(rm, F, 'WallLeft', p_mantel_things(R), 3.2, 1.50, out=.66, solid=False); T(p_mud(R), .25, y0+.75, 6); scatter_straw(b, R, -1.2, 1.4, y0+.3, y0+1.5, 70); scatter_straw(b, R, x0+.3, x0+1.7, -1.7, 1.6, 60); [crumbs(b, R, x, y, .001, .9, .7, 26, c) for x, y, c in ((-1.0, -.6, '#C99A5E'), (1.55, -1.7, '#C99A5E'), (-2.7, 0, '#4A3A30'))]
    dust(b, R, -2.75, 0, .002, .9, 1.9, '#6E6058', '#6A4A32', 420); spill(b, R, 1.05, -.98, .003, .34, .26, '#5A3822')
    m = MB(); boots(m, R, 0, 0, 0, '#5E3E2A', 15); T(m, x0+.45, -2.55, 70); m = MB(); [log(m, R, (R.uniform(-.24, -.20), y, z), (R.uniform(.20, .26), y+R.uniform(-.02, .02), z), .055, wob=.2) for y, z in ((-.12, .055), (0, .055), (.12, .055), (-.06, .15), (.06, .15), (0, .245))]; rm.put(m, x0+.40, 1.42, 90)
def inn_common(R):
    rm = Room('inn_common'); x0, x1, y0, y1, h = -4.1, 4.1, -3.2, 3.2, 3.0; b = rm.g['Base']; F = wall_frames(x0, x1, y0, y1); wood = '#7E5232'; cream = '#E2CDA2'; B = rect_poly(x0, x1, y0, y1); room_box(rm, x0, x1, y0, y1, h)
    fl_planks(b, R, B, .30, ('#85552F', '#7A4C2A', '#915F38', '#6E4426'), 'y', 0, (1.6, 3.0)); rim(rm, R, B, wood)
    for g in F:
        x, y, rz, w = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            wall_plaster_in(mb, R, w, h, cream, .82)
            hole = {'WallLeft': (2.0, 4.4, -1, 9), 'WallFront': (w/2-.75, w/2+.75, -1, 3)}.get(g)
            with tint(mb, '#CDB890'): stone_field(mb, R, 0, w, -.05, .85, .08, row=(.20, .30), wd=(.28, .62), top_jag=.10, hole=hole)
            frame_in(mb, R, w, h, 0, 4 if w > 7 else 3, wood, .19, plate=False); box(mb, R, (w/2, -.05, h-.09), (w, .22, .20), wood, bev=.03)
    wl, wb, wf, wr = (rm.g[k] for k in ('WallLeft', 'WallBack', 'WallFront', 'WallRight'))
    with put(wl, *F['WallLeft'][:2], 0, 90): window_in(wl, R, 5.25-.05, 1.12, .85, 1.25, wood, muntins=(2, 3))
    with put(wf, x1, y0, 0, 180): door_in(wf, R, 4.1, 1.25, 2.2, '#8A5A34', stones='#CDB890'); window_in(wf, R, 1.5, 1.05, 1.0, 1.0, wood, sill='#C9607A'); window_in(wf, R, 6.7, 1.05, 1.0, 1.0, wood, sill='#C9607A')
    with put(wr, x1, y1, 0, -90): window_in(wr, R, 4.6, 1.05, .85, 1.0, wood)
    on_wall(rm, F, 'WallLeft', p_inn_fireplace(R, h, False), 3.2); on_wall(rm, F, 'WallLeft', p_cloaks(R), 1.15, 1.78, solid=False); on_wall(rm, F, 'WallLeft', p_stool(R, .17, .42), 1.75, out=.45); on_wall(rm, F, 'WallLeft', p_basket(R, .30, .30, 'logs'), .75, out=.45)
    m = MB(); [rod(m, (x_, 0, 0), (x_*.4, .22, .95), .012) for x_ in (-.12, 0, .12)]; [rod(m, (x_*.4, .22, .95), (x_*.4, .24, 1.02), .02, BRASS) for x_ in (-.12, 0, .12)]; on_wall(rm, F, 'WallLeft', m, 1.95, out=.30, solid=False)
    rm.put(p_corner_bench(R, 1.95, 1.55), x0+.03, y1-.03); m = p_round_table(R, .48, .72, '#94603A'); feast(m, R, .72, (('stub', .02, .10), ('plate', -.20, .10, 'stew'), ('spoon', -.16, -.06, 40), ('tankard', .22, .16, 60), ('tankard', -.05, -.26, 200), ('coins', .16, -.12), ('crumbs', -.12, -.02))); rm.put(m, x0+1.32, y1-1.28)
    on_wall(rm, F, 'WallBack', p_stairs(R, 2.79, h, .95), 3.73); rm.info['stair'] = [[x0+3.75+1.4, y1-.48, 0], [x0+3.75-1.39, y1-.48, h], .9]; rm.col.pop()
    with put(wb, x0+3.75, y1, 0): box(wb, R, (-1.45, -.98, h/2), (.16, .16, h), wood, 2)
    rm.put(p_bar(R), x1-1.10, y1-1.45, 0); rm.col.pop(); cx, cy = x1-1.10, y1-1.45; rm.box((cx-1.3, cy-1.2, 0), (cx+1.05, cy-.55, 1.1)); rm.box((cx-1.3, cy-1.2, 0), (cx-.65, cy+.95, 1.1))
    m = MB(); [box(m, R, (0, y_, .30), (1.62, .10, .60), wood, 0, bev=.02) for y_ in (-.26, .26)]; [box(m, R, (x_, 0, .57), (.12, .66, .08), '#8E5C38', 1) for x_ in (-.75, 0, .75)]; rm.put(m, x1-.90, y1-.44)
    for i in range(2): rm.put(p_cask(R, .33, .72), x1-1.30+.80*i, y1-.44, 0, .61, solid=False)
    on_wall(rm, F, 'WallBack', p_shelf(R, 1.7, 2, .26, .36, wood, fill_tavern), 7.2, 1.98, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 6.05, 2.3, solid=False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.0, 2.1, solid=False)
    rm.put(p_rug(R, 2.9, 2.1), -1.55, -.65, 90, .003, solid=False); rm.put(p_long_table(R, False), -1.55, -.65, 90)
    m = p_round_table(R, .62, .76, '#8E5C36'); feast(m, R, .76, (('stub', .02, .06), ('stub', .08, .02), ('loaf', -.10, -.30, 12), ('plate', .34, -.14, 'bones'), ('knife', .24, -.32, 70), ('tankard', .30, .24, 30), ('tankard', -.38, .20, 150), ('fallen', -.14, .34, 110), ('plate', -.40, -.06, 'cheese'), ('dice', .06, .30), ('coins', .16, .40), ('crumbs', .10, -.10), ('apple', .46, .06))); rm.put(m, 1.55, -1.75)
    for i in range(5): t = 2*math.pi*(i+.3)/5; rm.put(p_stool(R, .19, .46, R.choice(('#8E5C36', '#9A6840'))), 1.55+.98*math.cos(t), -1.75+.98*math.sin(t), 40*i)
    for x_, y_ in ((1.35, .25), (2.35, -.15)): rm.put(p_stool(R, .18, .68, '#7E5232', '#8A4258'), x_, y_)
    on_wall(rm, F, 'WallRight', p_basket(R, .24, .26, 'logs'), 2.95, out=.4); m = MB(); jar(m, 0, 0, 0, '#B08A5E', .48, .18, .6); on_wall(rm, F, 'WallRight', m, 3.45, out=.35); on_wall(rm, F, 'WallRight', p_barrel(R, .3, .7), 5.7, out=.45); m = MB(); plant(m, R, 0, 0, 0, 1.5, '#F0E2D0', 1.2); on_wall(rm, F, 'WallRight', m, 6.05, out=1.0, solid=False)
    with put(b, 0, y0+.55, .003): [box(b, R, (-.55+.05*i, 0, .008), (.045, .62, .016), R.choice((STRAWC, '#B98E3E')), 1, bev=.004) for i in range(23)]
    beams_ceiling(rm, R, x0, x1, y0, y1, h, 7, wood, ('#9A7048',)); rm.put(p_chandelier(R, .62, .80), -1.2, .35, 0, h-.15, 'Base', False); [box(b, R, (-1.2, .35, h-.09), (.20, .20, .10), wood)]
    [box(wb, R, (x_, y1-.55, h-.09), (.18, 1.1, .20), wood, 1, bev=.03) for x_ in (-1.2-1.35*0, 3.0)]; box(wl, R, (x0+1.6, .35, h-.10), (3.3, .19, .21), wood, bev=.03)
    on_wall(rm, F, 'WallLeft', p_straw(R, 'broom'), 3.15, 2.35, out=.50, solid=False)
    rm.light('omni', (-3.12, 0, .72), '#FF8A3A', 2.1, 6.5, True); rm.light('omni', (-1.2, .35, 2.22), '#FFC27A', 5.6, 6.5); rm.light('omni', (-3.3, 2.3, 1.9), '#E6EEF8', 1.5, 3.4); rm.light('omni', (1.9, 2.7, 2.0), '#FFC27A', 1.5, 3.4); rm.light('omni', (1.55, -1.75, 1.85), '#FFC27A', 1.7, 3.4); rm.light('omni', (3.5, .3, 1.9), '#FFC27A', 1.3, 3.2)
    with put(wb, x0, y1-.94): door_in(wb, R, 2.98, .78, 1.72, '#8E5C38', False, '#5E3C28')                                       # porta della cantina nel sottoscala
    rm.exits += [dict(to='outside', at=[0, 0, 3.1]), dict(to='inn_cellar', at=[x0+2.98, 0, -y1+1.05]), dict(to='inn_landing', at=[x0+2.4, h, -y1+.48])]
    lived_in_inn(rm, R, F, wb, x0, x1, y0, y1, h)
    rm.info.update(size=[8.2, 6.4, 3.], spawn=[0, .05, 2.4], cam='corner'); return rm
def inn_guest(R):
    rm = Room('inn_guest'); x0, x1, y0, y1, h = -3.1, 3.1, -2.6, 2.6, 2.6; b = rm.g['Base']; F = wall_frames(x0, x1, y0, y1); wood = '#875832'; plum = '#A9648E'; B = rect_poly(x0, x1, y0, y1); room_box(rm, x0, x1, y0, y1, h)
    fl_planks(b, R, B, .24, ('#C98F52', '#D39A5E', '#BE8448', '#CB9558'), 'y', 0, (1.5, 2.8)); rim(rm, R, B, wood)
    for g in F:
        x, y, rz, w = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz): wall_plaster_in(mb, R, w, h, plum, .84); frame_in(mb, R, w, h, 0, 3, wood, .17)
    wl, wb, wf, wr = (rm.g[k] for k in ('WallLeft', 'WallBack', 'WallFront', 'WallRight'))
    with put(wl, x0, y0, 0, 90): window_in(wl, R, 3.42, 1.05, .95, 1.10, wood, sill='#D98CA6', curtains='#8E4E78', muntins=(2, 2))
    with put(wf, x1, y0, 0, 180): door_in(wf, R, 2.1, 1.0, 2.05, '#7A5238', False, wood)
    zr = h+1.75
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):                                              # falda inclinata sul lungo
        mc = rm.g[g]
        [box(mc, R, (lerp(x0+.1, x1-.1, i/7), sg*(y1+.2)/2, (h+zr)/2+.02), (.12, math.hypot(y1+.2, zr-h)+.05, .15), wood, 1, Matrix.Rotation(-sg*math.atan2(zr-h, y1+.2), 4, 'X'), .02) for i in range(8)]
        n = 12; box(mc, R, (0, sg*(y1+.06), h+.17), (x1-x0+.2, .06, .40), '#8E6A46')
        for i in range(n): q = (i+.5)/n; box(mc, R, (0, sg*(y1+.3)*(1-q), lerp(h, zr, q)+.13), (x1-x0+.3, math.hypot(y1+.3, zr-h)/n-.006, .035), R.choice(('#8E6A46', '#9A7450', '#846040')), 0, Matrix.Rotation(-sg*math.atan2(zr-h, y1+.3), 4, 'X'))
        roof_face(mc, R, gable_f(x0-.2, x1+.2, sg*(y1+.42), h+.12, zr+.32), 'shingle', '#A05A42', su=.34, sv=.32, T=.04, under=False)
    box(rm.g['WallBack'], R, (0, 0, zr-.02), (x1-x0+.4, .18, .24), wood, bev=.03)
    for g, x in (('WallLeft', x0), ('WallRight', x1)):
        mc = rm.g[g]; f = 1 if x < 0 else -1
        with tint(mc, plum): p = [(x, -y1-.2, h), (x, y1+.2, h), (x, 0, zr)]; quad(mc, p if f > 0 else p[::-1], PLASTER, 1., [(0, 0), (.9, 0), (.45, .8)])
        [box(mc, R, (x+f*.04, sg*(y1+.2)/2, (h+zr)/2-.06), (.14, math.hypot(y1+.2, zr-h), .16), wood, 1, Matrix.Rotation(-sg*math.atan2(zr-h, y1+.2), 4, 'X')) for sg in (-1, 1)]; box(mc, R, (x+f*.04, 0, h+(zr-h)/2), (.13, .15, zr-h), wood, 2)
    on_wall(rm, F, 'WallLeft', p_canopy_bed(R), 1.50, out=.08); on_wall(rm, F, 'WallLeft', p_nightstand(R), .32, out=.32); on_wall(rm, F, 'WallLeft', p_nightstand(R), 2.62-.02, out=.32)
    on_wall(rm, F, 'WallLeft', p_desk(R), 3.55, out=.48); on_wall(rm, F, 'WallLeft', p_chair(R), 3.5, out=1.20); 
    rm.put(p_iron_stove(R, h+1.0), x0+.62, y1-.55, 25); on_wall(rm, F, 'WallBack', p_logs(R, .5, 2), 1.35, out=.05)
    on_wall(rm, F, 'WallBack', p_single_bed(R), 2.45, out=.08); on_wall(rm, F, 'WallBack', p_shelf(R, 1.5, 1, .30, .4, wood, fill_linen), 4.55, 1.75, solid=False); m = MB(); plant(m, R, 0, 0, 0, .8); on_wall(rm, F, 'WallBack', m, 3.62, 1.78, out=.15, solid=False)
    on_wall(rm, F, 'WallBack', p_washstand(R), 5.35, out=.30); on_wall(rm, F, 'WallBack', p_pegs(R, .4, ((0, .18, .5, CREAM),)), 4.35, 1.25, solid=False); on_wall(rm, F, 'WallBack', p_straw(R, 'broom'), 3.15, 2.05, solid=False, out=.03); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 5.95, 1.95, solid=False); on_wall(rm, F, 'WallRight', p_basket(R, .22, .26, 'straw'), .5, out=.35)
    rm.put(p_screen(R), 1.85, .25, 0); rm.put(p_rug_round(R, .92), .45, -.70, 0, .003, solid=False); rm.put(p_rug_round(R, .42, ('#8A5A3A', '#C9A878', '#A8656B')), -1.0, -2.1, 0, .003, solid=False, sc=1.)
    rm.put(p_chest(R), 2.0, -1.75, 90)
    beams = rm.g['Ceiling']; [box(beams, R, (x_, 0, h+.02), (.16, y1-y0, .18), wood, 1) for x_ in (-1.0, 1.0)]
    rm.light('omni', (-2.3, 1.7, .8), '#FF8A3A', 1.8, 3.0, True); rm.light('omni', (-2.5, .9, 1.9), '#E6EEF8', 2.8, 4.6); rm.light('omni', (-2.6, -2.1, 1.3), '#FFC27A', 1.3, 2.8); rm.light('omni', (2.6, 2.1, 1.8), '#FFC27A', 1.6, 3.4); rm.light('omni', (.4, -.4, 2.9), '#FFE2C0', 1.8, 5.5)
    rm.exits.append(dict(to='inn_landing', at=[1.0, 0, 2.55]))
    rm.info = dict(size=[6.2, 5.2, 4.4], spawn=[1.0, .05, 2.0], cam='corner'); return rm
ROOMS = dict(bakery=bakery, smithy=smithy, dyer=dyer, potter=potter, herbalist=herbalist, cartwright=cartwright, inn_common=inn_common, inn_guest=inn_guest)
FURNITURE = {
 'bread_oven': p_bread_oven, 'peel': p_peel, 'bread_rack': p_bread_rack, 'dough_trough': p_dough_trough, 'kneading_table': p_kneading_table, 'forge': p_forge, 'bellows': p_bellows, 'anvil': p_anvil, 'grindstone': p_grindstone,
 'smith_bench': p_smith_bench, 'coal_bin': p_coal_bin, 'barrel_water': lambda R: p_barrel(R, .36, .8, '#5E7C8C'), 'bucket': p_bucket, 'basket_wool': lambda R: p_basket(R, .32, .36, 'wool'), 'basket_logs': lambda R: p_basket(R, .30, .30, 'logs'), 'basket_straw': lambda R: p_basket(R, .30, .36, 'straw'),
 'cauldron_stove': p_cauldron_stove, 'dye_tub_indigo': lambda R: p_dye_tub(R, '#3E57B0'), 'dye_tub_madder': lambda R: p_dye_tub(R, '#B8365A'), 'loom': p_loom, 'spinning_wheel': p_spinning_wheel, 'fabric_rack': p_fabric_rack, 'cloth_pole': p_cloth_pole,
 'kiln': p_kiln, 'kick_wheel': p_kick_wheel, 'clay_table': p_clay_table, 'tile_rack': p_tile_rack, 'big_jar': p_big_jar, 'apothecary': p_apothecary, 'herbal_counter': p_herbal_counter, 'armchair': p_armchair, 'fireplace_small': p_small_fireplace, 'pot_iron': p_pot_iron,
 'joiner_bench': p_joiner_bench, 'lumber_rack': p_lumber_rack, 'cart_unfinished': p_cart, 'wheel_stand': p_wheel_stand, 'shaving_horse': p_shaving_horse, 'pit_saw': p_pit_saw, 'spoke_barrel': p_spoke_barrel, 'paint_bucket': p_paint_bucket, 'trestle': p_trestle,
 'fireplace_inn': p_inn_fireplace, 'bar': p_bar, 'cask': p_cask, 'long_table': p_long_table, 'corner_bench': p_corner_bench, 'chandelier': p_chandelier, 'stairs': p_stairs, 'canopy_bed': p_canopy_bed, 'single_bed': p_single_bed, 'desk': p_desk, 'chair': p_chair, 'iron_stove': p_iron_stove,
 'screen': p_screen, 'washstand': p_washstand, 'nightstand': p_nightstand, 'chest_teal': p_chest, 'chest_red': lambda R: p_chest(R, .9, .5, .52, '#A8432F'), 'round_table': p_round_table, 'stool': p_stool, 'stool_cushion': lambda R: p_stool(R, .20, .46, HONEY, STRAWC), 'bench': p_bench, 'table': p_table,
 'rug_round_teal': p_rug_round, 'rug_round_green': lambda R: p_rug_round(R, 1.3, ('#5E8A4A', '#7E9A4E', '#4E7A5A', '#93A860')), 'rug_plum': p_rug, 'pegs_cloaks': p_pegs, 'wall_lantern': p_wall_lantern, 'straw_ring': p_straw, 'straw_disc': lambda R: p_straw(R, 'disc'), 'straw_broom': lambda R: p_straw(R, 'broom'),
 'shelf_pots': lambda R: p_shelf(R, 1.75, 3, .34, .46, HONEY, fill_pots(('#B5653E', '#CDA27C', CREAM, TEAL))), 'shelf_bottles': lambda R: p_shelf(R, 1.4, 3, .24, .37, HONEY, fill_bottles), 'shelf_tavern': lambda R: p_shelf(R, 1.7, 2, .26, .42, HONEY, fill_tavern), 'shelf_linen': lambda R: p_shelf(R, 1.4, 1, .30, .4, HONEY, fill_linen),
 'tools_smith': lambda R: p_tool_rail(R, ('hammer', 'tongs', 'tongs', 'blade', 'hammer', 'mallet', 'tongs'), 1.8, .46), 'tools_joiner': lambda R: p_tool_rail(R, ('saw', 'saw', 'blade', 'hammer', 'mallet', 'saw'), 1.4, .46, True)}
STEPS = sorted((f for f in os.listdir(HERE) if f.startswith("hollow_plains_interiors_") and f.endswith(".py")), key=lambda f: int(f[24:-3]))                      # stanze e revisioni, in ordine di numero
for path in (*STEPS, "hollow_plains_interior_props.py", "hollow_plains_interior_space.py", "hollow_plains_interior_order.py"): exec(compile(open(f"{HERE}/{path}").read(), path, "exec"), globals())
LOOK = dict(background='#f3e6cf', ambient='#b79cae', ambient_energy=.34, light_gain=.95, range_gain=1.15, sun=dict(color='#ffe2c0', energy=.12, rotation=[-55, 40, 0]))
GAIN = dict(inn_common=1., floe_outpost_room=1.25, floe_ice_cellar=1.1, gate_room=1.25, herbalist=1.4, potter=1.35, cd_root_hut=1.35)                                                                             # la sala della locanda ha gia' il suo lampadario
def grade(rm):
    """Luce della stanza come nei concept: lanterne e fuoco dominano e fanno ombra, i riempimenti e la luce fredda restano sotto."""
    def key(l): r, g, b = (int(l['color'][i:i+2], 16)/255 for i in (1, 3, 5)); return 'cool' if b >= r else 'fire' if b < .52 and r > .95 else 'fill'
    rm.lights = [l for l in rm.lights if key(l) == 'fire' or getattr(rm, 'cool', False) and key(l) == 'cool']      # le stanze di ghiaccio e pietra tengono la luce fredda
    for l in rm.lights:
        k = key(l); l['energy'] = round(l['energy']*dict(cool=.50, fire=1.45*GAIN.get(rm.name, 1.75), fill=.42)[k], 3); l['range'] = round(l['range']*dict(cool=.95, fire=1.0 if rm.name in GAIN else 1.35, fill=1.)[k], 2)
        if k == 'fire': c = [int(l['color'][i:i+2], 16) for i in (1, 3, 5)]; l['color'] = '#%02X%02X%02X' % tuple(round(lerp(u, v, .8)) for u, v in zip(c, (255, 198, 144)))
    for g, q in ((g, q) for t in (TONE.get(rm.name),) if t for g, q in (*((w, t[0]) for w in GROUPS if w.startswith('Wall')), ('Ceiling', t[1]))): rm.g[g].c = [tuple(min(1.6, u*v) for u, v in zip(c, q)) for c in rm.g[g].c]
    rm.lights.sort(key=lambda l: (dict(fire=0, cool=1, fill=2)[key(l)], -l['energy']))
def occlude(rm, reach=1.15, n=16, depth=.86):
    """Ombre di contatto e angoli scuri salvati nel colore dei vertici: raggi in semisfera su tutta la stanza."""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for g in GROUPS: k = len(vs); m = rm.g[g]; vs += m.v; fs += [[k+i for i in f] for f, q in zip(m.f, m.m) if q == 0]
    T = BVHTree.FromPolygons(vs, fs); D = [(math.sqrt((i+.5)/n), 2.39996*i) for i in range(n)]; D = [Vector((r*math.cos(a), r*math.sin(a), math.sqrt(1-r*r))) for r, a in D]; dark = (.40, .27, .27)
    for g in GROUPS:
        m = rm.g[g]; N = [Vector((0, 0, 0)) for _ in m.v]; lit = set()
        for f, q in zip(m.f, m.m):
            if q == 2: lit.update(f); continue
            a, b, c = (m.v[f[i]] for i in (0, len(f)//3, 2*len(f)//3)); w = (b-a).cross(c-a)
            for i in f: N[i] += w
        for i, p in enumerate(m.v):
            if i in lit or N[i].length_squared < 1e-16: continue
            z = N[i].normalized(); x = z.orthogonal().normalized(); t = i*1.7; y = z.cross(x); x, y = x*math.cos(t)+y*math.sin(t), y*math.cos(t)-x*math.sin(t); o = p+z*.014; h = 0.
            for d in D:
                r = T.ray_cast(o, x*d.x+y*d.y+z*d.z, reach)[3]
                if r is not None: h += (1-r/reach)**1.2
            k = min(1., depth*1.45*h/n); m.c[i] = tuple(v*lerp(1, u, k) for v, u in zip(m.c[i], dark))
def patch(path):
    """Toglie le immagini incorporate e punta agli atlanti condivisi. Le superfici vanno in ordine inverso: nelle prove Godot 4.7.2 non
    attivava i colori dei vertici sulla prima."""
    import struct
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20+n]); binb = b[28+n:]; up = "../"*(1+os.path.relpath(path, OUT).count("/"))
    for m in g["meshes"]: m["primitives"].reverse()
    import numpy as np
    binb = bytearray(binb); view = lambda i, t, k: np.frombuffer(binb, t, g["accessors"][i]["count"]*k, g["bufferViews"][g["accessors"][i]["bufferView"]].get("byteOffset", 0)+g["accessors"][i].get("byteOffset", 0)); tris = {}
    for nd in g["nodes"]:                                                                          # via i triangoli senza area (punte dei blocchi smussati e delle forme tornite)
        if "mesh" not in nd: continue
        tris[nd["name"]] = 0
        for p in g["meshes"][nd["mesh"]]["primitives"]:
            P = view(p["attributes"]["POSITION"], "<f4", 3).reshape(-1, 3).astype("f8"); a = g["accessors"][p["indices"]]; I = view(p["indices"], {5121: "u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]], 1).reshape(-1, 3)
            A = P[I]; ok = np.linalg.norm(np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]), axis=1) > 1e-9; K = I[ok].tobytes(); o = g["bufferViews"][a["bufferView"]].get("byteOffset", 0); binb[o:o+len(K)] = K; a["count"] = int(ok.sum())*3; g["bufferViews"][a["bufferView"]]["byteLength"] = len(K); tris[nd["name"]] += int(ok.sum())
    sys.path.insert(0, HERE); import interior_lantern_glass; interior_lantern_glass.mark(g, binb)
    binb = bytes(binb)
    for im in g.get("images", []): im.pop("bufferView", 0); im["uri"] = up+("hp_house_kit/hp_house_kit_normal.png" if "normal" in im["name"] else "hp_village_kit/hp_village_kit_albedo.png"); im["mimeType"] = "image/png"
    end = max(v.get("byteOffset", 0)+v["byteLength"] for a in g["accessors"] for v in [g["bufferViews"][a["bufferView"]]]); used = {a["bufferView"] for a in g["accessors"]}
    if all(k < len(used) for k in used): g["bufferViews"] = g["bufferViews"][:len(used)]; end += -end % 4; binb = binb[:end]; g["buffers"][0]["byteLength"] = end
    j = json.dumps(g, separators=(",", ":")).encode(); j += b" "*(-len(j) % 4); open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(j)+len(binb))+struct.pack("<I4s", len(j), b"JSON")+j+struct.pack("<I4s", len(binb), b"BIN\0")+binb)
    return tris
def gentle_ramp(rm, p0, p1, w):
    """Wren cammina fino a 45 gradi: una scala piu' ripida riceve in interiors.json un piano invisibile a 44 gradi, stessa cima e piede piu' lontano."""
    run = Vector((p0.x-p1.x, p0.y-p1.y)); rise = p1.z-p0.z
    if math.degrees(math.atan2(rise, run.length)) <= 45.5: return
    run = run.normalized()*rise/math.tan(math.radians(44.)); foot = (p1.x+run.x, p1.y+run.y, p0.z)
    rm.info.setdefault('ramps', []).append([*([round(q, 3) for q in (p.x, p.z, -p.y)] for p in (Vector(foot), p1)), round(w, 3)])
def flights(rm):
    """Annota in interiors.json le rampe della stanza, [piede, cima, larghezza], per tools/godot/stairs_check.gd.
    Con SOLO_SCALE=1 il generatore aggiorna soltanto questo elenco, senza rifare i modelli."""
    rm.info['stairs'] = [[*([round(p[0], 3), round(p[2], 3), round(-p[1], 3)] for p in rm.info[key][:2]), round(rm.info[key][2], 3)] for key in ('ramp', 'stair') if key in rm.info]
def main():
    global C, MATS
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS = materials(); g = bpy.data.materials.new("M_HP_InteriorGlow"); g.use_nodes = True; bs = g.node_tree.nodes["Principled BSDF"]; vc = g.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"; g.node_tree.links.new(vc.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.; MATS.append(g); g = g.copy(); g.name = 'M_HP_InteriorWindow'; MATS.append(g); C = LodCfg(0); C.stone_n, C.log_n = 14, 12; sc = bpy.context.scene; small = tempfile.mkdtemp()
    from PIL import Image as PI
    for im in list(bpy.data.images):                                                              # segnaposto: patch() punta poi agli atlanti condivisi
        if im.filepath: p = f"{small}/{os.path.basename(im.filepath)}"; PI.new("RGB", (4, 4), (128, 128, 255)).save(p); im.filepath = p; im.reload()
    def export(objs, path, clean=True):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False); t = patch(path)
        for o in objs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        return t
    rd = lambda f, d: json.load(open(f"{OUT}/{f}")) if os.path.exists(f"{OUT}/{f}") else d; data = rd("interiors.json", dict(rooms={})); data['look'] = LOOK; furn = rd("furniture.json", {}); zlib = __import__('zlib')
    for name, fn in ROOMS.items():
        if ONLY and name not in ONLY: continue
        WINDOWS.clear(); rm = fn(random.Random(zlib.crc32(name.encode()))); rm.windows = list(WINDOWS); grow(rm, *(q*w for q, w in zip(SPACE.get(name, (1, 1)), WIDER.get(name, (1, 1))))); [f(rm, random.Random(name+' dopo')) for f in DOPO.get(name, ())]; settle(rm, random.Random(name+"vita")); flights(rm)
        if 'SOLO_OGGETTI' in os.environ: data['rooms'][name]['props'] = reorder(rm, data['rooms'][name]); data['rooms'][name]['small_props'] = rm.info['small_props']; continue
        if 'SOLO_SCALE' in os.environ: data['rooms'][name]['stairs'] = rm.info['stairs']; continue
        rm.g['Ceiling'].s = [(m, max(q, .86)) if m < .5 else (m, q) for m, q in getattr(rm.g['Ceiling'], 's', [])]; occlude(rm, depth=.40); grade(rm); objs = finish(rm, GROUPS, 'SENZA_LUCE' not in os.environ); d = f"{OUT}/{name}"; os.makedirs(d, exist_ok=True); n = export(objs, f"{d}/{name}.glb")
        walk(rm, name); cb = MB(); vs, fs = [], []
        for M, a, b_ in (c_ for i_, c_ in enumerate(rm.col) if i_ not in getattr(rm, 'loose', ())): k = len(vs); vs += [M @ Vector((x, y, z)) for x in (a[0], b_[0]) for y in (a[1], b_[1]) for z in (a[2], b_[2])]; fs += [tuple(k+q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        for key in ('ramp', 'stair'):
            if key in rm.info: p0, p1, w = rm.info.pop(key); p0, p1 = Vector(p0), Vector(p1); gentle_ramp(rm, p0, p1, w); s_ = Vector((-(p1-p0).y, (p1-p0).x, 0)).normalized()*w/2; k = len(vs); dn = Vector((0, 0, -.25)); vs += [p0-s_, p0+s_, p1+s_, p1-s_, p0-s_+dn, p0+s_+dn, p1+s_+dn, p1-s_+dn]; fs += [tuple(k+q for q in f) for f in ((0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
        me = bpy.data.meshes.new("c"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(f"{name}_col-colonly", me); sc.collection.objects.link(o); export([o], f"{d}/{name}_collision.glb")
        data['rooms'][name] = dict(**rm.info, fires=[dict(pos=[round(q.x, 3), round(q.z, 3), round(-q.y, 3)], size=[round(w, 2), round(h, 2)]) for k in GROUPS for q, h, w in getattr(rm.g[k], 'fires', [])], exits=[{**e, 'at': [round(q, 2) for q in e['at']]} for e in rm.exits], lights=rm.lights, windows=[dict(pos=[round(q, 3) for q in ((W @ Vector((0, 0, h/2))).x, (W @ Vector((0, 0, h/2))).z, -(W @ Vector((0, 0, h/2))).y)], dir=[round(q, 3) for q in ((W.to_3x3() @ Vector((0, -1, 0))).x, (W.to_3x3() @ Vector((0, -1, 0))).z, -(W.to_3x3() @ Vector((0, -1, 0))).y)], size=[round(w, 2), round(h, 2)]) for W, w, h in rm.windows], triangles=n, total=sum(n.values()), props=rm.prop_data, probes=rm.probe) if 'SENZA_LUCE' not in os.environ else dict(**rm.info); print("STANZA", name, sum(n.values()), round(time.time()-T0, 1), flush=True)
    if not ONLY or 'furniture' in ONLY:
        os.makedirs(f"{OUT}/furniture", exist_ok=True); LIVE_FIRE[0] = False
        for name, fn in FURNITURE.items(): rm = Room(name); rm.g['Base'] = fn(random.Random(zlib.crc32(name.encode()))); occlude(rm, .5); o = finish(rm, ('Base',), False)[0]; o.name = name; bpy.context.view_layer.update(); furn[name] = dict(size=[round(q, 2) for q in (o.dimensions.x, o.dimensions.z, o.dimensions.y)]); furn[name]['triangles'] = sum(export([o], f"{OUT}/furniture/{name}.glb").values())
        print("ARREDI", len(FURNITURE), sum(f['triangles'] for f in furn.values()))
    made = write_props(export); mine = {k: v for k, v in data['rooms'].items() if not ONLY or k in ONLY}
    with open(f"{tempfile.gettempdir()}/hp_interiors.lock", "w") as lock:                          # piu' stanze possono essere costruite insieme
        fcntl.flock(lock, fcntl.LOCK_EX); data = rd("interiors.json", dict(rooms={})); data['look'] = LOOK; data['rooms'].update(mine); lib = rd("props.json", {}); lib.update(made)
        for f, d in (("interiors.json", data), ("furniture.json", furn), ("props.json", lib)): json.dump(d, open(f"{OUT}/{f}.{os.getpid()}", "w"), indent=None if f == "interiors.json" else 1, sort_keys=True); os.replace(f"{OUT}/{f}.{os.getpid()}", f"{OUT}/{f}")
        swept = [n for n in ROOMS if (not ONLY or n in ONLY) and not {'SOLO_OGGETTI', 'SOLO_SCALE'} & set(os.environ)]
        if swept: __import__('subprocess').run([sys.executable, os.path.join(os.path.dirname(HERE), 'art', 'interior_sweep.py'), OUT, OUT, *swept], check=True)      # pavimenti e porte liberi
main()
