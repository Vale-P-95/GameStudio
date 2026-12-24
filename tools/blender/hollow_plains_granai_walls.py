"""Muri e steccati del cortile dei granai (tavola di dettaglio hollow-plains-dettagli 5), in Blender, zero crediti
(D-055): graticcio di rami, muro intonacato rotto col cannicciato a vista, steccato alto di assi, portone di assi fra
due stipiti di pietra, tettoia a mensola col tetto di paglia.
Uso: python hollow_plains_granai_walls.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_granai.py (lette, non modificate), atlante di hp_house_kit: nessuna texture nuova.
Moduli di circa 3 m lungo X, Z in alto, -Y davanti. Misure in granai_walls_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_granai.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_granai.py", "exec"), globals())

OAK = (1.0, .86, .66)
MUD = (.92, .66, .40)
CREAM = (1.16, 1.12, 1.04)


# ---------- pezzi comuni
def tube(mb, R, pts, r0, r1, tint=.9):
    """Ramo sottile lungo i punti dati (per i vimini: poche facce, percorso esatto)."""
    n = (6, 4, 3)[LOD]
    region = R.choice(WOODS)
    vs, us, cs, fs = [], [], [], []
    last = len(pts) - 1
    run = 0.0
    for k, p in enumerate(pts):
        axis = (pts[min(k + 1, last)] - pts[max(k - 1, 0)]).normalized()
        side = axis.cross(Vector((0, 1, 0))).normalized() if abs(axis.y) < .9 else Vector((1, 0, 0))
        other = side.cross(axis)
        rad = r0 + (r1 - r0) * k / last
        run += (p - pts[max(k - 1, 0)]).length
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            vs.append(p + (side * math.cos(a) + other * math.sin(a)) * rad)
            v = i / n * 2
            us.append(uv(region, (run / 2.2) % 1, .06 + .88 * (v if v <= 1 else 2 - v)))
            cs.append(tuple(tint * j for j in OAK))
    m = n + 1
    for k in range(last):
        for i in range(n):
            f = (k * m + i, (k + 1) * m + i, (k + 1) * m + i + 1, k * m + i + 1)
            fs.append(f)
    mb.add(vs, fs, us, cs)


def footing(mb, R, x0, x1, depth, h=.22, y=0.0):
    """Fila di pietre di fondazione."""
    x = x0
    while x < x1 - .05:
        w = min(R.uniform(.30, .55), x1 - x)
        stone(mb, R, (x + w / 2, y + R.uniform(-.02, .02), h / 2 - .04), (w * 1.02, depth * R.uniform(.9, 1.1), h),
              tint=R.choice((WARM, CHALK, WARM)), yaw=R.uniform(-.08, .08), n=(5, 3, 2))
        x += w


def meadow(mb, R, half, front, back, count=18):
    """Erba dorata e sassi ai due lati del modulo."""
    for i in range(count):
        x = -half + 2 * half * (i + R.uniform(.2, .8)) / count
        y = (front if i % 2 else back) * R.uniform(.9, 1.5)
        grass_clump(mb, R, x, y, 14, R.uniform(.14, .40), spread=.09, ears=i % 4 == 0)
    pebbles(mb, R, 20, (-half, half, front * 2.0, back * 2.0), tint=WARM)


def stud(mb, R, p, s=.055):
    if LOD < 2:
        rock(mb, random.Random(R.random()), p, (s, s * .7, s), (.30, .24, .22), chips=0, rough=.01,
             region=K["IRON"], n=(3, 2, 2))


def iron(mb, a, b, y, width=.055):
    """Bandella di ferro piatta fra due punti (x, z) sulla faccia a quota y."""
    a, b = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
    d = (b - a).normalized()
    s = Vector((-d.z, 0, d.x)) * width / 2
    K["quad"](mb, [tuple(a - s), tuple(b - s), tuple(b + s), tuple(a + s)], K["IRON"], .8)


# ---------- 1. graticcio di rami intrecciati
def wattle(mb, R):
    r = random.Random(R.random())
    posts = [-1.45, -.92, -.36, .22, .80, 1.42]
    heights = [1.42, 1.08, 1.16, 1.60, 1.34, 1.82]
    for i, (x, h) in enumerate(zip(posts, heights)):
        forked = i in (0, 3, 5)
        thick = .065 if forked else .042
        lean = R.uniform(-.05, .05)
        top = Vector((x + lean, 0, h))
        log(mb, r, (x, 0, -.15), top, thick, thick * .80, wob=.20)
        if forked:                                                       # punta a forcella
            for s, ln in ((-1, .24), (1, .19)):
                log(mb, r, top - Vector((0, 0, .06)), top + Vector((s * .10, R.uniform(-.02, .02), ln)),
                    thick * .66, thick * .42, wob=.14)
    rows = (20, 15, 8)[LOD]
    steps = (34, 18, 10)[LOD]
    for k in range(rows):
        t = k / (rows - 1)
        phase = 1 if k % 2 else -1
        x0, x1 = -1.52 - R.uniform(0, .08), 1.52 + R.uniform(0, .08)
        pts = []
        wob = R.uniform(0, 6.3)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i / steps
            j = 0
            while j < len(posts) - 2 and x > posts[j + 1]:
                j += 1
            u = (x - posts[j]) / (posts[j + 1] - posts[j])
            y = .072 * phase * math.cos(math.pi * (j + u))
            z = .13 + t * (.86 + .26 * (x + 1.5) / 3) + .022 * math.sin(x * 4 + wob) + .012 * math.sin(x * 11 + k)
            pts.append(Vector((x, y, z)))
        rad = R.uniform(.027, .035) * (1, 1.15, 1.6)[LOD]
        tube(mb, R, pts, rad, rad * .75, tint=R.uniform(.72, 1.02))
    meadow(mb, R, 1.55, -.20, .20)


WATTLE_BOXES = [aabb((-1.53, -.11, 0), (1.53, .11, 1.30))]


# ---------- 2. muro intonacato in rovina col cannicciato a vista
def profile(z, table):
    for (z0, a), (z1, b) in zip(table, table[1:]):
        if z <= z1:
            return a + (b - a) * max(0, z - z0) / (z1 - z0)
    return table[-1][1]


def slab(mb, R, table, z0, z1, thick, tint, region, top=None, jag=.07, x0=-1.45):
    """Lastra di muro da x0 al bordo rotto `table` (z, x); due facce, bordo destro e testa."""
    nx, nz = (14, 8, 4)[LOD], (20, 12, 6)[LOD]
    sd = R.uniform(0, 50)
    front, back, us, cs = [], [], [], []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        right = profile(z, table) + jag * n3((z * 3, 1, sd), 1.7, 3) * 1.6
        for i in range(nx + 1):
            u = i / nx
            x = x0 + (right - x0) * u
            zz = z + (top(x) - z1) * (j / nz) ** 3 if top else z
            bump = .018 * n3((x * 2, zz * 2, sd), 1.4, 7)
            wide = thick / 2 * (1 + .14 * max(0, 1 - zz / z1))
            front.append(Vector((x, -wide + bump, zz)))
            back.append(Vector((x, wide + bump, zz)))
            us.append(uv(region, tri_wave((x + sd) / 2.4), .06 + .86 * max(0, zz) / 2.5))
            shade = (.70 + .30 * min(1, max(0, zz) / .7)) * (1 + .08 * n3((x, zz, 0), 2.1, 5))
            cs.append(tuple(c * shade for c in tint))
    m = nx + 1
    faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(nz) for i in range(nx)]
    mb.add(front, faces, us, cs)
    mb.add(back, [f[::-1] for f in faces], us, cs)

    def strip(ids, flip):
        vs = [front[i] for i in ids] + [back[i] for i in ids]
        k = len(ids)
        fs = [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)]
        ss = [uv(region, tri_wave(i / 6), .1 + .1 * (i // k)) for i in range(2 * k)]
        mb.add(vs, [f[::-1] for f in fs] if flip else fs, ss,
               [tuple(c * .80 for c in cs[i]) for i in ids] * 2, smooth=False)

    strip([j * m + nx for j in range(nz + 1)], True)        # bordo rotto
    strip([nz * m + i for i in range(m)], False)            # testa
    strip([j * m for j in range(nz + 1)], False)            # fianco sinistro


def plaster_ruin(mb, R):
    r = random.Random(R.random())
    # anima di fango, piu' larga dell'intonaco, e intonaco a calce in due fogli davanti e dietro
    slab(mb, R, [(0, 1.25), (.35, 1.05), (.65, .50), (1.0, .0), (1.5, -.12), (2.25, .14)], -.1, 2.20, .30, MUD,
         PLASTER, jag=.10)
    slab(mb, R, [(0, -.35), (.5, -.55), (.85, -.62), (1.25, -.30), (1.7, -.38), (2.25, -.02)], .50, 2.22, .36,
         CREAM, PLASTER, jag=.11, x0=-1.47)
    # conci d'angolo scoperti a sinistra e mattoni di fango sotto lo strappo
    for k in range(5):
        stone(mb, R, (-1.34 + .03 * (k % 2), 0, .12 + k * .21), (.30 + .08 * (k % 2), .40, .22), tint=MUD,
              ground=None, n=(5, 3, 2))
    for row in range(4):
        for i in range(5 - row):
            x = -.55 + i * .29 + (row % 2) * .14
            stone(mb, R, (x, -.15, .16 + row * .17), (.27, .10, .16), tint=(.95, .60, .36), ground=None, n=(4, 3, 2))
    # cannicciato: montanti, correnti e vimini nel fondo
    for x, h in ((.16, 2.34), (.55, 2.42), (.95, 2.50), (1.32, 2.30)):
        log(mb, r, (x, -.07, .55 if x < 1 else .25), (x + R.uniform(-.03, .03), -.07, h), .045, .038, wob=.14)
    for k in range(6):
        z = .78 + k * .29
        end = 1.46 - .10 * (k % 3) - (.12 if k == 5 else 0)
        plank(mb, r, ((-.22 + end) / 2, -.125, z + R.uniform(-.02, .02)), (end + .22, .045, .07),
              Matrix.Rotation(R.uniform(-.025, .025), 4, 'Y'))
    for k in range((18, 12, 6)[LOD]):
        z = .66 + k * 1.55 / (18, 12, 6)[LOD]
        pts = [Vector((-.05 + 1.40 * i / 10, .02 + .035 * (-1) ** (i + k), z + .012 * math.sin(i + k)))
               for i in range(11)]
        rad = (.030, .042, .075)[LOD]
        tube(mb, R, pts, rad, rad, tint=R.uniform(.50, .72))
    # trave di testa sulla parte sana, inclinata come sulla tavola
    log(mb, r, (-1.36, -.03, 2.26), (1.02, -.03, 2.46), .085, .07, wob=.08)
    for x in (-.80, -.62):
        log(mb, r, (x, -.10, 2.10), (x + .02, -.30, 2.08), .022, .018, wob=.05)
    footing(mb, R, -1.52, 1.30, .50, .22)
    # zolle e conci caduti
    for x, y, z, s, yw, tl in ((1.18, -.20, .22, .46, .4, .3), (1.40, -.42, .10, .34, -.6, .1),
                               (.82, -.42, .08, .28, .9, -.2), (1.05, .05, .50, .34, .1, -.35),
                               (1.62, -.12, .06, .22, 1.7, 0), (.60, -.50, .03, .18, .2, 0)):
        stone(mb, R, (x, y, z), (s, s * .55, s * .60), tint=R.choice((MUD, WARM, CHALK)), yaw=yw, tilt=tl,
              ground=None, n=(5, 3, 2))
    rubble(mb, R, 12, (.5, 1.6, -.55, .35), .08, .18)
    meadow(mb, R, 1.55, -.28, .28, 16)


PLASTER_BOXES = [aabb((-1.48, -.2, 0), (.05, .2, 2.3)), aabb((.05, -.17, 0), (1.42, .12, 2.25)),
                 aabb((.7, -.55, 0), (1.55, -.17, .4))]


# ---------- 3. steccato alto di assi fra due montanti, col cappello
def plank_fence(mb, R):
    r = random.Random(R.random())
    footing(mb, R, -1.58, 1.58, .46, .26)
    for x in (-1.36, 1.36):
        plank(mb, r, (x, 0, 1.22), (.22, .24, 2.20), long=2, bev=.03)
    x = -1.25
    while x < 1.24:
        w = min(R.uniform(.19, .25), 1.25 - x)
        h = R.uniform(2.00, 2.06)
        plank(mb, r, (x + w / 2, R.uniform(-.012, .012), .16 + h / 2), (w - .014, .08, h), long=2)
        x += w
    plank(mb, r, (0, 0, 2.38), (3.14, .30, .17), long=0, bev=.035)
    for z in (.56, 1.76):
        for s in (-1, 1):
            plank(mb, r, (0, s * .075, z), (2.66, .075, .16), Matrix.Rotation(r.uniform(-.008, .008), 4, 'Y'))
            for x in (-1.36, -1.14, 1.14, 1.36):
                stud(mb, R, (x, s * (.15 if abs(x) > 1.3 else .12), z))
    for x in (-1.36, 1.36):
        for s in (-1, 1):
            stud(mb, R, (x, s * .125, 2.18))
    meadow(mb, R, 1.55, -.28, .28)


FENCE_BOXES = [aabb((-1.57, -.14, 0), (1.57, .14, 2.47))]


# ---------- 4. portone di assi ad arco fra due stipiti di pietra
def plank_gate(mb, R):
    r = random.Random(R.random())
    for s in (-1, 1):                                          # stipiti di conci con il cappello
        z, k = -.06, 0
        top = 2.32 if s < 0 else 2.45
        while z < top - .05:
            h = min(R.uniform(.27, .37), top - z)
            stone(mb, R, (s * 1.28 + R.uniform(-.015, .015), 0, z + h / 2),
                  (.44 * R.uniform(.95, 1.05) + (.08 if k == 0 else 0), .46 + (.08 if k == 0 else 0), h * 1.04),
                  tint=R.choice((LIME, CHALK, WARM)), yaw=R.uniform(-.04, .04), ground=None, n=(6, 4, 2))
            z += h * .98
            k += 1
        stone(mb, R, (s * 1.28, 0, z + .08), (.52, .53, .20), tint=CHALK, ground=None, n=(6, 3, 2))

    def arch(x):
        return 1.82 + .36 * max(0, 1 - (x / 1.06) ** 2)

    for i in range(10):                                        # due ante di cinque assi
        w = 2.10 / 10
        x = -1.05 + w * (i + .5)
        gap = .012 if i not in (4, 5) else .024
        h = arch(x) - .26
        plank(mb, r, (x + (-.006 if i == 4 else .006 if i == 5 else 0), R.uniform(-.008, .008), .22 + h / 2),
              (w - gap, .075, h), long=2)
    for side in (-1, 1):
        cx = side * .525
        for z in (.46, 1.60):
            plank(mb, r, (cx, -.065, z), (.99, .055, .12))
        a = math.atan2(1.04, .90)
        plank(mb, r, (cx, -.060, 1.03), (math.hypot(1.04, .90), .045, .10), Matrix.Rotation(-side * a, 4, 'Y'))
        for z in (.46, 1.60):                                  # bandelle e chiodi
            iron(mb, (side * 1.07, z), (side * .52, z), -.097)
            for x in (.98, .62, .14):
                stud(mb, R, (side * x, -.103, z))
        stud(mb, R, (side * .10, -.10, 1.10), .09)
    plank(mb, r, (0, -.10, 1.10), (.34, .035, .055))           # chiavistello e anello
    if LOD < 2:
        ring = [Vector((.11 + .085 * math.cos(2 * math.pi * i / 12), -.125, .99 + .085 * math.sin(2 * math.pi * i / 12)))
                for i in range(13)]
        base = len(mb.c)
        tube(mb, R, ring, .016, .016)
        mb.c[base:] = [(.20, .16, .15)] * (len(mb.c) - base)
    seg = (10, 6, 3)[LOD]                                      # architrave curvo
    pts = [(-1.18 + 2.36 * i / seg) for i in range(seg + 1)]
    for a, b in zip(pts, pts[1:]):
        log(mb, random.Random(5), (a - .02, 0, arch(a) + .09), (b + .02, 0, arch(b) + .09), .115, .115, wob=.03,
            ends=(1, 1), flat=1.0)
    for x, y, w, d, h in ((0, -.30, 2.00, .42, .18), (.25, -.66, 1.05, .36, .11)):     # soglia e gradino
        n = 3 if w > 1.5 else 2
        for i in range(n):
            stone(mb, R, (x - w / 2 + w / n * (i + .5), y, h / 2 - .02), (w / n * 1.02, d, h), tint=WARM, n=(5, 3, 2))
    footing(mb, R, -1.05, 1.05, .30, .20)
    meadow(mb, R, 1.60, -.38, .32, 14)


GATE_BOXES = ([aabb((s * 1.28 - .24, -.25, 0), (s * 1.28 + .24, .25, 2.5)) for s in (-1, 1)]
              + [aabb((-1.06, -.11, 0), (1.06, .09, 2.32)), aabb((-1.0, -.50, 0), (1.0, -.11, .15))])


# ---------- 5. tettoia a mensola: telaio di legno, ripiano e falda di paglia
def leanto(mb, R):
    r = random.Random(R.random())
    for x in (-1.32, 1.32):                                    # due capre laterali
        stone(mb, R, (x, .36, .04), (.34, .34, .16), ground=None, n=(5, 3, 2))
        stone(mb, R, (x, -.36, .04), (.34, .34, .16), ground=None, n=(5, 3, 2))
        plank(mb, r, (x, .36, 1.02), (.15, .15, 1.96), long=2, bev=.025)
        plank(mb, r, (x, -.36, .74), (.14, .14, 1.40), long=2, bev=.025)
        plank(mb, r, (x, 0, .20), (.12, .90, .13), long=1)
        plank(mb, r, (x, 0, .92), (.13, .96, .11), long=1)
        ang = math.atan2(.62, .66)
        plank(mb, r, (x, 0, .55), (.09, math.hypot(.62, .66), .09), Matrix.Rotation(ang, 4, 'X'), long=1)
        log(mb, r, (x, .58, 2.06), (x, -.68, 1.40), .075, .070, wob=.06)      # puntone
    for y, z in ((.36, .20), (-.36, .20)):
        plank(mb, r, (0, y, z), (2.92, .11, .13))
    for i in range(3):                                         # ripiano di tre assi
        plank(mb, r, (R.uniform(-.02, .02), -.26 + i * .27, 1.00), (2.86, .25, .065))
    for y, z in ((.38, 1.90), (-.38, 1.48)):
        log(mb, r, (-1.62, y, z), (1.62, y, z), .075, .068, wob=.05)
    for x in (-.80, -.10, .62):                                # pioli sporgenti sotto la gronda
        log(mb, r, (x, -.30, 1.34), (x, -.66, 1.30), .045, .042, wob=.04)
    for i in range(12):                                        # assito di fondo, meta' bassa
        plank(mb, r, (-1.26 + .229 * (i + .0), .42, .56), (.215, .05, .72), long=2)

    y0, z0, y1, z1 = -.78, 1.50, .66, 2.23                     # falda: gronda davanti, colmo dietro
    nx, nt = (40, 18, 6)[LOD], (10, 5, 2)[LOD]
    vs, us, cs, fs = [], [], [], []
    for j in range(nt + 1):
        t = j / nt
        for i in range(nx + 1):
            x = -1.66 + 3.32 * i / nx
            puff = .11 * math.sin(math.pi * min(1, t * .9 + .08)) + .022 * n3((x * 4, t * 3, 0), 1.5, 2)
            ragged = .07 * n3((x * 9, 0, 0), 1.3, 9) if j == 0 else 0
            vs.append((x, y0 + (y1 - y0) * t + ragged * .6, z0 + (z1 - z0) * t + puff + ragged * .5))
            us.append(uv(THATCH, tri_wave(x / 1.5), .06 + .9 * t))
            cs.append(tuple(c * (.86 + .2 * t + .06 * math.sin(x * 17)) for c in (1.06, 1.0, .86)))
    m = nx + 1
    for j in range(nt):
        for i in range(nx):
            k = j * m + i
            fs.append((k, k + 1, k + m + 1, k + m))
    mb.add(vs, fs, us, cs)
    low = [(v[0], v[1], v[2] - .15) for v in vs]
    mb.add(low, [f[::-1] for f in fs], us, [tuple(c * .55 for c in col) for col in cs])
    for ids, flip in (([i for i in range(m)], True), ([nt * m + i for i in range(m)], False),
                      ([j * m for j in range(nt + 1)], False), ([j * m + nx for j in range(nt + 1)], True)):
        edge = [vs[i] for i in ids] + [low[i] for i in ids]
        k = len(ids)
        ef = [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)]
        mb.add(edge, [f[::-1] for f in ef] if flip else ef, [us[i] for i in ids] * 2,
               [tuple(c * .78 for c in cs[i]) for i in ids] * 2, smooth=False)

    def straw(p, tip, w):
        region = (THATCH[0] + R.uniform(0, .4) * THATCH[2], THATCH[1] + .05 * THATCH[3], THATCH[2] * .03,
                  THATCH[3] * .5)
        p, tip = Vector(p), Vector(tip)
        side = (tip - p).cross(Vector((0, -.6, .8))).normalized() * w
        mb.add([p - side, p + side, tip], [(0, 1, 2)], [uv(region, 0, .3), uv(region, 1, .3), uv(region, .5, .9)],
               [(.94, .90, .76)] * 3, mat=1)

    wide = (1, 2.4, 5)[LOD]
    for _ in range((420, 150, 40)[LOD]):                       # frangia di gronda
        x = R.uniform(-1.64, 1.64)
        z = z0 + .02 - R.uniform(0, .12)
        straw((x, y0 + .08, z + .08), (x + R.uniform(-.05, .05), y0 - R.uniform(.02, .10), z - R.uniform(.03, .14)),
              R.uniform(.007, .014) * wide)
    for _ in range((500, 160, 30)[LOD]):                       # steli in rilievo sulla falda
        x, t = R.uniform(-1.6, 1.6), R.uniform(.12, .95)
        z = z0 + (z1 - z0) * t + .11 * math.sin(math.pi * min(1, t * .9 + .08)) + .03
        y = y0 + (y1 - y0) * t
        straw((x, y, z), (x + R.uniform(-.05, .05), y - .20, z - .085), R.uniform(.006, .011) * wide)
    for _ in range((160, 60, 16)[LOD]):                        # ciuffi dai fianchi
        s = R.choice((-1, 1))
        t = R.uniform(0, 1)
        p = (s * 1.60, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)
        straw(p, (s * R.uniform(1.70, 1.84), p[1] + R.uniform(-.1, .05), p[2] + R.uniform(-.14, .08)),
              R.uniform(.008, .015) * wide)
    for t in (.62, .92):                                       # legacci: due pertiche sopra la paglia
        y = y0 + (y1 - y0) * t
        z = z0 + (z1 - z0) * t + .11 * math.sin(math.pi * min(1, t * .9 + .08)) + .045
        log(mb, r, (-1.68, y, z), (1.68, y, z), .032, .030, wob=.10)
    meadow(mb, R, 1.55, -.55, .55, 14)


LEANTO_BOXES = ([box((x, y, z / 2), (.16, .16, z)) for x in (-1.32, 1.32) for y, z in ((.36, 2.0), (-.36, 1.44))]
                + [aabb((-1.43, -.40, .93), (1.43, .41, 1.04)), aabb((-1.40, .39, .15), (1.40, .45, .93)),
                   box((0, -.06, 1.89), (3.32, .18, 1.6))])
# la falda e' inclinata: otto vertici a mano
LEANTO_BOXES[-1] = [(x, y, z + dz) for x in (-1.66, 1.66) for y, z in ((-.76, 1.50), (.66, 2.22)) for dz in (-.12, .08)]


# nome: (funzione, scatole di collisione, seme)
PIECES = {
    "granai_wattle": (wattle, WATTLE_BOXES, 401),
    "granai_plaster_ruin": (plaster_ruin, PLASTER_BOXES, 409),
    "granai_plank_fence": (plank_fence, FENCE_BOXES, 419),
    "granai_plank_gate": (plank_gate, GATE_BOXES, 421),
    "granai_leanto_thatch": (leanto, LEANTO_BOXES, 431),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "granai_walls_stats.json")
_old = """        for a, b in boxes:
            k = len(vs)
            vs.extend((x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))"""
assert _old in _tail
_tail = _tail.replace(_old, """        for corners in boxes:
            k = len(vs)
            vs.extend(corners)""")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
