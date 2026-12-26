"""Riti e tessuti delle Pianure (tavole concept 129, 130, 131): cippo inciso, mucchio di confine, covone rituale,
banco delle offerte, stenditoio, tappeti, sacche e cuscini. In Blender, zero crediti (D-055).
Uso: python hollow_plains_rites.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_props.py (e, sotto, entry e roadside), lette e non modificate; atlante di hp_house_kit.
X = larghezza, Z in alto, -Y davanti. Misure in rites_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_props.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_props.py", "exec"), globals())

THATCH = K["THATCH"]
MADDER = (.62, .20, .08)        # rosso mattone dei tappeti e delle toppe
SAND = (.98, .72, .38)          # fondo ocra dei tessuti
LINEN = (1.0, .90, .68)
HEMP = (.86, .60, .30)          # corda e nappe
STITCH = (.24, .14, .08)
VIOLET = (.36, .28, .48)


# ---------- aiuti
def sheet(mb, P, nu, nv, col, region=None, two=None):
    """Griglia parametrica P(u, v) con un colore piatto per cella; `two` = scostamento della faccia di dietro."""
    r = region or CLOTH
    vs, cs, us, fs = [], [], [], []
    for j in range(nv):
        for i in range(nu):
            c = col((i + .5) / nu, (j + .5) / nv)
            k = len(vs)
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                vs.append(Vector(P(a / nu, b / nv)))
                us.append(uv(r, a / nu, b / nv))
                cs.append(tuple(min(1.0, q) for q in c))
            fs.append((k, k + 1, k + 2, k + 3))
    mb.add(vs, fs, us, cs)
    if two:
        mb.add([v + Vector(two) for v in vs], [f[::-1] for f in fs], us, cs)


def quad4(mb, pts, tint, region=None):
    r = region or CLOTH
    us = [uv(r, .2, .2), uv(r, .8, .2), uv(r, .8, .8), uv(r, .2, .8)]
    mb.add([Vector(p) for p in pts], [(0, 1, 2, 3)], us, [tint] * 4, smooth=False)


def cord(mb, pts, r, tint=HEMP):
    """Corda di canapa chiara (tubo sull'atlante del telo), con i trefoli segnati dall'ombra."""
    n = (6, 4, 3)[LOD]
    vs, cs, us, fs = [], [], [], []
    for k, p in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        sx = d.orthogonal().normalized() if abs(d.z) > .9 else d.cross(Vector((0, 0, 1))).normalized()
        sy = sx.cross(d)
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append(p + (sx * math.cos(a) + sy * math.sin(a)) * r)
            us.append(uv(CLOTH, i / n, (k % 5) / 5))
            shade = 1.0 if (i + k) % 2 else .74
            cs.append(tuple(min(1, c * shade) for c in tint))
    for k in range(len(pts) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    mb.add(vs, fs, us, cs)


def rope(mb, R, a, b, sag=.0, r=.028, turns=0):
    """Come la fune di entry, ma chiara come nelle tavole."""
    a, b = Vector(a), Vector(b)
    steps = (10, 6, 3)[LOD]
    cord(mb, [a.lerp(b, i / steps) - Vector((0, 0, sag * 4 * (i / steps) * (1 - i / steps)))
              for i in range(steps + 1)], r)


def lashing(mb, R, c, radius, height, coils=4):
    if LOD == 2:
        return
    seg = (12, 7)[LOD]
    for k in range(coils):
        z = c[2] + (k / coils - .5) * height
        cord(mb, [Vector((c[0] + radius * math.cos(6.283 * i / seg), c[1] + radius * math.sin(6.283 * i / seg),
                          z + .012 * math.sin(i))) for i in range(seg + 1)], .016)


def tassel(mb, R, top, length=.16, tint=HEMP):
    x, y, z = top
    lathe(mb, (x, y, z - length), [(length * .22, 0), (length * .15, length * .45), (length * .07, length * .72),
                                   (length * .12, length * .86), (.004, length)], CLOTH, tint, seg=(10, 7, 4))


def band(mb, R, c, rx, ry, turns=3, r=.022, gap=.040, power=1.0):
    """Giri di fune attorno a un corpo ovale (o squadrato con power < 1)."""
    if LOD == 2:
        turns = 1
    seg = (20, 12, 8)[LOD]
    for k in range(turns):
        z = c[2] + (k - (turns - 1) / 2) * gap
        pts = []
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg
            ca, sa = math.cos(a), math.sin(a)
            pts.append(Vector((c[0] + rx * math.copysign(abs(ca) ** power, ca),
                               c[1] + ry * math.copysign(abs(sa) ** power, sa), z + .012 * math.sin(a * 2 + k))))
        cord(mb, pts, r)


def peg_ring(mb, c, radius, tint=COPPER, thick=.012):
    """Anello di rame visto di fronte."""
    n = (12, 8, 6)[LOD]
    pts = [Vector((c[0] + radius * math.cos(6.283 * i / n), c[1], c[2] + radius * math.sin(6.283 * i / n)))
           for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        d = (q - p).normalized().cross(Vector((0, 1, 0))) * thick
        quad4(mb, [p - d, q - d, q + d, p + d], tint, IRON)


# ---------- 1. cippo inciso con nastro (tavola 129)
def carved_marker(mb, R):
    H, lean = 1.72, .42
    seed = R.uniform(0, 50)

    def half(t):
        w = .30 - .085 * t
        d = .21 - .06 * t
        if t > .84:
            k = math.sqrt(max(.05, 1 - ((t - .84) / .175) ** 2))
            w, d = w * k, d * k
        return w, d

    def P(u, t):
        a = 2 * math.pi * u
        ca, sa = math.cos(a), math.sin(a)
        w, d = half(t)
        k = 1 + .09 * n3(Vector((ca * 1.4, sa * 1.4, t * 3.2)), 1.0, seed)
        front = 1.0 if sa > -.5 else .35                # la faccia davanti resta quasi piana per l'incisione
        k = 1 + (k - 1) * front
        return Vector((-.16 + lean * t + w * k * math.copysign(abs(ca) ** .55, ca),
                       d * k * math.copysign(abs(sa) ** .55, sa), -.15 + (H + .15) * t))

    nu, nv = (28, 16, 9)[LOD], (20, 10, 5)[LOD]
    sheet(mb, P, nu, nv, lambda u, v: tuple(c * (.90 + .12 * n3(Vector((u * 9, v * 11, 0)), 1.0, seed))
                                            * (.78 + .22 * min(1, v * 4)) for c in (1.0, .96, .88)), STONES[13])
    mb.add([P(i / nu, 1.0) for i in range(nu)], [tuple(range(nu))],
           [uv(STONES[13], .5 + .4 * math.cos(i), .5 + .4 * math.sin(i)) for i in range(nu)], [CHALK_TOP] * nu)

    def front(x, z):
        t = (z + .15) / (H + .15)
        return Vector((-.16 + lean * t + x, -half(t)[1] - .006, z))

    def stroke(a, b, w=.046):
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        d = (b - a).normalized()
        s = Vector((-d.y, d.x, 0)) * w / 2
        a, b = a - d * w / 2, b + d * w / 2
        for off, tint, lift in ((0, (.24, .15, .10), 0), (.012, (1.0, .96, .84), .002)):
            off_v = Vector((off, -off, 0)) if off else Vector((0, 0, 0))
            narrow = s * (.35 if off else 1)
            pts = [a - narrow + off_v + (s if off else off_v * 0), b - narrow + off_v + (s if off else off_v * 0),
                   b + narrow + off_v + (s if off else off_v * 0), a + narrow + off_v + (s if off else off_v * 0)]
            quad4(mb, [front(p.x, p.y) - Vector((0, lift, 0)) for p in pts], tint, STONES[13])

    # la lettera antica: un gancio a squadra e un occhio sotto
    stroke((-.085, .66), (-.085, .99))
    stroke((-.085, .99), (.075, .99))
    stroke((.075, .99), (.075, .91))
    stroke((-.085, .84), (.01, .84))
    ring = [(.015 + .068 * math.cos(6.283 * i / 8), .62 + .072 * math.sin(6.283 * i / 8)) for i in range(9)]
    for a, b in zip(ring, ring[1:]):
        stroke(a, b, .036)
    stroke((.008, .62), (.022, .62), .044)

    t = (1.21 + .15) / (H + .15)
    w, d = half(t)
    cx = -.16 + lean * t
    band(mb, R, (cx, 0, 1.21), w * 1.05, d * 1.12, turns=4, r=.024, power=.6)
    # nodo, perla e nappa davanti; nastro rosso a destra
    rope(mb, R, (cx - w * .6, -d - .04, 1.20), (cx - w * .75, -d - .06, .93), r=.018)
    pot(mb, (cx - w * .75, -d - .06, .88), .035, .07, COPPER, IRON)
    tassel(mb, R, (cx - w * .75, -d - .06, .89), .22)
    x0 = cx + w
    pot(mb, (x0 + .03, -.05, 1.19), .035, .065, COPPER, IRON)
    for k, (dz, ln) in enumerate(((0.0, .42), (-.05, .24))):
        sheet(mb, lambda u, v: (x0 + u * ln, -.07 - .03 * k + .04 * math.sin(u * 7),
                                1.25 + dz - .16 * u * u + (v - .5) * .14 * (1 - .65 * u) + .02 * math.sin(u * 8)),
              (8, 5, 2)[LOD], 2, lambda u, v: RUST, two=(0, .008, 0))
    for x, y, s in ((.36, -.12, .30), (-.40, .08, .20), (.20, -.33, .14), (.48, .14, .17)):
        rock(mb, random.Random(R.random()), (x, y, s * .3), (s * 1.2, s, s * .85), CHALK, sq=3.4, chips=6,
             ground=0.0, n=(6, 3, 2))
    rubble(mb, R, 6, (-.6, .65, -.45, .35), .08, .16)
    base_grass(mb, R, .58, .44, 13, (.20, .50))


CHALK_TOP = (.98, .94, .86)


# ---------- 2. mucchio di confine legato (tavola 129)
def bound_cairn(mb, R):
    rock(mb, random.Random(R.random()), (0, 0, .24), (.98, .80, .66), (1.0, .95, .86), sq=2.6, chips=10, rough=.09,
         ground=0.0, n=(14, 7, 3))
    z = .50
    for w, h, dx in ((.80, .22, .02), (.70, .18, -.04), (.54, .17, .03), (.46, .15, -.02), (.33, .17, .03)):
        rock(mb, random.Random(R.random()), (dx, R.uniform(-.03, .03), z + h / 2), (w, w * .80, h * 1.12),
             R.choice(((1.0, .96, .88), (1.0, .92, .80), (.95, .93, .90))), sq=2.8, chips=6, rough=.07,
             n=(10, 5, 3), rot=Matrix.Rotation(R.uniform(-.09, .09), 4, 'Y'))
        z += h * .90
    band(mb, R, (0, 0, .64), .385, .315, turns=3, r=.024, power=.8)
    rope(mb, R, (.12, -.35, .65), (.15, -.42, .42), r=.018)
    peg_ring(mb, (.15, -.43, .37), .055)
    tassel(mb, R, (.15, -.43, .34), .22)
    sheet(mb, lambda u, v: (.27 + .13 * u + .03 * v, -.33 - .05 * v + .05 * u, .64 - .28 * v * (1 - .3 * u * v)
                            - .03 * u), 3, (5, 3, 2)[LOD], lambda u, v: RUST, two=(0, .008, 0))
    stone(mb, R, (-.34, -.44, .17), (.17, .10, .52), tint=(1.0, .94, .80), yaw=.3, tilt=.62)
    for x, y, s in ((.50, -.20, .26), (-.52, .05, .22), (.30, -.50, .15), (-.10, -.56, .12), (.52, .25, .18)):
        rock(mb, random.Random(R.random()), (x, y, s * .28), (s * 1.3, s, s * .7), CHALK, sq=3.4, chips=5,
             ground=0.0, n=(6, 3, 2))
    base_grass(mb, R, .68, .56, 14, (.20, .52))


# ---------- 3. covone rituale (tavola 130)
def ritual_sheaf(mb, R):
    for i in range(12):
        a = 2 * math.pi * i / 12
        stone(mb, R, (.56 * math.cos(a), .56 * math.sin(a), .06), (.28, .22, .17), yaw=a + 1.57, n=(5, 4, 2))
    prof = [(.50, .08), (.40, .34), (.27, .66), (.185, .92), (.165, 1.06), (.19, 1.20), (.20, 1.28), (.05, 1.30)]
    lathe(mb, (0, 0, 0), prof, THATCH, (.90, .62, .28), seg=(28, 16, 9))

    def radius(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z <= z1:
                return lerp(r0, r1, max(0, (z - z0) / (z1 - z0)))
        return prof[-1][0]

    straws = ((1.0, .78, .36), (.95, .68, .28), (1.0, .86, .50), (.80, .52, .20))
    for i in range((190, 70, 26)[LOD]):                     # steli in rilievo, gonna e ciuffo
        a = R.uniform(0, 6.28)
        z0 = R.uniform(.09, .30) if i % 3 else R.uniform(.35, .7)
        z1 = min(1.0, z0 + R.uniform(.45, .8))
        w = (.010, .017, .030)[LOD]
        pts = []
        for z in (z0, (z0 + z1) / 2, z1):
            q = radius(z) + .012
            pts.append((Vector((q * math.cos(a), q * math.sin(a), z)), Vector((-math.sin(a), math.cos(a), 0)) * w))
        tint = R.choice(straws)
        for (p, s), (q, t) in zip(pts, pts[1:]):
            quad4(mb, [p - s, p + s, q + t, q - t], tint, THATCH)
    for i in range((150, 60, 22)[LOD]):                     # spighe in alto
        a, d = R.uniform(0, 6.28), math.sqrt(R.random())
        base = Vector((.18 * d * math.cos(a), .18 * d * math.sin(a), 1.14))
        lean = d * R.uniform(.30, .75)
        ln = R.uniform(.48, .80) * (1.12 - .2 * d)
        top = base + Vector((math.cos(a) * lean, math.sin(a) * lean, 1.0)).normalized() * ln
        stalk(mb, base, top, (.008, .013, .024)[LOD], 3)
        ear(mb, top, (top - base).normalized(), R.uniform(.16, .23), (.036, .045, .06)[LOD], 3, LOD == 0)
    for i in range((22, 10, 5)[LOD]):                       # foglie lunghe piegate
        blade(mb, random.Random(R.random()), (R.uniform(-.12, .12), R.uniform(-.12, .12), 1.25),
              R.uniform(.45, .70), (.03, .045, .07)[LOD], R.uniform(.6, 1.1), R.uniform(0, 6.28), 1, .8)
    band(mb, R, (0, 0, 1.00), .205, .205, turns=4, r=.028, gap=.056)
    band(mb, R, (0, 0, .15), .50, .50, turns=1, r=.030)
    rope(mb, R, (-.02, -.23, .98), (-.04, -.38, .48), r=.018)
    tassel(mb, R, (-.04, -.39, .50), .24)
    rope(mb, R, (.10, -.22, .96), (.12, -.30, .80), r=.012)
    c = Vector((.12, -.315, .66))                           # targa di rame a rombo
    for off, k, tint in ((0, 1.0, (.46, .14, .04)), (-.008, .76, (.82, .34, .10))):
        o = Vector((0, off, 0))
        quad4(mb, [c + o + Vector((0, 0, -.16 * k)), c + o + Vector((.13 * k, 0, 0)),
                   c + o + Vector((0, 0, .16 * k)), c + o + Vector((-.13 * k, 0, 0))], tint, CLOTH)
    base_grass(mb, R, .72, .72, 14, (.20, .55))


# ---------- 4. banco delle offerte con tettoia (tavola 130)
def offering_stall(mb, R):
    for x in (-.66, .66):
        wood(mb, R, (x, .14, -.2), (x, .14, 2.12), .085, .07)
        wood(mb, R, (x, .14, 1.62), (x * .55, .14, 2.02), .050)
        wood(mb, R, (x, .10, .50), (x, -.34, .84), .045)
        lashing(mb, R, (x, .14, 1.98), .092, .15)
        lashing(mb, R, (x, .14, .86), .095, .14)
        stone(mb, R, (x, -.02, .05), (.30, .26, .17), yaw=R.uniform(-.3, .3), n=(5, 3, 2))
    wood(mb, R, (-.86, .14, 2.08), (.86, .14, 2.08), .065)
    tilt = .30                                              # falda unica, piu' bassa davanti
    rot = Matrix.Rotation(tilt, 4, 'X')
    for row, (y, z) in enumerate(((.26, 2.29), (-.06, 2.20), (-.38, 2.12))):
        x = -.90
        while x < .86:
            w = min(R.uniform(.20, .30), .92 - x)
            board(mb, R, (x + w / 2, y + R.uniform(-.02, .02), z - .008 * row), (w * .96, .40, .040), rot=rot, long=1)
            x += w
    wood(mb, R, (-.94, .46, 2.38), (.94, .46, 2.38), .045)
    for x in (-.60, .60):
        wood(mb, R, (x, -.52, 2.07), (x, .42, 2.34), .030)
    for k, y in enumerate((-.34, -.12, .10)):               # piano
        board(mb, R, (R.uniform(-.015, .015), y, .875), (1.66, .215, .065))
    # tovaglia: sul piano e giu' davanti, orlo rosso e frange
    def over(u, v):
        x = -.20 + .92 * u
        if v < .35:
            return (x, .02 - .47 * v / .35, .915)
        t = (v - .35) / .65
        return (x, -.462 - .015 * math.sin(u * 15) * t, .915 - .50 * t - .02 * math.sin(u * 8) * t)
    sheet(mb, over, (14, 8, 4)[LOD], (16, 9, 5)[LOD],
          lambda u, v: MADDER if .82 < v < .94 else tuple(c * (.94 + .06 * math.sin(u * 15)) for c in LINEN))
    for i in range((15, 8, 0)[LOD]):
        u = (i + .5) / (15, 8, 1)[LOD]
        x, y, z = over(u, 1.0)
        quad4(mb, [(x - .016, y, z), (x - .004, y, z - .09), (x + .004, y, z - .09), (x + .016, y, z)], LINEN)
    # pani: pagnotta incisa, filoncino dietro, panino davanti
    board(mb, R, (-.36, -.12, .935), (.52, .42, .035))

    def loaf(c, rx, h, tint):
        lathe(mb, c, [(rx * .80, 0), (rx, h * .28), (rx * .90, h * .66), (rx * .55, h * .92), (.005, h)],
              PLASTER, tint, seg=(20, 12, 7))

    loaf((-.40, -.14, .95), .19, .18, (.84, .48, .18))
    for dx in (-.07, .03):
        quad4(mb, [(-.40 + dx, -.22, 1.128), (-.40 + dx + .025, -.22, 1.128), (-.40 + dx + .11, -.08, 1.136),
                   (-.40 + dx + .085, -.08, 1.136)], (1.0, .80, .46), PLASTER)
    loaf((-.14, .06, .91), .14, .15, (.88, .54, .22))
    loaf((-.14, -.27, .915), .085, .085, (.95, .64, .28))
    # ciotola di rame con le uova
    lathe(mb, (.34, -.08, .915), [(.07, 0), (.17, .04), (.22, .12), (.235, .14), (.20, .135), (.14, .06), (.01, .05)],
          PLASTER, (.80, .36, .14), seg=(24, 14, 8))
    for k, (x, y, z) in enumerate(((-.09, -.02, .0), (.0, -.08, .0), (.09, -.01, .0), (-.02, .06, .0),
                                   (.07, .08, .0), (.01, .0, .035))):
        lathe(mb, (.34 + x, -.08 + y, 1.00 + z), [(.012, 0), (.042, .025), (.038, .058), (.006, .082)], PLASTER,
              LINEN, seg=(10, 8, 5))
    rope(mb, R, (.70, -.45, 2.07), (.70, -.45, 1.66), r=.014)
    tassel(mb, R, (.70, -.45, 1.70), .26, (1.0, .72, .30))
    band(mb, R, (.70, -.45, 2.10), .045, .045, turns=2, r=.014)
    base_grass(mb, R, 1.0, .58, 14, (.20, .48))


# ---------- 5. stenditoio di abiti rattoppati (tavola 131)
def patched_washing(mb, R):
    for x in (-1.75, 1.75):
        wood(mb, R, (x * 1.02, 0, -.2), (x, 0, 1.95), .07, .055)
        lashing(mb, R, (x, 0, 1.82), .075, .11)
        rubble(mb, R, 3, (x - .2, x + .2, -.2, .2), .12, .22)

    def line(x):
        return 1.83 - .11 * (1 - (x / 1.75) ** 2)

    pts = [-1.75 + 3.5 * i / 10 for i in range(11)]
    for a, b in zip(pts, pts[1:]):
        rope(mb, R, (a, 0, line(a)), (b, 0, line(b)), r=.015)

    def tunic(cx, w, h, tint, patch_tint, phase):
        top = line(cx) - .02
        dark = tuple(c * .80 for c in tint)

        def edge(v):                                       # mezza larghezza del corpo, svasata in basso
            return w * (.40 + .12 * v * v)

        def P(u, v, off=0.0):
            x = cx + (u * 2 - 1) * edge(v)
            neck = .11 * max(0, 1 - abs(u - .5) / .14) * max(0, 1 - v * 7)
            hem = .035 * math.sin(u * 23 + phase) * v ** 6
            return (x, -.02 + .045 * math.sin(u * 8 + phase) * v + off,
                    line(x) * (1 - v) + (top - .02) * v - h * v - neck + hem)

        def shade(u, v):
            k = .90 + .12 * math.sin(u * 8 + phase + 1.3) * v
            return tuple(c * k for c in tint)

        sheet(mb, P, (10, 6, 4)[LOD], (10, 6, 3)[LOD], shade, two=(0, .012, 0))
        for s in (-1, 1):                                  # maniche corte, in giu' verso l'esterno
            def S(u, v, s=s):
                x0 = cx + s * w * .355
                z0 = line(x0) - .03
                return (x0 + s * (u * w * .34 + v * w * .06 * (1 - u)), -.025 + .006 * s,
                        z0 - u * .15 - v * (.31 - .08 * u))
            sheet(mb, S if s > 0 else (lambda u, v, S=S: S(u, v)), 3, 3, lambda u, v: dark if u > .85 else tint,
                  two=(0, .012, 0))
        for u, v, s in ((.30, .44, .20), (.70, .76, .15)):
            u += .04 * math.sin(phase)
            for off in (-.012, .024):
                side = -1 if off < 0 else 1                 # ogni toppa guarda in fuori, non la stoffa
                sheet(mb, lambda a, b: P(u + side * (a - .5) * s * 1.3, v + (b - .5) * s, off), 2, 2,
                      lambda a, b: patch_tint)
            if LOD == 0:
                for k in range(4):
                    for du, dv in ((-.5 + k / 3, -.5), (-.5 + k / 3, .5), (-.5, -.5 + k / 3), (.5, -.5 + k / 3)):
                        p = Vector(P(u + du * s * 1.3, v + dv * s, -.017))
                        quad4(mb, [p + Vector(q) for q in ((-.012, 0, -.004), (.012, 0, -.004), (.012, 0, .006),
                                                           (-.012, 0, .006))], STITCH)
        for s in (-.30, .30):
            x = cx + s * w
            board(mb, R, (x, -.025, line(x) + .0), (.028, .035, .11), long=2)

    tunic(-1.05, .80, .78, SAND, MADDER, .4)
    tunic(.02, .86, .95, LINEN, MADDER, 2.1)
    tunic(1.08, .80, .80, (.68, .25, .10), SAND, 3.7)
    base_grass(mb, R, 1.9, .42, 16, (.18, .42))


# ---------- 6. tappeti stesi e arrotolati (tavola 131), calpestabili
def rug(mb, R, c, w, d, yaw, z, style):
    """style: 0 rombi, 1 greca a scalini, 2 fasce spezzate."""
    M = Matrix.Translation((c[0], c[1], z)) @ Matrix.Rotation(yaw, 4, 'Z')
    seed = R.uniform(0, 30)

    def P(u, v):
        return M @ Vector(((u - .5) * w, (v - .5) * d, .006 * n3(Vector((u * 4, v * 4, seed)), 1.0, 2.0)))

    def col(u, v):
        x, y = (u - .5) * w, (v - .5) * d
        ex, ey = w / 2 - abs(x), d / 2 - abs(y)
        e = min(ex, ey)
        if e < .05:
            base = MADDER
        elif e < .11:
            base = SAND
        elif e < .16:
            base = MADDER
        elif style == 0:
            q = abs(x) / (w * .40) + abs(y) / (d * .46)
            base = VIOLET if q < .22 else MADDER if q < .48 else LINEN if q < .68 else MADDER if q < .92 else SAND
        elif style == 1:
            step = round(math.asin(math.sin(x * 11)) * 2) / 2 * .075
            k = int((y + step + 2) / .115)
            base = (MADDER, SAND, LINEN, MADDER, SAND)[k % 5]
        else:
            k = int((abs(x) + .09 * (int((y + 3) / .13) % 2) + .02) / .14)
            base = VIOLET if (k == 3 and abs(y) < .12) else (LINEN, MADDER, SAND, MADDER)[k % 4]
        return tuple(min(1, j * (.93 + .09 * n3(Vector((x * 9, y * 9, seed)), 1.0, 5.0))) for j in base)

    nu = max(4, int(w / (.045, .085, .2)[LOD]))
    nv = max(4, int(d / (.045, .085, .2)[LOD]))
    sheet(mb, P, nu, nv, col)
    for side in (0, 1):                                    # bordo spesso e frange sui due capi
        sheet(mb, lambda a, b: P(side, a if side else 1 - a) - Vector((0, 0, b * .03)), 6, 1, lambda a, b: MADDER)
        sheet(mb, lambda a, b: P(a if not side else 1 - a, side) - Vector((0, 0, b * .03)), 6, 1,
              lambda a, b: MADDER)
        n = int(d / (.065, .13, 1)[LOD]) if LOD < 2 else 0
        for i in range(n):
            p = P(side, (i + .5) / n)
            out = M.to_3x3() @ Vector(((1 if side else -1) * R.uniform(.07, .11), R.uniform(-.015, .015), 0))
            s = M.to_3x3() @ Vector((0, .016, 0))
            pts = [p - s, p + out - s * .4 - Vector((0, 0, .012)), p + out + s * .4 - Vector((0, 0, .012)), p + s]
            quad4(mb, pts if side else pts[::-1], HEMP)


def rug_roll(mb, R, c, length, radius, yaw):
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z')
    n = (24, 14, 8)[LOD]

    def P(u, v):
        a = 2 * math.pi * v
        r = radius * (1 + .04 * math.sin(u * 17) + .05 * v)
        return M @ Vector(((u - .5) * length, r * math.cos(a), r * math.sin(a) * .92))

    def col(u, v):
        e = min(u, 1 - u) * length
        k = abs((u - .5) * length) / .11 + abs(math.asin(math.sin(v * 2 * math.pi * 3))) / 1.3
        base = MADDER if e < .06 else SAND if e < .12 else (MADDER, LINEN, SAND)[int(k) % 3]
        return tuple(j * (.95 if .3 < v < .7 else 1.0) for j in base)

    sheet(mb, P, (22, 12, 6)[LOD], n, col)
    for side in (-1, 1):                                   # testate con la spirale
        x = side * length / 2
        rings = (7, 4, 2)[LOD]
        for k in range(rings):
            r0, r1 = radius * k / rings, radius * 1.02 * (k + 1) / rings
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                tint = (MADDER, LINEN)[int(k + i / n * 2) % 2]
                pts = [M @ Vector((x, r * math.cos(a), r * math.sin(a) * .92))
                       for r, a in ((r0 or .004, a0), (r1, a0), (r1, a1), (r0 or .004, a1))]
                quad4(mb, pts if side > 0 else pts[::-1], tint)


def floor_rugs(mb, R):
    rug(mb, R, (-.55, .28), 1.55, 1.25, .12, .030, 0)
    rug(mb, R, (.05, -.55), 1.75, .85, .34, .044, 1)
    rug(mb, R, (.92, -.08), 1.00, .95, -.28, .022, 2)
    rug_roll(mb, R, (.42, .80, .15), 1.02, .15, -.20)
    rug_roll(mb, R, (.98, .42, .14), .90, .135, -.55)
    for x, y in ((-1.45, -.35), (-1.25, 1.02), (-.2, 1.10), (1.55, .45), (1.55, -.60), (.75, -1.05), (-.95, -.90),
                 (1.05, .95)):
        grass_clump(mb, R, x, y, 14, R.uniform(.14, .30), spread=.08, ears=R.random() < .3)


# ---------- 7. sacche e cuscino (tavola 131)
def sack(mb, R, c, rx, ry, h, tint, patch_tint, yaw=0.0, patches=2, loop=False):
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z')
    seed = R.uniform(0, 40)
    prof = [(0, .70), (.06, .94), (.24, 1.04), (.48, .98), (.66, .82), (.77, .52), (.83, .24), (.87, .18),
            (.93, .28), (1.0, .34)]

    def S(a, t, out=1.0):
        for (z0, k0), (z1, k1) in zip(prof, prof[1:]):
            if t <= z1:
                k = lerp(k0, k1, (t - z0) / (z1 - z0))
                break
        else:
            k = prof[-1][1]
        ca, sa = math.cos(a), math.sin(a)
        wr = 1 + .06 * n3(Vector((ca * 2, sa * 2, t * 4)), 1.0, seed)
        if t > .8:
            wr += .16 * math.sin(a * 7 + seed) * min(1, (t - .8) * 8)
        return M @ Vector((rx * k * wr * out * math.copysign(abs(ca) ** .85, ca),
                           ry * k * wr * out * math.copysign(abs(sa) ** .85, sa), h * t - .02))

    nu, nv = (26, 15, 9)[LOD], (20, 12, 8)[LOD]
    sheet(mb, lambda u, v: S(2 * math.pi * u, v), nu, nv,
          lambda u, v: tuple(j * (.86 + .14 * min(1, v * 3.5)) * (1 + .05 * ((int(u * 26) + int(v * 20)) % 2 - .5))
                             for j in tint))
    ctr = M @ Vector((0, 0, h * .96))
    for i in range(nu):                                     # bocca chiusa
        a0, a1 = 2 * math.pi * i / nu, 2 * math.pi * (i + 1) / nu
        quad4(mb, [ctr, S(a0, 1.0), S(a1, 1.0), ctr], tuple(j * .6 for j in tint))
    zc = h * .85 - .02
    p = M @ Vector((0, 0, zc))
    band(mb, R, (p.x, p.y, p.z), rx * .24, ry * .24, turns=2, r=.018, gap=.032)
    rope(mb, R, S(-math.pi / 2 + .2, .84, 1.15), S(-math.pi / 2 + .45, .62, 1.10), r=.012)
    tassel(mb, R, tuple(S(-math.pi / 2 + .45, .63, 1.12)), .12)
    if loop:
        q = M @ Vector((0, 0, h + .07))
        peg_ring(mb, (q.x, q.y, q.z), .085, HEMP, .018)
    for k, (da, t, sa, st, ptint) in enumerate(((-.42, .42, .62, .22, patch_tint), (.50, .24, .50, .17, LINEN)
                                                )[:patches]):
        a = -math.pi / 2 + da
        sheet(mb, lambda u, v: S(a + (u - .5) * sa, t + (v - .5) * st, 1.022), 4, 4, lambda u, v: ptint)
        if LOD == 0:
            for i in range(5):
                for u, v in ((i / 4, 0), (i / 4, 1), (0, i / 4), (1, i / 4)):
                    aa, tt = a + (u - .5) * sa, t + (v - .5) * st
                    quad4(mb, [S(aa - .03, tt - .006, 1.033), S(aa + .03, tt - .006, 1.033),
                               S(aa + .03, tt + .006, 1.033), S(aa - .03, tt + .006, 1.033)], STITCH)


def cushion(mb, R, c, w, d, th, tint, patch_tint, rot):
    M = Matrix.Translation(Vector(c)) @ rot

    def S(u, v, top):
        x, y = u * 2 - 1, v * 2 - 1
        puff = max(0, (1 - x ** 4) * (1 - y ** 4)) ** .5
        pin = 1 - .09 * (1 - x * x) * y * y
        pinx = 1 - .09 * (1 - y * y) * x * x
        return M @ Vector((x * w / 2 * pinx, y * d / 2 * pin, top * th / 2 * puff + .006 * top))

    def weave(u, v):
        return tuple(j * (1.0 if (int(u * 18) + int(v * 14)) % 2 else .86) for j in tint)

    n = (18, 10, 6)[LOD]
    sheet(mb, lambda u, v: S(u, v, 1), n, n, weave)
    sheet(mb, lambda u, v: S(1 - u, v, -1), n, n, weave)
    sheet(mb, lambda u, v: S(.62 + .28 * u, .52 + .32 * v, 1) + M.to_3x3() @ Vector((0, 0, .008)), 4, 4,
          lambda u, v: patch_tint)
    tassel(mb, R, tuple(M @ Vector((-w / 2 - .02, -d / 2 - .02, .08))), .16)


def cushions_sacks(mb, R):
    sack(mb, R, (-.62, .06, 0), .29, .25, .98, (.74, .64, .46), MADDER, yaw=.1)
    sack(mb, R, (-.05, -.04, 0), .27, .24, .72, LINEN, MADDER, yaw=-.15, patches=1)
    sack(mb, R, (.66, .18, 0), .27, .24, .86, (.56, .40, .26), SAND, yaw=-.35, patches=2, loop=True)
    cushion(mb, R, (.33, -.40, .17), .66, .48, .28, (.58, .28, .16), LINEN,
            Matrix.Rotation(.22, 4, 'Z') @ Matrix.Rotation(.20, 4, 'X'))
    rope(mb, R, (-.55, -.42, .02), (-.28, -.55, .02), r=.014)
    base_grass(mb, R, 1.02, .66, 15, (.14, .34))


# ---------- 8. sacche appese a un'asta (tavola 131)
def hanging_bags(mb, R):
    for x in (-.85, .85):
        wood(mb, R, (x * 1.03, .02, -.2), (x, .02, 1.90), .065, .050)
        lashing(mb, R, (x, .02, 1.72), .070, .12)
        rubble(mb, R, 4, (x - .2, x + .2, -.2, .22), .12, .24)
    wood(mb, R, (-1.05, -.04, 1.73), (1.05, -.04, 1.77), .048, .042, wob=.22)

    def hang(x, z):
        band(mb, R, (x, -.04, 1.75), .056, .056, turns=1, r=.016)
        rope(mb, R, (x, -.095, 1.75), (x, -.095, z), r=.012)

    hang(-.58, 1.47)
    sack(mb, R, (-.58, -.10, 1.05), .18, .14, .46, SAND, MADDER, patches=1)
    hang(-.18, 1.46)
    sack(mb, R, (-.18, -.09, .72), .12, .10, .76, LINEN, MADDER, yaw=.3, patches=0)
    hang(.17, 1.58)                                        # fagotto di stoffa rossa
    lathe(mb, (.17, -.10, 1.24), [(.01, 0), (.075, .08), (.095, .16), (.03, .30), (.055, .36), (.01, .38)], CLOTH,
          MADDER, seg=(12, 8, 5))
    for s in (-1, 1):                                      # bisaccia a tracolla
        rope(mb, R, (.52, -.095, 1.76), (.52 + s * .17, -.10, 1.18), r=.013)
    cushion(mb, R, (.52, -.11, .99), .42, .44, .17, (.90, .60, .26), (.90, .60, .26), Matrix.Rotation(1.5708, 4, 'X'))
    sheet(mb, lambda u, v: (.31 + .42 * u, -.215 - .012 * math.sin(math.pi * u),
                            1.215 - v * (.17 - .05 * (2 * u - 1) ** 2)), 8, 4,
          lambda u, v: (.76, .46, .18) if v > .86 else (.98, .70, .34), two=(0, .008, 0))
    peg_ring(mb, (.52, -.235, 1.02), .035)
    for x, z in ((.78, 1.40), (-.40, 1.05), (.36, .80)):   # pesi e nappe
        rope(mb, R, (x, -.09, 1.73), (x, -.09, z), r=.008)
        pot(mb, (x, -.09, z - .11), .045, .11, (.34, .24, .20), IRON)
    rope(mb, R, (.93, -.09, 1.76), (.93, -.09, 1.02), r=.012)
    tassel(mb, R, (.93, -.09, 1.05), .22)
    base_grass(mb, R, 1.05, .40, 13, (.18, .45))


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "carved_marker": (carved_marker, [((-.45, -.22, 0), (.20, .22, .8)), ((-.22, -.20, .8), (.46, .20, 1.7))], 281),
    "bound_cairn": (bound_cairn, box(.90, .76, 1.3), 283),
    "ritual_sheaf": (ritual_sheaf, box(1.0, 1.0, 1.3), 293),
    "offering_stall": (offering_stall, [((-.76, .04, 0), (-.56, .24, 2.1)), ((.56, .04, 0), (.76, .24, 2.1)),
                                        ((-.83, -.45, .55), (.83, .22, .92))], 307),
    "patched_washing": (patched_washing, [((-1.85, -.1, 0), (-1.65, .1, 1.95)), ((1.65, -.1, 0), (1.85, .1, 1.95))],
                        311),
    "floor_rugs": (floor_rugs, None, 313),
    "cushions_sacks": (cushions_sacks, [((-.92, -.22, 0), (.93, .42, .72)), ((.0, -.64, 0), (.66, -.22, .28))], 317),
    "hanging_bags": (hanging_bags, box(1.9, .34, 1.8), 331),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "rites_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
