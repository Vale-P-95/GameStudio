"""Cisterna a gradini del borgo di Hollow Plains (tavola hollow-plains-estensione-4-cisterna), in Blender, zero crediti
(D-055): muri di contenimento, pilastrino d'angolo, scala, muro di fondo con arco, puntone col secchio, macerie, parapetto.
Uso: python hollow_plains_cistern.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in cistern_stats.json.
La cimasa dei muri sta SOPRA il livello del ripiano (2,00 -> 2,25; arco 4,00 -> 4,25)."""
import bpy, bmesh, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

# arenaria calda e chiara della tavola
SAND = ((1.0, .96, .84), (1.0, .91, .75), (1.0, .96, .84), (.93, .82, .66), (1.0, .99, .90))
MORTAR = (.50, .38, .27)
OAK = (.82, .62, .44)
HEMP = K["WICK"]


def quadface(mb, pts, cols, region=None, scale=1.2):
    """Faccia piana a quattro punti (antiorari visti da fuori), UV planari."""
    r = region or STONES[6]
    a, b, c, d = (Vector(p) for p in pts)
    n = (c - a).cross(d - b)
    ax = max(range(3), key=lambda i: abs(n[i]))
    i, j = [k for k in range(3) if k != ax]
    mb.add([a, b, c, d], [(0, 1, 2, 3)],
           [uv(r, tri_wave(p[i] / scale), tri_wave(p[j] / scale)) for p in (a, b, c, d)], cols, smooth=False)


def core(mb, lo, hi, tint=MORTAR):
    """Riempimento di malta dietro i conci: chiude le fughe."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    for q in ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
              [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
              [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
              [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
              [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]):
        quadface(mb, q, [tint] * 4)


def block(mb, R, c, size, tint=None, rot=None, n=(6, 3, 2), sq=9.0, ground=None, turf=0.0):
    """Concio di arenaria: faccia piatta, spigoli consumati."""
    rock(mb, random.Random(R.random()), c, size, tint or R.choice(SAND), sq=sq, chips=4, rough=.035,
         rot=rot, n=n, period=.8, ground=ground, turf=turf)


def cuts(R, x0, x1, lo, hi):
    """Lunghezze dei conci di un corso: chiudono esattamente fra x0 e x1."""
    x = x0
    while x1 - x > 1e-3:
        w = R.uniform(lo, hi)
        if x1 - x - w < lo * .7:
            w = x1 - x
        yield x, x + w
        x += w


def courses(mb, R, x0, x1, z0, z1, y, depth, lengths=(.48, .95), height=.33, top=None, skip=None, n=(6, 3, 2),
            ground=0.0):
    """Cortina di conci sul piano XZ, centro a quota y. top(x) taglia il profilo; skip(z) = mezzo vuoto centrale."""
    count = max(1, round((z1 - z0) / height))
    heights = [R.uniform(.82, 1.18) for _ in range(count)]
    k = (z1 - z0) / sum(heights)
    z = z0
    for h in (q * k for q in heights):
        half = skip(z + h / 2) if skip else 0.0
        spans = [(x0, x1)] if half <= 0 else [(x0, -half), (half, x1)]
        for s0, s1 in spans:
            for a, b in cuts(R, s0, s1, *lengths):
                tint, dy, tilt = R.choice(SAND), R.uniform(-.025, .025), R.uniform(-.012, .012)
                if top and z + h * .65 > top((a + b) / 2):
                    continue
                block(mb, R, ((a + b) / 2, y + dy, z + h / 2), ((b - a) * 1.025, depth, h * 1.06), tint,
                      Matrix.Rotation(tilt, 4, 'Y'), n=n, ground=ground)
        z += h


def coping(mb, R, x0, x1, z, depth, thick=.25, keep=None, y=0.0):
    """Cimasa: lastre piatte sporgenti, faccia superiore a z + thick."""
    for a, b in cuts(R, x0, x1, .55, 1.0):
        tint, t = R.choice(SAND), thick * R.uniform(.96, 1.04)
        yaw = R.uniform(-.015, .015)
        if keep and not keep(a, b):
            continue
        block(mb, R, ((a + b) / 2, y + R.uniform(-.015, .015), z + t / 2), ((b - a) * 1.01, depth, t * 1.04), tint,
              Matrix.Rotation(yaw, 4, 'Z'), n=(7, 4, 2), sq=10.0)


def tube(mb, pts, radius, tint=(1.0, .9, .72), region=None):
    """Corda leggera: tubo continuo lungo i punti (molti meno triangoli dei tronchetti di rope())."""
    n = (5, 4, 3)[LOD]
    r = region or HEMP
    vs, cs, fs = [], [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized()
        if i:
            a = (prev - d * prev.dot(d)).normalized()
        prev = a
        b = d.cross(a)
        for k in range(n):
            t = 6.2832 * k / n
            vs.append(p + (a * math.cos(t) + b * math.sin(t)) * radius)
            shade = .82 + .18 * ((i + k) % 2)
            cs.append(tuple(j * shade for j in tint))
    us = []
    for i in range(len(pts) - 1):
        for k in range(n):
            fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
            us.append([uv(r, k / n, .2), uv(r, (k + 1) / n, .2), uv(r, (k + 1) / n, .8), uv(r, k / n, .8)])
    table = {(f, v): us[f][j] for f, face in enumerate(fs) for j, v in enumerate(face)}
    mb.add(vs, fs, lambda f, v: table[(f, v)], cs)


def cord(mb, a, b, sag=0.0, r=.028, steps=None):
    a, b = Vector(a), Vector(b)
    steps = steps or ((10, 6, 3)[LOD] if sag else 1)
    tube(mb, [a.lerp(b, i / steps) - Vector((0, 0, sag * 4 * (i / steps) * (1 - i / steps)))
              for i in range(steps + 1)], r)


def leaf(mb, R, p, size, k):
    """Foglia a rombo sul materiale dell'erba (a due facce)."""
    r = BLADES[k]
    a = R.uniform(0, 6.28)
    u = Vector((math.cos(a), R.uniform(-.25, .25), math.sin(a))) * size
    v = Vector((-math.sin(a), R.uniform(-.35, .35), math.cos(a))) * size * .62
    p = Vector(p)
    mb.add([p - u, p - v, p + u, p + v], [(0, 1, 2, 3)],
           [uv(r, .5, .15), uv(r, .95, .55), uv(r, .5, .95), uv(r, .05, .55)], [(.82, .95, .62)] * 4, mat=1)


def vine(mb, R, x, y, z, drop):
    """Rampicante che scende dalla cimasa lungo la faccia -Y."""
    r = random.Random(R.random())
    steps = max(3, int(drop / .18))
    p = Vector((x, y, z))
    for i in range(steps):
        q = p + Vector((r.uniform(-.13, .13), r.uniform(-.012, .012), -drop / steps))
        stem = random.Random(r.random())
        if LOD < 2:
            tube(mb, [p, p.lerp(q, .5) + Vector((stem.uniform(-.03, .03), 0, 0)), q], .013, (.55, .46, .30), WOODS[1])
        clump = random.Random(r.random())
        for j in range((11, 5, 1)[LOD]):
            c = p.lerp(q, clump.random()) + Vector((clump.gauss(0, .09), -.035 - clump.random() * .05,
                                                    clump.gauss(0, .06)))
            leaf(mb, clump, c, clump.uniform(.045, .07) * (1, 1.5, 3.0)[LOD], clump.choice((0, 2, 2)))
        p = q


def dry_grass(mb, R, pts, h=(.22, .52), n=22, z=-.03):
    for x, y in pts:
        grass_clump(mb, R, x, y, n, R.uniform(*h), spread=.08, ears=False, z=z)


def fallen(mb, R, x, y, size, z=None):
    """Concio caduto, di sbieco."""
    w, d, h = size
    rot = (Matrix.Rotation(R.uniform(-1.4, 1.4), 4, 'Z') @ Matrix.Rotation(R.uniform(-.3, .3), 4, 'Y')
           @ Matrix.Rotation(R.uniform(-.25, .25), 4, 'X'))
    block(mb, R, (x, y, h * .42 if z is None else z), (w, d, h), None, rot, n=(5, 3, 2), sq=7.0, ground=0.0)


# ---------- 1. muro di contenimento, modulo di 4 m
def wall(mb, R, variant):
    core(mb, (-1.98, -.50, -.12), (1.98, .50, 2.02))
    h, ln = ((.34, (.50, .95)), (.42, (.60, 1.30)))[variant]
    courses(mb, R, -2.0, 2.0, -.08, 2.02, -.48, .44, ln, h)
    courses(mb, R, -2.0, 2.0, -.08, 2.02, .48, .44, (.7, 1.3), .42, n=(4, 2, 2))
    coping(mb, R, -2.0, 2.0, 2.0, 1.54)
    if variant:                                   # contrafforte basso di conci e un vaso di rampicante piu' fitto
        for z, w, d, t in ((.19, .66, .42, .40), (.57, .58, .34, .38), (.92, .50, .25, .34)):
            block(mb, R, (-.9, -.68 - d / 2 + .12, z), (w, d, t), ground=0.0)
    for x, drop in ((((-1.45, 1.15), (.35, .6), (1.6, .8)), ((.55, 1.5), (.95, .9), (1.35, .55)))[variant]):
        vine(mb, R, x, -.755, 2.20, drop)
    dry_grass(mb, R, [(x + R.uniform(-.12, .12), -.82 - R.uniform(0, .12)) for x in (-1.75, -1.15, -.35, .5, 1.2, 1.8)])
    dry_grass(mb, R, [(R.uniform(-1.8, 1.8), R.uniform(.15, .55)) for _ in range(15)], (.18, .40), z=2.22)


# ---------- 2. tratto rotto
def broken_top(x):
    pts = ((-2, 2.05), (-1.25, 2.05), (-.75, 1.45), (-.25, .85), (.35, .80), (.85, 1.25), (1.35, 1.75), (2, 2.05))
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        if x <= b:
            return lerp(za, zb, max(0, (x - a) / (b - a)))
    return pts[-1][1]


def wall_broken(mb, R):
    for i in range(16):
        a, b = -1.98 + i * .2475, -1.98 + (i + 1) * .2475
        core(mb, (a, -.50, -.12), (b, .50, max(.45, min(broken_top(a), broken_top(b)) - .24)))
    courses(mb, R, -2.0, 2.0, -.08, 2.02, -.48, .44, (.45, .8), .34, top=broken_top)
    courses(mb, R, -2.0, 2.0, -.08, 2.02, .48, .44, (.5, .9), .34, top=broken_top, n=(4, 2, 2))
    coping(mb, R, -2.0, 2.0, 2.0, 1.54, keep=lambda a, b: broken_top(a) > 1.9 and broken_top(b) > 1.9)
    for i in range(16):                           # pietrame del cuore del muro nella breccia
        x = -1.0 + i * .14 + R.uniform(-.06, .06)
        s = R.uniform(.2, .36)
        block(mb, R, (x, R.uniform(-.3, .3), broken_top(x) - .2), (s * 1.3, s * 1.2, s * .8), None,
              Matrix.Rotation(R.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(R.uniform(-.4, .4), 4, 'Y'),
              n=(4, 2, 2), sq=4.0)
    for x, y, w in ((-.65, -1.05, .62), (.05, -1.25, .72), (.75, -1.0, .55), (.35, -1.7, .45), (-.3, -1.65, .36),
                    (1.35, -1.35, .34), (-1.2, -1.3, .3), (.0, -.9, .5), (-.4, 1.0, .55), (.5, 1.05, .4)):
        fallen(mb, R, x, y, (w, w * .7, w * .5))
    fallen(mb, R, .1, -1.05, (.6, .4, .3), z=.45)
    for _ in range(14):
        fallen(mb, R, R.uniform(-1.3, 1.4), R.uniform(-1.8, -.85), (R.uniform(.12, .22),) * 2 + (.11,))
    vine(mb, R, -1.6, -.755, 2.2, 1.2)
    vine(mb, R, 1.75, -.755, 2.2, .7)
    dry_grass(mb, R, [(R.uniform(-1.9, 1.9), -R.uniform(.82, 1.8)) for _ in range(13)])
    dry_grass(mb, R, [(x, R.uniform(-.2, .3)) for x in (-.45, .15, .55)], (.15, .3), z=.72)
    dry_grass(mb, R, [(x, .3) for x in (-1.7, -1.35, 1.7)], (.14, .3), z=2.22)


# ---------- 3. pilastrino d'angolo 1,6 x 1,6 x 2,4
def corner(mb, R):
    core(mb, (-.50, -.50, -.12), (.50, .50, 2.12))
    z = -.08
    for i, h in enumerate((.42, .36, .38, .34, .36, .36)):
        split = R.uniform(.82, 1.02)              # quattro conci a girandola
        for k in range(4):
            turn = Matrix.Rotation(k * math.pi / 2 + (math.pi / 2 if i % 2 else 0), 4, 'Z')
            for u0, ln, dp in ((-.74, split, .44), (-.74 + split, 1.48 - split, .44)):
                if ln < .2:
                    continue
                if ln > 1.48 - dp:                # il concio lungo si ferma contro il lato seguente
                    ln = 1.48 - dp
                if u0 > -.7 and u0 + ln > .30:
                    ln = .30 - u0
                if ln < .12:
                    continue
                c = turn @ Vector((u0 + ln / 2, -.52, z + h / 2))
                block(mb, R, c, (ln * 1.03, dp, h * 1.06), None, turn, ground=0.0)
        z += h
    block(mb, R, (0, 0, 2.275), (1.60, 1.60, .26), SAND[4], n=(9, 5, 3), sq=12.0)
    vine(mb, R, .45, -.79, 2.2, .9)
    dry_grass(mb, R, [(x, y) for x, y in ((-.75, -.78), (.2, -.84), (.8, -.6), (-.82, .3), (.3, .82))], (.16, .36))


# ---------- 4. scala di lastre: 3 m, 2 m di salita in 4 m
def stairs(mb, R):
    for i in range(10):
        y0, y1, z = i * .4, (i + 1) * .4, (i + .5) * .2 + .015
        core(mb, (-1.34, y0 + .06, -.12), (1.34, y1 + (0 if i == 9 else .06), z - .12))
        for a, b in cuts(R, -1.26, 1.26, .6, 1.15):
            block(mb, R, ((a + b) / 2, (y0 + y1) / 2 + .01 + R.uniform(-.015, .015), z - .09),
                  ((b - a) * 1.015, .46, .18 * R.uniform(.96, 1.04)), None,
                  Matrix.Rotation(R.uniform(-.012, .012), 4, 'Z'), n=(6, 3, 2), sq=10.0)
    block(mb, R, (0, 3.90, 1.92), (2.52, .24, .17), n=(7, 3, 2), sq=10.0)          # soglia in cima, a quota 2,0
    slope = Matrix.Rotation(math.atan(.5), 4, 'X')
    for s in (-1, 1):
        y = 0.0
        while y < 3.95:                                                            # sponde: corsi di conci
            ln = min(R.uniform(.55, .8), 4.0 - y)
            ln = 4.0 - y if 4.0 - y - ln < .35 else ln
            top = y * .5 + .06                                                     # sotto la cimasa inclinata
            z = -.08
            while top - z > .1:
                h = min(R.uniform(.28, .36), top - z)
                h = top - z if top - z - h < .16 else h
                block(mb, R, (s * 1.38, y + ln / 2, z + h / 2), (.25, ln * 1.02, h * 1.06), n=(5, 3, 2), ground=0.0)
                z += h
            y += ln
        for i in range(5):                                                         # cimasa lungo la pendenza
            yc = .4 + i * .8
            block(mb, R, (s * 1.36, yc, yc * .5 + .17), (.30, .8 * math.sqrt(1.25) * .99, .22), None, slope,
                  n=(6, 3, 2), sq=10.0)
    dry_grass(mb, R, [(s * 1.56, y) for s in (-1, 1) for y in (.15, .9, 1.9, 3.0)], (.14, .34), 14)
    dry_grass(mb, R, [(-1.2, .42), (1.18, 1.22), (-1.2, 2.42)], (.08, .15), 7, z=.1)


# ---------- 5. muro di fondo con arco e imbocco del passaggio
SPRING, RIN, ROUT = 1.1, 1.3, 1.74


def arch_half(z):
    if z <= SPRING:
        return ROUT - .02
    d = ROUT ** 2 - (z - SPRING) ** 2
    return math.sqrt(d) - .04 if d > 0 else 0.0


def vault(mb, y0, y1, radius, t0, t1, inside=True, floor=False):
    """Botte del tunnel fra y0 e y1: piedritti piu' semicerchio, tinta da t0 (bocca) a t1 (fondo)."""
    n = (16, 10, 6)[LOD]
    sec = [(radius, -.12)] + [(radius * math.cos(math.pi * i / n), SPRING + radius * math.sin(math.pi * i / n))
                              for i in range(n + 1)] + [(-radius, -.12)]
    steps = 4
    for s in range(steps):
        ya, yb = lerp(y0, y1, s / steps), lerp(y0, y1, (s + 1) / steps)
        ca = tuple(lerp(a, b, min(1, s / steps * 1.5)) for a, b in zip(t0, t1))
        cb = tuple(lerp(a, b, min(1, (s + 1) / steps * 1.5)) for a, b in zip(t0, t1))
        for (xa, za), (xb, zb) in zip(sec, sec[1:]):
            q = [(xa, ya, za), (xa, yb, za), (xb, yb, zb), (xb, ya, zb)]
            cols = [ca, cb, cb, ca]
            if not inside:
                q, cols = q[::-1], cols[::-1]
            quadface(mb, q, cols, scale=.8)
        if floor:
            quadface(mb, [(-radius, ya, .01), (radius, ya, .01), (radius, yb, .01), (-radius, yb, .01)],
                     [ca, ca, cb, cb])
    if inside:                                    # fondo nero
        dark = [(x, y1, z) for x, z in sec]
        ctr = (0, y1, .9)
        for a, b in zip(dark, dark[1:] + dark[:1]):
            quadface(mb, [a, b, ctr, ctr], [t1] * 4)


def arch(mb, R):
    for s in (-1, 1):                             # cuore del muro ai lati e sopra l'arco
        a, b = sorted((s * 1.72, s * 3.98))
        core(mb, (a, -.50, -.12), (b, .50, 4.02))
        for i in range(8):
            u0, u1 = i * 1.72 / 8, (i + 1) * 1.72 / 8
            zlo = SPRING + math.sqrt(max(0, 1.6 ** 2 - u1 ** 2)) if u1 < 1.6 else SPRING
            a, b = sorted((s * u0, s * u1))
            core(mb, (a, -.50, zlo), (b, .50, 4.02))
    courses(mb, R, -4.0, 4.0, -.08, 4.02, -.48, .44, (.5, 1.05), .36, skip=arch_half)
    courses(mb, R, -4.0, 4.0, 2.5, 4.02, .48, .44, (.8, 1.5), .5, n=(3, 2, 2), ground=None)
    for s in (-1, 1):                             # stipiti
        z = -.08
        for i, h in enumerate((.42, .38, .40)):
            w = .56 if i % 2 else .44
            block(mb, R, (s * (RIN + w / 2 - .01), -.52, z + h / 2), (w, .46, h * 1.04), SAND[0], ground=0.0)
            z += h
    count = 13                                    # ghiera di conci a cuneo
    for i in range(count):
        a = math.pi * (i + .5) / count
        rm = (RIN + ROUT) / 2
        key = i == count // 2
        arc = math.pi * rm / count
        block(mb, R, (rm * math.cos(a), -.55 - (.03 if key else 0), SPRING + rm * math.sin(a)),
              (ROUT - RIN + (.16 if key else .02), .46, arc * (1.08 if key else 1.02)),
              SAND[4] if key else SAND[i % 2 * 2 + 1], Matrix.Rotation(-a, 4, 'Y'), n=(5, 3, 2), sq=10.0)
    coping(mb, R, -4.0, 4.0, 4.0, 1.54)
    vault(mb, -.60, 2.30, RIN + .015, (.36, .27, .19), (.022, .018, .022), floor=True)
    vault(mb, .50, 2.36, RIN + .14, (.62, .50, .36), (.62, .50, .36), inside=False)      # dorso dietro il muro
    sec = [(1.44 * math.cos(math.pi * i / 8), SPRING + 1.44 * math.sin(math.pi * i / 8)) for i in range(9)]
    sec = [(1.44, -.12)] + sec + [(-1.44, -.12)]
    for (xa, za), (xb, zb) in zip(sec, sec[1:]):
        quadface(mb, [(xa, 2.36, za), (0, 2.36, .9), (0, 2.36, .9), (xb, 2.36, zb)], [(.55, .44, .32)] * 4)
    for x, drop in ((-3.3, 2.0), (-2.2, .9), (-.95, 1.35), (1.7, 1.7), (3.55, 1.0)):
        vine(mb, R, x, -.755, 4.2, drop)
    dry_grass(mb, R, [(x + R.uniform(-.15, .15), -.82) for x in (-3.7, -3.0, -2.3, -1.75, 1.8, 2.5, 3.2, 3.8)])
    dry_grass(mb, R, [(R.uniform(-3.8, 3.8), R.uniform(.1, .55)) for _ in range(26)], (.18, .42), z=4.22)


# ---------- 6. puntone di legno a L con corda e secchio
def bucket(mb, R, c, s=1.0, lay=False):
    start = len(mb.v)
    wood = K["WOODS"][2]
    lathe(mb, (0, 0, 0), [(.001, 0), (.17, 0), (.215, .17), (.205, .34), (.175, .34), (.155, .07), (.001, .07)],
          wood, OAK, seg=(16, 10, 6))
    if LOD < 2:
        for z, r in ((.06, .19), (.28, .215)):
            lathe(mb, (0, 0, z), [(r - .002, 0), (r + .012, .005), (r + .012, .04), (r - .002, .045)], K["IRON"],
                  (.75, .66, .6), seg=(16, 10, 6))
        hoop = [Vector((.205 * math.cos(math.pi * i / 8), 0, .34 + .2 * math.sin(math.pi * i / 8))) for i in range(9)]
        tube(mb, hoop, .014)
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(R.uniform(-3, 3), 4, 'Z')
    if lay:
        M = M @ Matrix.Rotation(math.radians(96), 4, 'X')
    M = M @ Matrix.Scale(s, 4)
    for i in range(start, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def coil(mb, R, c, radius):
    seg = (16, 10, 7)[LOD]
    for k in range((4, 3, 1)[LOD]):
        rr = radius * (1 - .13 * k)
        tube(mb, [Vector((c[0] + rr * math.cos(6.2832 * i / seg), c[1] + rr * math.sin(6.2832 * i / seg),
                          c[2] + .03 + .022 * k + .008 * math.sin(i * 2 + k))) for i in range(seg + 1)], .028)


def well(mb, R):
    r = random.Random(R.random())
    log(mb, r, (0, 0, -.15), (0, 0, 3.20), .14, .115, wob=.07, seg=6)
    log(mb, r, (0, .38, 2.98), (0, -2.05, 3.02), .10, .085, wob=.06, seg=6)
    log(mb, r, (0, -.05, 2.10), (0, -.95, 2.93), .075, .065, wob=.06)
    for z in (2.98, 2.14, .5):
        lashing(mb, R, (0, 0, z), .135, .2)
    for y in (-.95, -1.9):                        # giri di corda sul braccio
        for k in range(3 if LOD < 2 else 0):
            tube(mb, [Vector((.11 * math.cos(6.2832 * i / 8), y - k * .035, 3.015 + .11 * math.sin(6.2832 * i / 8)))
                      for i in range(9)], .017)
    cord(mb, (0, -1.9, 2.92), (0, -1.9, 1.62), r=.026)
    for s in (-1, 1):
        cord(mb, (0, -1.9, 1.64), (s * .2, -1.9, 1.34), r=.018)
    start = len(mb.v)
    bucket(mb, random.Random(3), (0, 0, 0), 1.0)
    turn = Matrix.Translation(Vector((0, -1.9, .84)))
    for i in range(start, len(mb.v)):             # il secchio appeso ha il manico nel piano X
        v = mb.v[i]
        mb.v[i] = turn @ v
    cord(mb, (0, -1.9, 1.36), (-.2, -1.9, 1.18), r=.012)
    cord(mb, (0, -1.9, 1.36), (.2, -1.9, 1.18), r=.012)
    cord(mb, (0, .3, 2.93), (.06, .12, .75), sag=.05, r=.022)
    for a, d, s in ((.2, .34, .34), (1.7, .33, .40), (3.3, .34, .30), (4.6, .30, .28)):
        block(mb, R, (d * math.cos(a), d * math.sin(a), .09), (s, s * .8, .24), None,
              Matrix.Rotation(a, 4, 'Z'), n=(5, 3, 2), sq=5.0, ground=0.0)
    bucket(mb, R, (.78, -.25, 0), .95)
    bucket(mb, R, (-.72, .30, .19), .85, lay=True)
    coil(mb, R, (-.65, -.45, 0), .27)
    coil(mb, R, (.62, .52, 0), .21)
    cord(mb, (-.42, -.4, .04), (0, -.14, .4), sag=.12, r=.022)
    dry_grass(mb, R, [(-.35, .35), (.3, .4), (-.3, -.3), (.45, -.55)], (.12, .28), 12)


# ---------- 7. mucchio di conci caduti
def cistern_rubble(mb, R):
    for x, y, w in ((-.55, .0, .62), (.05, .15, .72), (.6, -.05, .56), (-.2, -.42, .50), (.35, -.45, .44),
                    (-.35, .45, .46), (.45, .48, .40), (-.85, -.3, .34), (.88, .32, .30)):
        fallen(mb, R, x, y, (w, w * .68, w * .5))
    for x, y, z, w in ((-.25, .05, .40, .58), (.33, .02, .42, .52), (.05, -.2, .34, .40), (.02, .12, .66, .42)):
        fallen(mb, R, x, y, (w, w * .65, w * .46), z=z)
    for _ in range(20):
        a, d = R.uniform(0, 6.28), R.uniform(.55, 1.0)
        s = R.uniform(.09, .2)
        fallen(mb, R, d * math.cos(a), d * math.sin(a) * .72, (s * 1.3, s, s * .65))
    dry_grass(mb, R, [(math.cos(i * .7) * R.uniform(.7, 1.0), math.sin(i * .7) * R.uniform(.5, .75))
                      for i in range(9)], (.18, .46), 18)


# ---------- 8. parapetto: due pali bassi con la corda
def post_rope(mb, R):
    r = random.Random(R.random())
    tops = []
    for x, lean in ((-1.5, -.03), (1.5, .04)):
        log(mb, r, (x, 0, -.2), (x + lean, 0, 1.10), .095, .075, wob=.10, seg=4)
        lashing(mb, R, (x + lean, 0, .90), .088, .13)
        tops.append(Vector((x + lean, -.08, .90)))
        for i in range(3):
            a = i * 2.1 + R.uniform(-.3, .3)
            block(mb, R, (x + .16 * math.cos(a), .16 * math.sin(a), .05), (.24, .2, .16), None,
                  Matrix.Rotation(a, 4, 'Z'), n=(4, 3, 2), sq=4.0, ground=0.0)
        dry_grass(mb, R, [(x + .1, -.18), (x - .14, .16)], (.14, .34), 14)
    cord(mb, tops[0], tops[1], sag=.30, r=.030)
    cord(mb, tops[1], tops[1] + Vector((.05, -.03, -.35)), r=.018)


def box_col(*boxes):
    return [(a, b) for a, b in boxes]


def prism(x0, x1, profile):
    """Solido di collisione: poligono (y, z) estruso lungo X."""
    n = len(profile)
    vs = [(x, y, z) for x in (x0, x1) for y, z in profile]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    fs += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return {"v": vs, "f": fs}


RAMP = prism(-1.5, 1.5, [(0, -.1), (4, -.1), (4, 2.0), (0, 0)])
CURBS = [prism(a, b, [(0, 0), (4, 2.0), (4, 2.3), (0, .3)]) for a, b in ((-1.52, -1.23), (1.23, 1.52))]

# nome: (funzione, collisione: scatole (min, max) o prismi, seme)
PIECES = {
    "cistern_wall": (lambda mb, R: wall(mb, R, 0), box_col(((-2, -.72, 0), (2, .72, 2.25))), 151),
    "cistern_wall_b": (lambda mb, R: wall(mb, R, 1), box_col(((-2, -.72, 0), (2, .72, 2.25))), 157),
    "cistern_wall_broken": (wall_broken, box_col(
        ((-2, -.7, 0), (-1.1, .7, 2.25)), ((-1.1, -.7, 0), (-.5, .7, 1.45)), ((-.5, -.7, 0), (.6, .7, .8)),
        ((.6, -.7, 0), (1.2, .7, 1.3)), ((1.2, -.7, 0), (2, .7, 1.9)), ((-.95, -1.45, 0), (1.0, -.7, .38))), 163),
    "cistern_corner": (corner, box_col(((-.8, -.8, 0), (.8, .8, 2.4))), 167),
    "cistern_stairs": (stairs, [RAMP] + CURBS, 173),
    "cistern_arch": (arch, box_col(
        ((-4, -.72, 0), (-RIN, .72, 4.25)), ((RIN, -.72, 0), (4, .72, 4.25)), ((-RIN, -.72, 2.4), (RIN, .72, 4.25)),
        ((-1.45, .72, 0), (-RIN, 2.36, 2.5)), ((RIN, .72, 0), (1.45, 2.36, 2.5)),
        ((-RIN, 2.28, 0), (RIN, 2.4, 2.5))), 179),
    "cistern_well": (well, box_col(((-.18, -.18, 0), (.18, .18, 3.2)), ((.56, -.47, 0), (1.0, -.03, .33))), 181),
    "cistern_rubble": (cistern_rubble, box_col(((-.85, -.55, 0), (.85, .55, .38)), ((-.45, -.3, .38), (.55, .35, .66))),
                       191),
    "cistern_post_rope": (post_rope, box_col(((-1.62, -.1, 0), (-1.4, .1, 1.1)), ((1.4, -.1, 0), (1.65, .1, 1.1)),
                                             ((-1.4, -.14, .5), (1.4, -.02, .9))), 193),
}


def collision_mesh(name, parts):
    bm = bmesh.new()
    for p in parts:
        if isinstance(p, tuple):
            a, b = p
            p = {"v": [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])],
                 "f": [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]}
        vs = [bm.verts.new(v) for v in p["v"]]
        fs = [bm.faces.new([vs[i] for i in f]) for f in p["f"]]
        bmesh.ops.recalc_face_normals(bm, faces=fs)          # la collisione concava di Godot ha un verso solo
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "cistern_stats.json")
_a, _b = _tail.index("        vs, fs = [], []\n"), _tail.index("        c = bpy.data.objects.new")
_tail = _tail[:_a] + '        me = collision_mesh(name + "_col-colonly", boxes)\n' + _tail[_b:]
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
