"""Mobili, contenitori e zaini delle Pianure (tavole concept 126 e 127), in Blender, zero crediti (D-055).
Uso: python hollow_plains_outdoor_furniture.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Solo i pezzi che mancano nel mondo aperto (sgabello semplice, sacchi e mucchio di zaini esistono gia').
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in outdoor_furniture_stats.json.
(hollow_plains_furniture.py e' un altro file, quello degli arredi d'interno: non si tocca.)"""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

WICK = K["WICK"]
HONEY = (1.0, 1.0, .78)          # legno chiaro dorato della tavola 126
HONEY_D = (.93, .82, .60)
AMBER = (1.0, .86, .54)          # legno dei bauli, tavola 127
CU = (.72, .27, .11)             # rame e ferri ramati
CU_L = (.86, .40, .17)
TERRAC = (.76, .34, .15)
OCRA = (.62, .42, .18)
CUOIO = (.52, .20, .09)
CUOIO_D = (.34, .13, .06)
LINO = (.98, .86, .62)
CANAPA = (.70, .54, .30)
RUGGINE = (.62, .20, .08)
BIANCO = (1.0, .96, .84)


# ---------- primitive
def tingi(mb, start, t):
    """Moltiplica la tinta dei vertici aggiunti da `start` in poi (massimo 1)."""
    for i in range(start, len(mb.c)):
        mb.c[i] = tuple(min(1.0, c * k) for c, k in zip(mb.c[i], t))


def asse(mb, R, c, size, t=HONEY, long=0, rot=None, bev=.012):
    n = len(mb.c)
    plank(mb, random.Random(R.random()), c, size, rot, long, bev=bev)
    tingi(mb, n, t)


def palo(mb, R, a, b, r0, r1=None, t=HONEY, wob=.05):
    n = len(mb.c)
    log(mb, random.Random(R.random()), a, b, r0, r1 or r0 * .92, wob=wob, seg=(4, 2, 1)[LOD])
    tingi(mb, n, t)


def blocco(mb, c, size, t, region=None, rot=None):
    """Parallelepipedo a tinta unita (ferramenta, fibbie, cuoio)."""
    region = region or PLASTER
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix())
    h = [s / 2 for s in size]
    P = [M @ Vector((x * h[0], y * h[1], z * h[2])) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k, f in enumerate(((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))):
        s = (.75, 1.1, .95, .82, .9, .85)[k]
        mb.add([P[i] for i in f], [(0, 1, 2, 3)], [uv(region, u, v) for u, v in ((.2, .2), (.5, .2), (.5, .5), (.2, .5))],
               [tuple(min(1, c_ * s) for c_ in t)] * 4, smooth=False)


def tubo(mb, pts, r, t, region=None, lati=(6, 4, 3), chiuso=False, r1=None):
    """Tubo continuo lungo una spezzata: corde, manici, anelli, vimini."""
    region = region or WICK
    n = lati[LOD]
    pts = [Vector(p) for p in pts]
    if chiuso:
        pts = pts + [pts[0]]
    vs, cs, us = [], [], []
    for k, p in enumerate(pts):
        d = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
        if chiuso and k in (0, len(pts) - 1):
            d = pts[1] - pts[-2]
        d.normalize()
        s = d.orthogonal() if not vs else (prev - d * prev.dot(d))
        s.normalize()
        prev = s
        q = d.cross(s)
        rr = r if r1 is None else lerp(r, r1, k / (len(pts) - 1))
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append(p + (s * math.cos(a) + q * math.sin(a)) * rr)
            us.append(uv(region, (k * .13) % 1, .2 + .6 * i / n))
            shade = .78 + .30 * max(0, (s * math.cos(a) + q * math.sin(a)).z)
            cs.append(tuple(min(1, c * shade) for c in t))
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
          for k in range(len(pts) - 1) for i in range(n)]
    mb.add(vs, fs, us, cs)


def cerchio(c, r, asse_="z", n=14, a0=0.0, a1=6.2832):
    c = Vector(c)
    out = []
    for i in range(n + 1):
        a = lerp(a0, a1, i / n)
        x, y = r * math.cos(a), r * math.sin(a)
        out.append(c + Vector({"z": (x, y, 0), "y": (x, 0, y), "x": (0, x, y)}[asse_]))
    return out


def corda(mb, pts, r=.016, chiuso=False, t=CANAPA):
    tubo(mb, pts, r, t, chiuso=chiuso)


def anello(mb, c, r, asse_="y", sp=.012, t=CU):
    tubo(mb, cerchio(c, r, asse_, (16, 10, 6)[LOD])[:-1], sp, t, IRON if t == (1, 1, 1) else PLASTER, chiuso=True)


def borchia(mb, c, r=.016, n=(0, -1, 0), t=CU_L):
    if LOD == 2:
        return
    n = Vector(n).normalized()
    s = n.orthogonal().normalized()
    q = n.cross(s)
    c = Vector(c)
    k = 6
    vs = [c + (s * math.cos(i * 6.283 / k) + q * math.sin(i * 6.283 / k)) * r for i in range(k)] + [c + n * r * .7]
    mb.add(vs, [(i, (i + 1) % k, k) for i in range(k)], [uv(PLASTER, .3, .3)] * (k + 1),
           [tuple(x * .85 for x in t)] * k + [t])


def prisma(mb, R, poly, asse_, a, b, t=HONEY):
    """Tavola sagomata: poligono nel piano perpendicolare ad `asse_`, estruso da a a b."""
    def P(u, v, w):
        return Vector({"x": (w, u, v), "y": (u, w, v), "z": (u, v, w)}[asse_])
    reg = R.choice(WOODS)
    tint = R.uniform(.86, 1.0)
    col = tuple(min(1, c * tint) for c in t)
    us_ = [p[0] for p in poly]
    vs_ = [p[1] for p in poly]
    du, dv = max(us_) - min(us_) or 1, max(vs_) - min(vs_) or 1

    def T(u, v):
        return uv(reg, (v - min(vs_)) / dv, .08 + .84 * (u - min(us_)) / du)
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    if area < 0:
        poly = poly[::-1]
    tris = tessellate_polygon([[Vector((u, v, 0)) for u, v in poly]])
    ctr_w = (a + b) / 2
    for w, verso in ((a, -1 if a < b else 1), (b, 1 if a < b else -1)):
        vs = [P(u, v, w) for u, v in poly]
        fs = []
        nrm = P(0, 0, 1) * verso
        for tri in tris:
            f = list(tri)
            if (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]]).dot(nrm) < 0:
                f.reverse()
            fs.append(tuple(f))
        mb.add(vs, fs, [T(u, v) for u, v in poly], [col] * n, smooth=False)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        vs = [P(*p, a), P(*q, a), P(*q, b), P(*p, b)]
        out = P(q[1] - p[1], p[0] - q[0], 0)                           # normale esterna del poligono antiorario
        f = (0, 1, 2, 3)
        if (vs[1] - vs[0]).cross(vs[2] - vs[0]).dot(out) < 0:
            f = (3, 2, 1, 0)
        mb.add(vs, [f], [uv(reg, .1, .2), uv(reg, .5, .2), uv(reg, .5, .35), uv(reg, .1, .35)],
               [tuple(c * .86 for c in col)] * 4, smooth=False)


def morbido(mb, c, s, col, e=3.0, rot=None, region=None):
    """Volume morbido (superellissoide) centrato in c; col = tinta oppure funzione(p locale) -> tinta."""
    region = region or CLOTH
    n, m = ((28, 12), (16, 8), (8, 5))[LOD]
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix())
    vs, us, cs = [], [], []
    for j in range(m + 1):
        ph = math.pi * j / m
        for i in range(n):
            th = 2 * math.pi * i / n
            d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), -math.cos(ph)))
            k = sum(abs(q) ** e for q in d) ** (-1 / e)
            p = Vector((d.x * k * s[0] / 2, d.y * k * s[1] / 2, d.z * k * s[2] / 2))
            p *= 1 + .025 * n3(p, 9.0, 2.0)
            vs.append(M @ p)
            us.append(uv(region, .2 + .6 * (p.x / s[0] + .5), .2 + .6 * (p.y / s[1] + .5)))
            base = col(p) if callable(col) else col
            shade = .80 + .22 * min(1, max(0, p.z / s[2] + .7))
            cs.append(tuple(min(1, q * shade) for q in base))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
          for j in range(m) for i in range(n)]
    mb.add(vs, fs, us, cs)


def cuscino(mb, c, s, base, riga, fasce, e=4.0, tondo=False):
    """Cuscino rigato: sezioni in X infittite sui bordi delle fasce, cosi' le righe restano nette."""
    hx, hy, hz = (v / 2 for v in s)
    nx, m = ((22, 20), (12, 12), (6, 8))[LOD]
    xs = [hx * math.sin(math.pi / 2 * (2 * i / nx - 1)) for i in range(nx + 1)]
    for a, b in fasce:
        xs += [a - .004, a, b, b + .004]
    xs = sorted(x for x in xs if -hx <= x <= hx)
    C_ = Vector(c)
    vs, us, cs = [], [], []
    for x in xs:
        k = max(.30, max(0.0, 1 - abs(x / hx) ** e) ** (1 / e))
        for i in range(m):
            t = 2 * math.pi * i / m
            ct, st = math.cos(t), math.sin(t)
            plan = max(.10, math.sqrt(max(0.0, 1 - (x / hx) ** 2))) if tondo else .9 + .1 * k
            y = hy * math.copysign(abs(ct) ** (2 / e), ct) * plan
            z = hz * math.copysign(abs(st) ** (2 / e), st) * k
            z += .006 * n3(Vector((x, y, 0)), 9.0, 2.0)
            vs.append(C_ + Vector((x, y, z)))
            us.append(uv(CLOTH, .2 + .6 * (x / s[0] + .5), .2 + .6 * (y / s[1] + .5)))
            col = riga if any(a <= x <= b for a, b in fasce) else base
            shade = .82 + .20 * min(1, max(0, z / s[2] + .7))
            cs.append(tuple(min(1, q * shade) for q in col))
    fs = [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m)
          for j in range(len(xs) - 1) for i in range(m)]
    mb.add(vs, fs, us, cs)
    n_ = len(vs)
    mb.add(vs[:m], [tuple(range(m))], us[:m], cs[:m])
    mb.add(vs[n_ - m:], [tuple(range(m - 1, -1, -1))], us[n_ - m:], cs[n_ - m:])


def coperta(mb, x0, x1, y0, y1, z, base, riga=None, fasce=(), lembo=.0, onda=.012, seme=1.0):
    """Coperta stesa: griglia con pieghe, righe lungo X e lembo che ricade davanti (-Y)."""
    nx, ny = ((24, 12), (14, 7), (6, 3))[LOD]
    xs = [lerp(x0, x1, i / nx) for i in range(nx + 1)]
    for a, b in fasce:
        xs += [a, b, a - .004, b + .004]
    xs = sorted(x for x in xs if x0 <= x <= x1)
    ys = [y0 - .004] * (lembo > 0) + [lerp(y0, y1, j / ny) for j in range(ny + 1)]
    vs, us, cs = [], [], []
    for j, y in enumerate(ys):
        for x in xs:
            giu = lembo > 0 and j == 0
            p = Vector((x, y - (.012 if giu else 0), z - (lembo if giu else 0) + onda * n3(Vector((x, y, 0)), 6.0, seme)))
            vs.append(p)
            us.append(uv(CLOTH, (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)))
            col = riga if riga and any(a <= x <= b for a, b in fasce) else base
            shade = .90 + .18 * n3(Vector((x, y, 0)), 4.0, seme + 3)
            cs.append(tuple(min(1, c * shade) for c in col))
    w = len(xs)
    mb.add(vs, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
                for j in range(len(ys) - 1) for i in range(w - 1)], us, cs)


def toppa(mb, c, u, v, t=CANAPA):
    """Toppa cucita: rettangolo di stoffa con punti scuri; u e v sono i mezzi lati."""
    c, u, v = Vector(c), Vector(u), Vector(v)
    pts = [c - u - v, c + u - v, c + u + v, c - u + v]
    mb.add(pts, [(0, 1, 2, 3)], [uv(CLOTH, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], [t] * 4, smooth=False)
    if LOD:
        return
    nrm = u.cross(v).normalized() * .004
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dentro = (c - (a + b) / 2).normalized() * min(.016, .28 * min(u.length, v.length))
        for k in range(1, 5):
            p = a.lerp(b, k / 5) + nrm
            tubo(mb, [p - dentro, p + dentro], .004, (.18, .08, .04), lati=(3, 3, 3))


def erba(mb, R, rx, ry, count, h=(.07, .18)):
    """Pochi ciuffi bassi attorno al piede del mobile."""
    for i in range(count):
        a = 2 * math.pi * (i + .5) / count + R.uniform(-.3, .3)
        grass_clump(mb, R, rx * math.cos(a), ry * math.sin(a), 9, R.uniform(*h), spread=.05, ears=False)


# ---------- tavola 126
def long_table(mb, R):
    for k in range(4):
        asse(mb, R, (R.uniform(-.015, .015), -.315 + .21 * k, .775 + R.uniform(-.004, .004)),
             (2.55 + R.uniform(-.05, .05), .205, .085), bev=.022)
    for x in (-.90, .90):
        for y in (-.33, .33):                                        # zoccoli di pietra
            stone(mb, R, (x, y, .065), (.27, .25, .15), tint=CHALK, n=(6, 4, 2))
            blocco(mb, (x, y * .93, .14), (.20, .06, .03), CU)
        asse(mb, R, (x, 0, .17), (.18, .80, .10), HONEY_D, long=1, bev=.025)
        sag = [(-.27, .20), (.27, .20), (.19, .30), (.12, .40), (.13, .52), (.20, .62), (.30, .68), (-.30, .68),
               (-.20, .62), (-.13, .52), (-.12, .40), (-.19, .30)]
        prisma(mb, R, sag, "x", x - .065, x + .065, HONEY_D)
        asse(mb, R, (x, 0, .705), (.15, .76, .07), HONEY_D, long=1, bev=.02)
        for y in (-.22, .22):
            blocco(mb, (x, y, .215), (.17, .075, .05), CU)
            borchia(mb, (x + math.copysign(.092, x), y, .215), n=(x, 0, 0))
    asse(mb, R, (0, 0, .34), (2.12, .075, .13), HONEY_D, bev=.018)
    for x in (-1.02, -.5, .5, 1.02):
        palo(mb, R, (x, -.10, .34), (x, .10, .34), .027)
    erba(mb, R, 1.15, .50, 7)


def settle_bench(mb, R):
    w = .80
    for s in (-1, 1):
        fianco = [(-.30, 0), (-.20, 0), (-.17, .14), (.12, .14), (.16, 0), (.28, 0), (.28, 1.38), (.17, 1.40),
                  (.13, .92), (.05, .72), (-.02, .66), (-.31, .66), (-.31, .57), (-.27, .55), (-.27, .12), (-.30, .12)]
        prisma(mb, R, fianco, "x", s * (w - .045), s * (w + .045), HONEY_D if s < 0 else HONEY)
        asse(mb, R, (s * w, -.09, .665), (.12, .48, .06), long=1, bev=.022)          # bracciolo
        for y, z in ((-.25, .07), (.22, .07), (-.25, .44), (.22, .50)):
            blocco(mb, (s * (w + .048), y, z), (.016, .09, .09), CU)
            borchia(mb, (s * (w + .058), y, z), n=(s, 0, 0))
        anello_ = [(s * (w + .048), -.13 + .055 * math.cos(a), .56 + .022 * math.sin(a))
                   for a in [i * .524 for i in range(12)]]
        tubo(mb, anello_, .014, (.20, .10, .05), PLASTER, chiuso=True)               # presa intagliata
    for k in range(9):                                                               # schienale a doghe
        x = -.66 + k * .165
        asse(mb, R, (x, .225, .84), (.158, .045, .90), long=2, bev=.014)
    arco = [(-.76, 1.22), (.76, 1.22), (.76, 1.32), (.48, 1.34), (.28, 1.42), (0, 1.45), (-.28, 1.42),
            (-.48, 1.34), (-.76, 1.32)]
    prisma(mb, R, arco, "y", .19, .27)
    asse(mb, R, (0, -.04, .40), (1.56, .52, .065), bev=.02)
    asse(mb, R, (0, -.275, .34), (1.54, .055, .10), HONEY_D, bev=.015)
    cuscino(mb, (.02, -.06, .485), (1.48, .48, .12), LINO, RUGGINE, ((-.52, -.44), (-.40, -.36), (.36, .40), (.44, .52)), 6.0)
    morbido(mb, (-.56, .09, .66), (.32, .14, .27), RUGGINE, 3.2, Matrix.Rotation(-.28, 4, 'X') @ Matrix.Rotation(.2, 4, 'Y'))
    toppa(mb, (.56, .199, 1.08), (.075, 0, .008), (-.008, 0, .09))
    erba(mb, R, .86, .36, 6)


def cradle(mb, R):
    def fondo(x):
        return .17 + .20 * (abs(x) / .50) ** 2.6

    n = (8, 5, 3)[LOD]
    for side in (-1, 1):                                            # fiancate a fasciame curvo
        for k in range(3):
            y = side * (.19 + .028 * k)
            su = [(lerp(-.50, .50, i / n), fondo(lerp(-.50, .50, i / n)) + .082 * (k + 1)) for i in range(n + 1)]
            giu = [(x, z - .074) for x, z in su]
            prisma(mb, R, giu + su[::-1], "y", y - .019, y + .019, HONEY)
        for x in (-.33, .33):
            tubo(mb, [(x, side * .185, fondo(x) - .005), (x, side * .235, fondo(x) + .09), (x, side * .27, fondo(x) + .25)],
                 .016, CU, PLASTER)
            borchia(mb, (x, side * .275, fondo(x) + .22), n=(0, side, 0))
        corda(mb, [(lerp(-.33, .33, i / 8), side * .27, fondo(.33) + .15 - .07 * math.sin(math.pi * i / 8))
                   for i in range(9)], .014)
    anello(mb, (0, -.285, .28), .045, "y")
    for i in range(n):
        x = -.46 + .92 * (i + .5) / n
        asse(mb, R, (x, 0, fondo(x) + .02), (.92 / n + .01, .40, .035), HONEY_D, long=1)
    for s, alto in ((-1, .60), (1, .72)):                          # testate sagomate
        testa = [(-.22, fondo(.50)), (.22, fondo(.50)), (.30, alto - .10), (.27, alto - .04), (.14, alto - .03),
                 (.08, alto + .04), (-.08, alto + .04), (-.14, alto - .03), (-.27, alto - .04), (-.30, alto - .10)]
        prisma(mb, R, testa, "x", s * .485, s * .545, HONEY)
        anello(mb, (s * .55, 0, alto - .04), .030, "x", .010, (.20, .10, .05))
    for x in (-.30, .30):                                           # arcucci
        arco = [(y, .005 + .34 * y * y) for y in [lerp(-.45, .45, i / n) for i in range(n + 1)]]
        prisma(mb, R, arco + [(y, z + .065) for y, z in arco[::-1]], "x", x - .035, x + .035, HONEY_D)
        asse(mb, R, (x, 0, (.05 + fondo(x)) / 2), (.07, .26, fondo(x) - .04), HONEY_D, long=1)
    morbido(mb, (0, 0, .36), (.90, .38, .14), LINO, 4.0)
    coperta(mb, -.36, .24, -.195, .195, .455, RUGGINE, LINO, ((.11, .14), (.17, .21)), onda=.012)
    morbido(mb, (.35, 0, .46), (.22, .32, .12), BIANCO, 3.0)
    erba(mb, R, .62, .45, 6, (.06, .13))


def low_bed(mb, R):
    X, Y = 1.05, .76
    for x in (-X + .08, X - .08):
        for y in (-Y + .08, Y - .08):
            asse(mb, R, (x, y, .065), (.17, .17, .15), HONEY_D, long=2, bev=.025)
    for y in (-Y + .045, Y - .045):
        asse(mb, R, (0, y, .19), (2 * X + .04, .11, .12), (.92, .76, .55), bev=.022)
    for x in (-X + .045, X - .045):
        asse(mb, R, (x, 0, .19), (.11, 2 * Y - .1, .12), (.92, .76, .55), long=1, bev=.022)

    def pannello(c0, c1, fuori, cerniere=False):
        """Sponda fra due punti: telaio, doghe e ferramenta."""
        a, b = Vector((*c0, 0)), Vector((*c1, 0))
        d = b - a
        L = d.length
        d.normalize()
        yaw = Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
        m = a + d * L / 2
        nd = Vector((*fuori, 0))
        for z, hh in ((.30, .08), (.66, .085)):
            asse(mb, R, (m.x, m.y, z), (L, .10, hh), rot=yaw, bev=.02)
        for s in (.045, L - .045):
            p = a + d * s
            asse(mb, R, (p.x, p.y, .47), (.095, .115, .46), long=2, rot=yaw, bev=.02)
            borchia(mb, Vector((p.x, p.y, .66)) + nd * .062, .020, nd)
        n = max(2, int((L - .18) / .115))
        for i in range(n):
            p = a + d * (.09 + (L - .18) * (i + .5) / n)
            asse(mb, R, (p.x, p.y, .48), ((L - .18) / n - .008, .045, .30), HONEY_D, long=2, rot=yaw)
        if cerniere:
            for z in (.34, .58):
                p = a + d * (L - .14) + nd * .062
                blocco(mb, (p.x, p.y, z), (.22, .012, .042), (.45, .16, .08), rot=yaw)
                p2 = a + d * (L - .04) + nd * .066
                palo(mb, R, (p2.x, p2.y, z - .045), (p2.x, p2.y, z + .045), .018, t=CU)
                for q in (.07, .13, .20):
                    pb = a + d * (L - q) + nd * .07
                    borchia(mb, (pb.x, pb.y, z), .011, nd)

    pannello((-X, Y - .045), (0, Y - .045), (0, 1))
    pannello((0, Y - .045), (X, Y - .045), (0, 1))
    pannello((-X + .045, -Y + .09), (-X + .045, Y - .09), (-1, 0))
    pannello((X - .045, -Y + .09), (X - .045, Y - .09), (1, 0), True)
    pannello((-X, -Y + .045), (.36, -Y + .045), (0, -1), True)
    pannello((.57, -Y + .045), (X, -Y + .045), (0, -1), True)
    morbido(mb, (0, 0, .35), (1.96, 1.38, .26), LINO, 8.0)
    coperta(mb, -.42, .94, -.66, .66, .49, (.56, .19, .07), LINO, ((-.34, -.27), (-.21, -.19), (-.13, -.06)), onda=.016)
    coperta(mb, -.55, -.37, -.66, .66, .505, LINO, RUGGINE, ((-.50, -.47), (-.43, -.41)), onda=.014, seme=5)
    morbido(mb, (-.70, .12, .545), (.40, .72, .17), BIANCO, 3.0, Matrix.Rotation(.10, 4, 'Z'))
    toppa(mb, (-.66, -.05, .632), (.055, .006, 0), (-.006, .05, 0), (.85, .66, .42))
    for y in (-.20,):                                               # chiusura con anello sul fianco sinistro
        blocco(mb, (-X - .02, y, .52), (.015, .22, .055), CU)
        anello(mb, (-X - .035, y + .06, .47), .055, "x", .014)
    for x, y in ((-X + .045, Y - .09), (-X + .045, -Y + .09)):
        for z in (.60, .625):
            corda(mb, cerchio((x, y, z), .082, "z", 10)[:-1], .013, True)
    toppa(mb, (-.18, -Y - .017, .185), (.07, 0, .004), (-.003, 0, .045))
    erba(mb, R, 1.17, .86, 9)


def gambe_sgabello(mb, R, cx, cy, hx, hy, h, fascia=True):
    """Quattro gambe divaricate con traverse e ghiere di rame."""
    pie, cime = [], []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a = Vector((cx + sx * hx * 1.18, cy + sy * hy * 1.18, -.02))
        b = Vector((cx + sx * hx * .82, cy + sy * hy * .82, h))
        palo(mb, R, a, b, .042, .034, HONEY_D)
        pie.append(a)
        cime.append(b)
        if fascia:
            tubo(mb, [a.lerp(b, .20), a.lerp(b, .31)], .046, CU, PLASTER, (10, 6, 4))
    for i in range(4):
        z = .30 if i % 2 else .36
        a, b = pie[i].lerp(cime[i], z), pie[(i + 1) % 4].lerp(cime[(i + 1) % 4], z)
        palo(mb, R, a, b, .022, t=HONEY)


def cushion_stool(mb, R):
    gambe_sgabello(mb, R, 0, 0, .14, .14, .43)
    lathe(mb, (0, 0, .41), [(.02, 0), (.215, .005), (.23, .035), (.215, .065), (.02, .066)], R.choice(WOODS), HONEY,
          seg=(22, 14, 8))
    cuscino(mb, (0, 0, .50), (.46, .46, .11), LINO, (.80, .36, .12), ((-.11, -.05), (.05, .08), (.10, .13)), 3.0, True)
    corda(mb, cerchio((0, 0, .47), .232, "z", (20, 12, 8)[LOD])[:-1], .014, True)
    for a in (-2.3, -.2, 1.7):
        toppa(mb, (.236 * math.cos(a), .236 * math.sin(a), .455), (-.035 * math.sin(a), .035 * math.cos(a), 0),
              (0, 0, .025), RUGGINE)
    erba(mb, R, .26, .26, 4, (.05, .11))


def cushion_bench(mb, R):
    gambe_sgabello(mb, R, 0, 0, .34, .13, .41)
    asse(mb, R, (0, 0, .415), (.94, .42, .07), bev=.025)
    cuscino(mb, (-.02, 0, .485), (.90, .40, .10), LINO, (.80, .36, .12),
            ((-.24, -.17), (-.13, -.10), (.14, .17), (.21, .28)))
    morbido(mb, (.385, 0, .492), (.16, .42, .105), RUGGINE, 4.0)
    for k, r in enumerate((.115, .095)):                                   # rotolo di corda sulla traversa
        corda(mb, cerchio((.10, -.03, .17 + .025 * k), r, "z", (16, 10, 8)[LOD])[:-1], .018, True)
    erba(mb, R, .50, .28, 5, (.05, .12))


# ---------- tavola 127
def chest_roped(mb, R):
    X, Y = .50, .32
    for k in range(4):                                             # casse a fasciame
        z = .14 + .112 * k
        for y in (-Y, Y):
            asse(mb, R, (0, y, z), (2 * X - .04, .045, .108), AMBER if k % 2 else (.92, .74, .46))
        for x in (-X, X):
            asse(mb, R, (x, 0, z), (.045, 2 * Y - .04, .108), AMBER if k % 2 else (.92, .74, .46), long=1)
    blocco(mb, (0, 0, .30), (2 * X - .08, 2 * Y - .08, .40), (.22, .12, .06))
    for x in (-X, -.24, .24, X):
        for y in (-Y - .025, Y + .025):
            asse(mb, R, (x, y, .31), (.085, .04, .50), AMBER, long=2)
            for z in (.11, .47):
                blocco(mb, (x, y + math.copysign(.022, y), z), (.085, .012, .085), CU)
                borchia(mb, (x, y + math.copysign(.03, y), z), n=(0, y, 0))
    for x in (-X + .02, X - .02):                                  # piedi a cuneo
        for y in (-Y, Y):
            s = math.copysign(1, x)
            prisma(mb, R, [(x + s * .075, 0), (x - s * .10, 0), (x - s * .10, .07), (x + s * .01, .17), (x + s * .075, .12)],
                   "y", y - .055, y + .055, (.90, .68, .40))
            borchia(mb, (x, y + math.copysign(.056, y), .06), .018, (0, y, 0))
    for y in (-.26, -.13, 0, .13, .26):                            # coperchio
        asse(mb, R, (0, y, .60), (2 * X + .08, .127, .065))
    for y in (-Y - .03, Y + .03):
        asse(mb, R, (0, y, .575), (2 * X + .10, .055, .09), AMBER, bev=.018)
    for x in (-X - .03, X + .03):
        asse(mb, R, (x, 0, .575), (.055, 2 * Y + .05, .09), AMBER, long=1, bev=.018)
    for x in (-.27, .27):
        asse(mb, R, (x, 0, .648), (.085, 2 * Y + .10, .035), (1.0, .74, .42), long=1)
    for x in (-X - .03, X + .03):
        for y in (-Y - .03, Y + .03):                              # cantonali chiari
            blocco(mb, (x, y, .645), (.095, .095, .055), (.90, .84, .72))
            borchia(mb, (x, y, .674), .022, (0, 0, 1), (.80, .72, .60))
    for y in (-.07, .09):
        blocco(mb, (0 if y < 0 else 0, y, .640), (.09, .06, .014), CU)
    corda(mb, [(0, -.11, .645), (0, -.08, .70), (0, -.02, .735), (0, .06, .735), (0, .11, .70), (0, .13, .645)], .019)
    for z in (.30, .335):                                          # fune tutt'attorno
        giro = [(-X - .055, -Y - .055, z), (-.24, -Y - .062, z - .008), (0, -Y - .055, z - .03), (.24, -Y - .062, z - .008),
                (X + .055, -Y - .055, z), (X + .055, Y + .055, z), (-X - .055, Y + .055, z)]
        corda(mb, giro, .015, True)
    blocco(mb, (0, -Y - .066, .575), (.125, .016, .12), CU)
    blocco(mb, (0, -Y - .03, .64), (.125, .09, .016), CU)
    for x in (-.035, .035):
        borchia(mb, (x, -Y - .076, .60))
    anello(mb, (0, -Y - .085, .49), .058, "y", .015)
    corda(mb, [(0, -Y - .09, .45), (.018, -Y - .085, .38), (-.012, -Y - .08, .31), (0, -Y - .082, .25)], .019)
    morbido(mb, (0, -Y - .083, .36), (.085, .055, .07), CANAPA, 2.2, region=WICK)
    for x in (-.035, -.012, .012, .035):
        tubo(mb, [(x * .3, -Y - .083, .25), (x, -Y - .083, .13)], .012, CANAPA)
    blocco(mb, (-.13, -Y - .03, .20), (.09, .012, .13), (.62, .28, .12), rot=Matrix.Rotation(.2, 4, 'Y'))
    erba(mb, R, .66, .46, 6, (.06, .14))


def chest_domed(mb, R):
    X, Y, H = .40, .25, .30
    for k in range(3):
        z = .075 + .092 * k
        for y in (-Y, Y):
            asse(mb, R, (0, y, z), (2 * X, .04, .089), (1.0, .90, .56))
        for x in (-X, X):
            asse(mb, R, (x, 0, z), (.04, 2 * Y - .03, .089), (.96, .78, .48), long=1)
    blocco(mb, (0, 0, .17), (2 * X - .05, 2 * Y - .05, .26), (.22, .12, .06))
    for x in (-X, X):
        for y in (-Y, Y):
            asse(mb, R, (x, y, .17), (.07, .07, .34), AMBER, long=2, bev=.015)
    for y in (-Y - .012, Y + .012):
        asse(mb, R, (0, y, H + .012), (2 * X + .05, .035, .05), AMBER)

    def volta(a, extra=0.0):
        return (-(Y + .02 + extra) * math.cos(a), H + .035 + (.19 + extra) * math.sin(a))

    n = 9
    for i in range(n):
        a = math.pi * (i + .5) / n
        y, z = volta(a)
        dy, dz = volta(a + .05)[0] - y, volta(a + .05)[1] - z
        asse(mb, R, (0, y, z), (2 * X + .02, math.pi * .23 / n * 1.1, .035), (1.0, .76, .42) if i % 2 else (.92, .66, .36),
             rot=Matrix.Rotation(math.atan2(dz, dy), 4, 'X'), bev=.008)
    for x in (-X - .005, X + .005):                                # testate a lunetta
        profilo = [volta(math.pi * i / 10, -.012) for i in range(11)]
        prisma(mb, R, profilo, "x", x - .018, x + .018, (.96, .78, .48))
    for x in (-.21, .21):                                          # reggette di rame sopra la volta
        fuori = [volta(math.pi * i / 12, .036) for i in range(13)]
        dentro = [volta(math.pi * i / 12, .012) for i in range(13)]
        for i in range(12):
            prisma(mb, R, [dentro[i], fuori[i], fuori[i + 1], dentro[i + 1]], "x", x - .032, x + .032, (.66, .22, .09))
            if i % 2:
                borchia(mb, (x, *volta(math.pi * i / 12, .04)), .013, (0, fuori[i][0], fuori[i][1] - H))
        for y in (-Y - .025, Y + .025):
            blocco(mb, (x, y, .18), (.064, .014, .30), CU)
            for z in (.07, .18, .29):
                borchia(mb, (x, y + math.copysign(.01, y), z), .013, (0, y, 0))
    blocco(mb, (0, -Y - .045, .325), (.11, .016, .075), CU)
    blocco(mb, (0, -Y - .032, .245), (.085, .016, .065), CU)
    anello(mb, (0, -Y - .058, .255), .035, "y", .010)
    for s in (-1, 1):                                              # maniglie di fune
        for y in (-.12, .12):
            anello(mb, (s * (X + .045), y, .25), .030, "x", .010)
        corda(mb, [(s * (X + .06 + .035 * math.sin(math.pi * i / 8)), -.12 + .03 * i, .23 - .14 * math.sin(math.pi * i / 8))
                   for i in range(9)], .018)
    telo = [Vector(p) for p in ((X - .15, -Y - .048, .40), (X + .035, -Y - .045, .39), (X + .03, -Y - .042, .29),
                                (X - .05, -Y - .045, .19))]
    mb.add(telo, [(3, 2, 1, 0)], [uv(CLOTH, a, b) for a, b in ((0, 1), (1, 1), (1, .4), (.5, 0))], [LINO] * 4,
           smooth=False)
    erba(mb, R, .54, .37, 5, (.05, .12))


def profilo_r(prof, z):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return lerp(r0, r1, (z - z0) / (z1 - z0))
    return prof[-1][0]


def toppa_tonda(mb, c, prof, ang, z, w, h, t):
    """Toppa che segue la pancia di un vaso."""
    n = 4
    pts = []
    for j in range(n + 1):
        zz = z - h / 2 + h * j / n
        r = profilo_r(prof, zz) + .006
        for i in range(n + 1):
            a = ang + (i / n - .5) * w / r
            pts.append(Vector((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + zz)))
    mb.add(pts, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)
                 for j in range(n) for i in range(n)],
           [uv(CLOTH, (k % (n + 1)) / n, (k // (n + 1)) / n) for k in range(len(pts))], [t] * len(pts))
    if LOD:
        return
    for k in range(1, 6):
        for dz, dang in ((-h / 2, 0), (h / 2, 0), (0, -w / 2), (0, w / 2)):
            u = k / 6 - .5
            zz = z + (dz if dz else u * h)
            a = ang + (dang if dang else u * w) / profilo_r(prof, z)
            for_ = []
            for q in (-.016, .016):
                z2 = zz + (q if dz else 0)
                a2 = a + (q / profilo_r(prof, z2) if not dz else 0)
                r = profilo_r(prof, z2) + .010
                for_.append((c[0] + r * math.cos(a2), c[1] + r * math.sin(a2), c[2] + z2))
            tubo(mb, for_, .004, (.18, .08, .04), lati=(3, 3, 3))


def manico(mb, c, r0, z0, r1, z1, sporto, verso, sp, t):
    """Ansa a C dal collo (r1, z1) alla pancia (r0, z0), dalla parte `verso` (+1 / -1 lungo X)."""
    pts = []
    for i in range(9):
        u = i / 8
        x = lerp(r1, r0, u) + sporto * math.sin(math.pi * u) ** .7
        pts.append((c[0] + verso * x, c[1], c[2] + lerp(z1, z0, u) + .02 * math.sin(math.pi * u)))
    tubo(mb, pts, sp, t, PLASTER, (8, 5, 3))


def copper_jugs(mb, R):
    seg = (24, 14, 8)
    # brocca alta, col tappo di tela
    c = (-.36, 0, 0)
    p = [(.02, 0), (.125, .004), (.13, .03), (.118, .05), (.115, .27), (.09, .32), (.058, .36), (.055, .41), (.07, .43),
         (.02, .44)]
    lathe(mb, c, p, PLASTER, (.80, .30, .11), seg=seg)
    lathe(mb, (c[0], 0, .425), [(.082, 0), (.072, .03), (.06, .06), (.01, .07)], CLOTH, LINO, seg=(14, 9, 6))
    manico(mb, c, .11, .24, .06, .40, .065, -1, .016, CU)
    for z in (.335, .352, .369):
        corda(mb, cerchio((c[0], 0, z), .066 + (.369 - z) * .25, "z", 14)[:-1], .010, True)
    corda(mb, [(c[0] - .05, -.05, .34), (c[0] - .07, -.10, .27), (c[0] - .068, -.125, .19)], .013)
    toppa_tonda(mb, c, p, -1.1, .14, .09, .09, (.62, .22, .09))
    # bricco panciuto col coperchio ad anello
    c = (0, -.04, 0)
    p = [(.02, 0), (.12, .004), (.125, .025), (.165, .07), (.17, .12), (.14, .17), (.085, .205), (.075, .25), (.095, .265),
         (.085, .28), (.06, .31), (.025, .33), (.012, .35)]
    lathe(mb, c, p, PLASTER, (.84, .34, .12), seg=seg)
    anello(mb, (0, -.04, .38), .032, "y", .010)
    for z, r in ((.115, .174), (.245, .080)):
        tubo(mb, cerchio((0, -.04, z), r, "z", (22, 14, 8)[LOD])[:-1], .008, (.55, .18, .07), PLASTER, chiuso=True)
    manico(mb, c, .14, .165, .08, .26, .07, 1, .017, CU)
    blocco(mb, (.155, -.10, .10), (.035, .02, .12), (.45, .15, .07), rot=Matrix.Rotation(-.55, 4, 'Z'))
    for z in (.06, .145):
        borchia(mb, (.163, -.112, z), .012, (.6, -.8, 0))
    # anfora d'ottone con la fascia di rame
    c = (.40, .02, 0)
    p = [(.02, 0), (.085, .004), (.09, .025), (.135, .12), (.14, .20), (.11, .27), (.068, .30), (.066, .36), (.085, .37),
         (.085, .40), (.065, .405), (.055, .385), (.01, .38)]
    lathe(mb, c, p, PLASTER, OCRA, seg=seg)
    lathe(mb, (c[0], c[1], .305), [(.072, 0), (.076, .012), (.074, .045), (.069, .055)], PLASTER, CU, seg=seg)
    manico(mb, c, .125, .235, .075, .365, .07, 1, .018, (.50, .33, .14))
    toppa_tonda(mb, c, p, -1.8, .15, .09, .08, (.55, .38, .18))
    erba(mb, R, .56, .24, 6, (.05, .11))


def jar_rope(mb, R):
    c = (0, 0, 0)
    p = [(.03, 0), (.20, .004), (.225, .04), (.31, .20), (.355, .38), (.34, .52), (.27, .62), (.215, .68), (.21, .72),
         (.255, .755), (.26, .80), (.23, .815), (.19, .80), (.175, .72), (.19, .60)]
    lathe(mb, c, p, PLASTER, TERRAC, seg=(32, 18, 10))
    lathe(mb, (0, 0, .60), [(.01, 0), (.19, .002)], DARK, (.30, .18, .12), seg=(32, 18, 10))
    for z, r in ((.655, .248), (.685, .232), (.712, .228)):
        corda(mb, cerchio((0, 0, z), r, "z", (26, 16, 10)[LOD])[:-1], .018, True)
    a = -1.05
    nodo = Vector((.245 * math.cos(a), .245 * math.sin(a), .68))
    morbido(mb, nodo, (.07, .07, .065), CANAPA, 2.2, region=WICK)
    corda(mb, [nodo, (.31 * math.cos(a), .31 * math.sin(a), .57), (.345 * math.cos(a), .345 * math.sin(a), .45)], .017)
    morbido(mb, (.35 * math.cos(a), .35 * math.sin(a), .43), (.045, .045, .06), CANAPA, 2.2, region=WICK)
    toppa_tonda(mb, c, p, -2.0, .32, .19, .19, (.72, .44, .22))
    erba(mb, R, .34, .34, 6, (.07, .18))


def jar_lidded(mb, R):
    c = (0, 0, 0)
    p = [(.03, 0), (.22, .004), (.245, .04), (.31, .18), (.31, .30), (.275, .43), (.215, .52), (.21, .555), (.245, .575),
         (.245, .605), (.215, .615), (.20, .63), (.17, .665), (.09, .695), (.02, .70)]
    lathe(mb, c, p, PLASTER, (.70, .29, .12), seg=(32, 18, 10))
    for z, r in ((.515, .228), (.542, .220)):
        corda(mb, cerchio((0, 0, z), r, "z", (26, 16, 10)[LOD])[:-1], .016, True)
    corda(mb, [(-.085, 0, .69), (-.095, 0, .75), (-.055, 0, .80), (0, 0, .815), (.055, 0, .80), (.095, 0, .75),
               (.085, 0, .69)], .023)
    for z, r in ((.27, .314), (.30, .312)):
        tubo(mb, cerchio((0, 0, z), r, "z", (30, 18, 10)[LOD])[:-1], .005, (.45, .17, .07), PLASTER, chiuso=True)
    toppa_tonda(mb, c, p, -1.15, .44, .14, .11, (.80, .58, .32))
    erba(mb, R, .32, .32, 5, (.07, .17))


def cesta(mb, R, cx, cy, rz, w, d, h, telo=False):
    """Cesta rettangolare intrecciata, con orlo di vimini e due cinghie di cuoio con fibbia."""
    b0 = len(mb.v)
    n = (36, 24, 12)[LOD]

    def anello_(z, k=1.0, onda=0.0, fase=0):
        s = (.82 + .18 * min(1, max(0, z / h)) ** .6) * k
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            q = (abs(ca) ** 4 + abs(sa) ** 4) ** -.25
            f = 1 + onda * (1 if (i // (2 if LOD == 0 else 1) + fase) % 2 else -1)
            out.append(Vector((ca * q * w / 2 * s * f, sa * q * d / 2 * s * f, z)))
        return out

    righe_ = (11, 7, 3)[LOD]
    passo_ = (h - .03) / righe_
    for k in range(righe_):
        t = (1.0, .92, .52) if k % 3 else (.92, .70, .36)
        tubo(mb, anello_(.02 + passo_ * (k + .5), 1.0, .030, k), passo_ * .56, t, chiuso=True, lati=(5, 4, 3))
    # fodera interna e fondo scuri
    a_, b_ = anello_(.015, .93), anello_(h - .02, .93)
    mb.add(a_ + b_, [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)],
           [uv(WICK, (i % n) / n, .5) for i in range(2 * n)], [(.20, .12, .05)] * n + [(.40, .25, .10)] * n)
    mb.add(a_, [tuple(range(n))], [uv(WICK, .5, .5)] * n, [(.25, .15, .07)] * n, smooth=False)
    tubo(mb, anello_(h, 1.02), .030, (1.0, .96, .58), chiuso=True, lati=(8, 5, 3))
    if LOD == 0:
        for i in range(0, n, 2):                                   # legatura attorno all'orlo
            p = anello_(h, 1.02)[i]
            r = Vector((p.x, p.y, 0)).normalized()
            tubo(mb, [p - r * .031, p + Vector((0, 0, .033)), p + r * .031], .007, (.78, .56, .26), lati=(3, 3, 3))
    for x in (-w * .22, w * .22):                                  # cinghie
        for s in (-1, 1):
            pts = [(x, s * d / 2 * (.82 + .18 * (z / h) ** .6 + .09), z) for z in (.04, h * .3, h * .65, h + .02)]
            for a, b in zip(pts, pts[1:]):
                m = (Vector(a) + Vector(b)) / 2
                dv = Vector(b) - Vector(a)
                blocco(mb, m, (.05, .016, dv.length + .008), CUOIO, rot=Matrix.Rotation(-math.atan2(dv.y, dv.z), 4, 'X'))
            yb = s * d / 2 * 1.08
            for dx, dz, sx, sz in ((0, .035, .07, .014), (0, -.035, .07, .014), (-.031, 0, .014, .07), (.031, 0, .014, .07)):
                blocco(mb, (x + dx, yb + s * .012, h * .5 + dz), (sx, .014, sz), CU_L)
            anello(mb, (x, s * d / 2 * 1.10, .05), .026, "y", .008)
    if telo:
        vs, cs = [], []
        punti = ((.02, .06, h - .12), (.02, -.02, h + .045), (.0, -d / 2 + .02, h + .055), (-.01, -d / 2 - .045, h - .01),
                 (-.02, -d / 2 - .06, h - .16), (-.015, -d / 2 - .062, h - .29))
        for j, (x, y, z) in enumerate(punti):
            for i in range(5):
                u = i / 4 - .5
                vs.append(Vector((x + w * .10 + u * (.20 - .012 * j), y - .012 * math.sin(i * 2.4),
                                  z - (.05 * abs(u - .1) if j == 5 else 0))))
                cs.append(tuple(c * (.86 + .14 * (i % 2)) for c in LINO))
        fs = [(j * 5 + i, j * 5 + i + 1, (j + 1) * 5 + i + 1, (j + 1) * 5 + i) for j in range(5) for i in range(4)]
        us = [uv(CLOTH, (k % 5) / 4, (k // 5) / 5) for k in range(30)]
        mb.add(vs, fs, us, cs)
        mb.add([v - Vector((0, 0, .006)) for v in vs], [f[::-1] for f in fs], us, cs)
    M = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(rz, 4, 'Z')
    for i in range(b0, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def strap_baskets(mb, R):
    cesta(mb, R, -.26, -.10, -.14, .52, .40, .40, True)
    cesta(mb, R, .28, .24, .10, .48, .36, .36)
    erba(mb, R, .62, .46, 7, (.06, .15))


def backpack_roll(mb, R):
    pelle = (.66, .25, .10)
    morbido(mb, (0, 0, .215), (.48, .32, .44), pelle, 3.6, region=PLASTER)
    for s in (-1, 1):                                              # tasche laterali
        morbido(mb, (s * .235, .0, .15), (.11, .22, .24), CUOIO, 3.0, region=PLASTER)
    morbido(mb, (0, -.035, .385), (.50, .32, .15), (.56, .21, .085), 4.0, region=PLASTER)
    morbido(mb, (0, -.175, .30), (.46, .05, .20), (.56, .21, .085), 4.0, region=PLASTER)
    for x in (-.11,):
        blocco(mb, (x, -.207, .21), (.062, .018, .26), CUOIO_D)
        for dx, dz, sx, sz in ((0, .045, .10, .018), (0, -.045, .10, .018), (-.042, 0, .018, .09), (.042, 0, .018, .09)):
            blocco(mb, (x + dx, -.222, .17 + dz), (sx, .016, sz), CU_L)
        blocco(mb, (x, -.232, .17), (.013, .012, .085), CU)
    toppa(mb, (.11, -.206, .295), (.065, 0, -.006), (.006, 0, .06))
    for x in (-.21, .21):
        for z in (.24, .38):
            borchia(mb, (x, -.20, z), .014)
    for s in (-1, 1):                                              # spallacci dietro
        tubo(mb, [(s * .10, .14, .43), (s * .15, .22, .33), (s * .16, .23, .18), (s * .15, .16, .05)], .024, CUOIO_D,
             PLASTER)
    # stuoia arrotolata sopra, con la spirale alle teste
    zr, yr, r = .555, .02, .10
    rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    b0 = len(mb.v)
    lathe(mb, (0, 0, 0), [(.004, -.31), (r * .85, -.305), (r, -.28), (r * .97, -.10), (r, .10), (r * .98, .28),
                          (r * .85, .305), (.004, .31)], CLOTH, (.88, .72, .46), seg=(24, 14, 8))
    M = Matrix.Translation((0, yr, zr)) @ rot
    for i in range(b0, len(mb.v)):
        mb.v[i] = M @ mb.v[i]
    for s in (-1, 1):
        giro = [(s * .314, yr + (.012 + .0042 * i) * math.cos(i * .62), zr + (.012 + .0042 * i) * math.sin(i * .62))
                for i in range(21)]
        tubo(mb, giro, .006, (.34, .22, .10), PLASTER, (4, 3, 3))
    for x in (-.17, .17):
        for dx in (-.012, .012):
            corda(mb, cerchio((x + dx, yr, zr), r + .008, "x", (18, 12, 8)[LOD])[:-1], .012, True)
        tubo(mb, [(x, yr - r - .008, zr), (x, -.17, .45), (x, -.19, .38)], .017, CUOIO_D, PLASTER)
    corda(mb, [(.17, yr - r - .02, zr), (.185, -.175, .40), (.175, -.215, .27), (.18, -.21, .20)], .014)
    morbido(mb, (.175, -.215, .30), (.05, .045, .05), CANAPA, 2.2, region=WICK)
    erba(mb, R, .36, .27, 6, (.05, .12))


def box(w, d, h):
    return [((-w / 2, -d / 2, 0), (w / 2, d / 2, h))]


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "long_table": (long_table, box(2.55, .86, .82), 307),
    "settle_bench": (settle_bench, [((-.86, -.31, 0), (.86, .17, .50)), ((-.86, .17, 0), (.86, .28, 1.45))], 311),
    "cradle": (cradle, box(1.1, .62, .65), 313),
    "low_bed": (low_bed, box(2.12, 1.54, .71), 317),
    "cushion_stool": (cushion_stool, None, 331),
    "cushion_bench": (cushion_bench, box(.95, .44, .54), 337),
    "chest_roped": (chest_roped, box(1.12, .76, .68), 347),
    "chest_domed": (chest_domed, box(.90, .56, .55), 349),
    "copper_jugs": (copper_jugs, None, 353),
    "jar_rope": (jar_rope, box(.66, .66, .80), 359),
    "jar_lidded": (jar_lidded, box(.60, .60, .70), 367),
    "strap_baskets": (strap_baskets, [((-.54, -.34, 0), (.02, .14, .40)), ((.03, .05, 0), (.53, .44, .36))], 373),
    "backpack_roll": (backpack_roll, None, 379),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "outdoor_furniture_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
