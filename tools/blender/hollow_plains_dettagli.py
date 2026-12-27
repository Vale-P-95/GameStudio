"""Dettagli delle Pianure (tavole approvate hollow-plains-dettagli 2 e 4), in Blender, zero crediti (D-055):
girasoli secchi, achillea, fico d'India, palo con edera, paglia, pere sui rami, argano da corda, mantice.
Il resto delle tavole di dettaglio sta nei kit di botteghe, granai, cisterna e nella flora della tavola 212.
Uso: python hollow_plains_dettagli.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

D_STEM, D_LEAF, D_DRY = (.55, .50, .22), (.52, .58, .24), (.62, .40, .16)
D_PAD, D_PAD_DARK = (.42, .56, .28), (.33, .45, .22)
D_STRAW = (1.0, .76, .32)
D_ROPE = (.86, .68, .40)
D_HIDE = (.66, .28, .14)


def petal(mb, base, tip, width, tint, up=Vector((0, 0, 1))):
    """Foglia o petalo a losanga, visibile dai due lati."""
    a, b = Vector(base), Vector(tip)
    side = (b - a).cross(up)
    side = side.normalized() * width / 2 if side.length > 1e-5 else Vector((width / 2, 0, 0))
    mid = a.lerp(b, .55)
    pts = [a, mid - side, b, mid + side]
    uvs = [uv(PLASTER, .2, .2), uv(PLASTER, .2, .5), uv(PLASTER, .5, .5), uv(PLASTER, .5, .2)]
    mb.add(pts, [(0, 1, 2, 3), (3, 2, 1, 0)], uvs, [tint] * 4, smooth=False)


def tube(mb, pts, radii, tint):
    """Tubo leggero lungo una spezzata (corde, steli, becco): pochi lati, anelli condivisi."""
    pts = [Vector(p) for p in pts]
    radii = radii if isinstance(radii, (list, tuple)) else [radii] * len(pts)
    n = (7, 5, 3)[LOD]
    vs, fs, us = [], [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized()
        if i:
            u = (vs[-n] - pts[i - 1])
            u = (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        for k in range(n):
            a = 2 * math.pi * k / n
            vs.append(p + (u * math.cos(a) + w * math.sin(a)) * radii[i])
            us.append(uv(PLASTER, tri_wave(k / n * 2), tri_wave(i * .13)))
    for i in range(len(pts) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            fs.append((a, b, b + n, a + n))
    mb.add(vs, fs, us, [tint] * len(vs))


def base_grass(mb, R, rx, ry, count=10, h=(.14, .34)):
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.3, .3)
        grass_clump(mb, R, rx * math.cos(a), ry * math.sin(a), 14, R.uniform(*h), spread=.10, ears=i % 4 == 0)


def stem(mb, R, pts, r, tint=D_STEM):
    tube(mb, pts, r, tint)


def bent_petal(mb, a, m, b, width, tint, face):
    """Petalo o foglia secca piegata in mezzo (carena) e lungo il dorso: quattro facce, visibile dai due lati."""
    a, m, b = Vector(a), Vector(m), Vector(b)
    side = (b - a).cross(face)
    side = side.normalized() * width / 2 if side.length > 1e-5 else Vector((width / 2, 0, 0))
    lift = Vector(face).normalized() * width * .22
    pts = [a, m - side + lift, m - lift, m + side + lift, b]
    fs = [(0, 2, 1), (1, 2, 4), (0, 3, 2), (2, 3, 4)]
    if LOD:
        pts, fs = [a, m - side, b, m + side], [(0, 3, 1), (1, 3, 2)]
    tints = [tuple(q * k for q in tint) for k in ((.62, 1.05, .80, 1.05, 1.15) if not LOD else (.7, 1., 1.1, 1.))]
    us = [uv(PLASTER, .2 + .07 * i, .3) for i in range(len(pts))]
    mb.add(pts, fs + [f[::-1] for f in fs], us, tints, smooth=False)


def flower_head(mb, R, head, face, r):
    """Capolino secco: cuscino bombato con l'anello di semi scuro e l'orlo piu' chiaro, calice dietro, due file di petali arricciati."""
    u = face.cross(Vector((0, 0, 1))).normalized()
    w = face.cross(u)
    n = (12, 8, 6)[LOD]
    rows = [(.02, .30, (.16, .08, .03)), (.45, .40, (.07, .032, .014)), (.78, .32, (.10, .045, .02)), (.80, .33, (.62, .30, .06)),
            (1.0, 0, (.42, .19, .04)), (.55, -.42, (.24, .20, .06)), (.10, -.62, (.22, .18, .05))]
    if LOD:
        rows = [rows[1], rows[2], rows[4], rows[6]]
    vs, us, cs = [], [], []
    for k, h, tint in rows:
        for i in range(n):
            t = 2 * math.pi * i / n
            vs.append(head + (u * math.cos(t) + w * math.sin(t)) * r * k + face * r * h)
            us.append(uv(PLASTER, tri_wave(i * .31 + k), tri_wave(k * 1.7)))
            cs.append(tuple(q * (1 if i % 2 else .86) for q in tint))
    fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(rows) - 1) for i in range(n)]
    fs.append(tuple(range(n)))
    a, b, c = (vs[i] for i in fs[-1][:3])
    if (b - a).cross(c - b).dot(face) < 0:
        fs = [f[::-1] for f in fs]
    mb.add(vs, fs, us, cs)
    count = (18, 11, 7)[LOD]
    for k in range(count):
        t = 2 * math.pi * k / count + R.uniform(-.08, .08)
        if k % 6 == 5 and LOD == 0:
            continue                                                                # qualche petalo e' caduto
        out = u * math.cos(t) + w * math.sin(t)
        long, curl = r * R.uniform(.85, 1.35), R.uniform(-.35, .75)
        base = head + out * r * .88
        mid = base + out * long * .55 + face * long * (.22 + .1 * (k % 2))
        tip = base + out * long * (1.0 - abs(curl) * .25) + face * long * curl - Vector((0, 0, long * .18))
        bent_petal(mb, base, mid, tip, r * (.58, .78, 1.05)[LOD],
                   R.choice(((.95, .46, .06), (.76, .32, .04), (.55, .20, .03))), face)


def dried_sunflowers(mb, R):
    """Cinque girasoli a fine stagione: capolini pesanti che guardano in basso, foglie appese."""
    for i in range(5):
        a, d = i * 2.4, .08 + .06 * (i % 3)
        root = Vector((d * math.cos(a), d * math.sin(a), -.03))
        high = (1.42, 1.08, 1.26, .92, 1.16)[i] * R.uniform(.95, 1.06)
        lean = Vector((math.cos(a), math.sin(a), 0))
        neck = root + lean * .27 + Vector((0, 0, high))
        face = (lean * .42 + Vector((0, -.80, R.uniform(-.62, -.15)))).normalized()
        head = neck + face * .13 - Vector((0, 0, .06))
        back = head - face * .075
        stem(mb, R, [root, root.lerp(neck, .5) + lean * .05, neck, neck.lerp(back, .55) + Vector((0, 0, .035)), back],
             [.024, .021, .018, .016, .017], (.38, .27, .09))
        flower_head(mb, R, head, face, R.uniform(.125, .155))
        for k in range((3, 3, 2)[LOD]):
            p = root.lerp(neck, .26 + .2 * k)
            t = a + k * 2.2
            out, size = Vector((math.cos(t), math.sin(t), 0)), R.uniform(.20, .28)
            bent_petal(mb, p, p + out * size * .55 + Vector((0, 0, -.02)), p + out * size * .82 - Vector((0, 0, size * .85)),
                       size * .72, R.choice(((.40, .30, .08), (.30, .29, .09), (.36, .20, .05))), out + Vector((0, 0, .8)))
    base_grass(mb, R, .50, .50, 9)


def yarrow(mb, R):
    for i in range(16):
        a, d = i * 2.4, .05 + .025 * i
        root = Vector((d * math.cos(a), d * math.sin(a), 0))
        top = root * 1.25 + Vector((0, 0, R.uniform(.38, .68)))
        stem(mb, R, [root, top], .009, (.56, .60, .38))
        for k in range(14 if LOD == 0 else 5):
            t, s = k * 2.4, .018 * math.sqrt(k + 1)
            p = top + Vector((s * math.cos(t), s * math.sin(t), .02 - s * .2))
            lathe(mb, p, [(.004, 0), (.022, .006), (.004, .018)], PLASTER, (1.0, .96, .80), seg=(6, 5, 4))
        for k in range(4):
            p = root.lerp(top, .12 + .16 * k)
            t = a + k * 2.4
            petal(mb, p, p + Vector((.15 * math.cos(t), .15 * math.sin(t), .06)), .045, (.56, .66, .42))
    base_grass(mb, R, .55, .55, 10)


def pad(mb, c, rx, rz, yaw, lean, tint):
    """Una pala del fico d'India: disco spesso, con le areole."""
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y')
    old, mb.M = mb.M, M
    n, m = ((18, 9), (12, 6), (8, 4))[LOD]
    vs, fs, us, cs = [], [], [], []
    for j in range(m + 1):
        t = math.pi * j / m
        for i in range(n):
            p = 2 * math.pi * i / n
            x, y, z = math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), -math.cos(t)
            vs.append((rx * x, rx * .24 * y, rz * (z + 1)))
            us.append(uv(PLASTER, tri_wave(x + .3), tri_wave(z * .5 + .5)))
            k = .86 + .14 * (z + 1) / 2
            cs.append(tuple(q * k for q in tint))
    for j in range(m):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    mb.add(vs, fs, us, cs)
    if LOD == 0:
        for k in range(14):
            u, v = math.sin(k * 2.4) * .65, .25 + .11 * k
            for side in (-1, 1):
                y = side * rx * .24 * math.sqrt(max(0, 1 - u * u - (v - 1) ** 2))
                petal(mb, (u * rx, y, v * rz), (u * rx, y + side * .025, v * rz + .02), .022, (1.0, .92, .62))
    mb.M = old
    return M


def prickly_pear(mb, R):
    def grow(c, rx, rz, yaw, lean, depth):
        M = pad(mb, c, rx, rz, yaw, lean, R.choice((D_PAD, D_PAD, D_PAD_DARK)))
        if depth == 0:
            for k in (-1, 0, 1):
                p = M @ Vector((k * rx * .5, 0, rz * (1.96 - .22 * abs(k))))
                lathe(mb, p, [(.02, 0), (.052, .04), (.045, .11), (.012, .14)], PLASTER,
                      R.choice(((.95, .42, .12), (.86, .24, .14))), seg=(9, 6, 4))
            return
        for side in (-1, 1):
            p = M @ Vector((side * rx * .55, 0, rz * 1.72))
            grow(p, rx * .82, rz * .82, yaw + side * R.uniform(.2, .7), side * R.uniform(.35, .7), depth - 1)

    grow((0, 0, -.06), .27, .30, .2, .05, 2)
    grow((.34, .12, -.05), .18, .20, -.8, .45, 0)
    rubble(mb, R, 6, (-.6, .6, -.4, .4), .08, .18)
    base_grass(mb, R, .62, .45, 11)


def ivy_post(mb, R):
    log(mb, random.Random(R.random()), (0, 0, -.25), (.03, 0, 1.75), .10, .085, wob=.12)
    lashing(mb, R, (.02, 0, 1.46), .095, .12)
    for strand in range(3):
        last = Vector((.11 * math.cos(strand * 2.1), .11 * math.sin(strand * 2.1), 0))
        for i in range(1, 14):
            a = strand * 2.1 + i * .84
            p = Vector((.115 * math.cos(a), .115 * math.sin(a), i * .128 * (1 - .12 * strand)))
            tube(mb, [last, p], .008, (.36, .30, .14))
            last = p
            for side in (-1.5, -.5, .5, 1.5):
                if LOD == 2 and abs(side) > 1:
                    continue
                out = Vector((math.cos(a + side * .5), math.sin(a + side * .5), R.uniform(-.5, .4))).normalized()
                size = R.uniform(.075, .14) * (1.25 - i / 32)
                petal(mb, p, p + out * size, size * .8, R.choice(((.30, .48, .18), (.40, .56, .20), (.26, .40, .16))),
                      Vector((out.x, out.y, .3)))
    rubble(mb, R, 6, (-.35, .35, -.3, .3), .10, .22)
    base_grass(mb, R, .42, .38, 10)


def straw_pile(mb, R):
    """Paglia sparsa: cupola bassa di fili incrociati, ci si cammina sopra."""
    base_grass(mb, R, 1.0, .95, 12, (.10, .24))
    lathe(mb, (0, 0, -.04), [(.80, 0), (.52, .10), (.24, .21), (.02, .24)], PLASTER, (.62, .44, .21), seg=(16, 10, 8))
    count = (600, 230, 90)[LOD]
    for i in range(count):
        a, loose = R.uniform(0, 6.28), i % 6 == 0
        d = R.uniform(.85, 1.25) if loose else .95 * math.sqrt(R.random())
        low = i < count * .4                                                         # i fili di sotto restano in ombra
        h = max(.014, .24 * (1 - (d / .95) ** 2))
        p = Vector((d * math.cos(a), d * math.sin(a), h + (R.uniform(-.01, .01) if low else R.uniform(.01, .045))))
        t = R.uniform(0, 6.28)
        v = Vector((math.cos(t), math.sin(t), R.uniform(-.08, .12))) * R.uniform(.20, .46)
        side = Vector((-math.sin(t), math.cos(t), 0)) * R.uniform(.004, .007) * (1, 1.8, 3)[LOD]
        shade = R.uniform(.62, .84) if low else R.uniform(.78, 1.12)
        tint = tuple(min(1, c * shade) for c in (1.0, .84, .50))
        mb.add([p - v / 2 - side, p - v / 2 + side, p + v / 2 + side, p + v / 2 - side], [(0, 1, 2, 3), (3, 2, 1, 0)],
               [uv(PLASTER, .3, .3)] * 4, [tint] * 4, smooth=False)


def pear_fruit(mb, R):
    """Pere per la chioma di un albero da frutto (stesso guscio di orchard_fruit)."""
    def pear(c, s, tint):
        lathe(mb, c, [(s * .25, -s), (s * .85, -s * .6), (s * .9, -s * .1), (s * .45, s * .55), (s * .38, s * .95),
                      (s * .08, s * 1.15)], PLASTER, tint, seg=(8, 6, 4))

    for i in range(170):
        a, up = R.uniform(0, 6.28), R.uniform(-.75, .75)
        flat = math.sqrt(1 - up * up)
        d = R.uniform(.86, 1.02)
        c = (3.0 * flat * d * math.cos(a), 3.0 * flat * d * math.sin(a), 3.9 + 1.55 * up * d)
        size, tint = R.uniform(.085, .12), R.choice(((1.0, .86, .24), (.86, .84, .28), (1.0, .76, .20)))
        if LOD == 2 or (LOD == 1 and i % 2):
            continue
        pear(c, size, tint)
    for i in range(36):
        a, d = R.uniform(0, 6.28), R.uniform(.5, 3.0)
        if LOD < 2:
            pear((d * math.cos(a), d * math.sin(a), .07), R.uniform(.07, .10), (.92, .76, .22))
    for _ in range(12):
        a, d = R.uniform(0, 6.28), R.uniform(.7, 2.6)
        grass_clump(mb, R, d * math.cos(a), d * math.sin(a), 16, R.uniform(.2, .45), spread=.13, ears=False)


def ring(mb, c, radius, r, tint=D_ROPE, n=28):
    """Anello attorno all'asse X."""
    c = Vector(c)
    tube(mb, [c + Vector((0, radius * math.cos(a), radius * math.sin(a)))
              for a in (2 * math.pi * i / n for i in range(n + 1))], r, tint)


def rope_reel(mb, R):
    def wood(a, b, r):
        log(mb, random.Random(R.random()), a, b, r, r * .94, wob=.05)

    for x in (-.50, .50):
        wood((x, -.42, .05), (x, .42, .05), .055)                      # pattini
        wood((x, -.20, .06), (x, 0, .62), .048)
        wood((x, .20, .06), (x, 0, .62), .048)
    wood((-.55, -.30, .09), (.55, -.30, .09), .04)
    wood((-.66, 0, .60), (.66, 0, .60), .035)
    for x in (-.36, .36):                                             # flange
        for k in range(8 if LOD < 2 else 4):
            a = math.pi * k / (8 if LOD < 2 else 4)
            d = Vector((0, math.cos(a), math.sin(a))) * .34
            wood(Vector((x, 0, .60)) - d, Vector((x, 0, .60)) + d, .028)
        ring(mb, (x, 0, .60), .34, .032, (.62, .40, .18))
    turns = (30, 16, 8)[LOD]
    for i in range(turns):
        x = -.31 + .62 * i / (turns - 1)
        ring(mb, (x, 0, .60), .205 + .012 * (i % 2), .62 / turns * .55, n=(24, 16, 10)[LOD])
    wood((.66, 0, .60), (.66, 0, .40), .028)
    wood((.66, 0, .40), (.84, 0, .40), .032)
    pts = [Vector((.05, -.21, .60))]
    for i in range(1, 30):
        t = i / 29
        pts.append(Vector((.05 + .42 * math.sin(t * 5.5) * t,
                           -.21 - .75 * min(1, t * 1.6) + .28 * (1 - math.cos(t * 6.0)) * t,
                           max(.025, .60 * (1 - t * 2.6)))))
    tube(mb, pts, .016, D_ROPE)
    base_grass(mb, R, .72, .55, 9)


def bellows(mb, R):
    def bulb(z, half, tint, th=.05):
        """Una tavola a goccia: larga dietro (+x), stretta verso il becco."""
        n = (28, 18, 10)[LOD]
        outline = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x = .42 * math.cos(a) + .06
            y = half * math.sin(a) * (.62 + .38 * math.cos(a))
            outline.append((x, y))
        vs = [(x, y, z) for x, y in outline] + [(x, y, z + th) for x, y in outline] + [(.06, 0, z + th * 1.5),
                                                                                     (.06, 0, z - th * .5)]
        fs = []
        for i in range(n):
            j = (i + 1) % n
            fs += [(i, j, n + j, n + i), (n + i, n + j, 2 * n), (j, i, 2 * n + 1)]
        us = [uv(PLASTER, tri_wave(v[0] * 1.3 + .5), tri_wave(v[1] * 1.3 + v[2] + .5)) for v in vs]
        mb.add(vs, fs, us, [tint] * len(vs), smooth=False)

    bulb(.10, .30, (.55, .34, .16))
    for k in range(5):
        bulb(.15 + .032 * k, .275 - .03 * (k % 2), D_HIDE if k % 2 == 0 else (.42, .18, .09), .034)
    bulb(.31, .30, (.72, .34, .16))
    for i in range(20):
        a = 2 * math.pi * i / 20
        p = Vector((.40 * math.cos(a) + .06, .28 * math.sin(a) * (.62 + .38 * math.cos(a)), .365))
        lathe(mb, p, [(.014, 0), (.004, .014)], PLASTER, (.30, .24, .20), seg=(6, 5, 4))
    tube(mb, [(-.68, 0, .21), (-.58, 0, .21), (-.50, 0, .21), (-.36, 0, .21)], [.028, .044, .040, .088], (.34, .27, .22))
    for z0, z1 in ((.12, .08), (.34, .42)):
        log(mb, random.Random(R.random()), (.42, 0, z0 + .02), (.82, 0, z1), .032, .040, wob=.05)
    base_grass(mb, R, .62, .42, 9, (.10, .24))


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "dried_sunflowers": (dried_sunflowers, None, 211),
    "yarrow": (yarrow, None, 212),
    "prickly_pear": (prickly_pear, [((-.45, -.25, 0), (.45, .25, 1.2))], 213),
    "ivy_post": (ivy_post, [((-.14, -.14, 0), (.14, .14, 1.75))], 214),
    "straw_pile": (straw_pile, None, 215),
    "pear_fruit": (pear_fruit, None, 216),
    "rope_reel": (rope_reel, [((-.62, -.40, 0), (.70, .40, .95))], 217),
    "bellows": (bellows, [((-.45, -.30, 0), (.55, .30, .40))], 218),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "dettagli_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
