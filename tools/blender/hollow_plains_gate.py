"""Porta con campana (sud) e recinto bruciato / rifugio fuori le mura del borgo delle Hollow Plains, in Blender,
zero crediti (D-055). Riferimento: mappa e veduta dell'estensione (un varco sulla strada, torretta con tetto di coppi
sul pilastro destro).
Uso: python hollow_plains_gate.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti (per la porta: lato di fuori). Misure in
borgo_gate_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

THATCH = K["THATCH"]
ASHLAR = ((1.0, .96, .88), (.98, .92, .80), (.93, .82, .64), (.86, .82, .76))   # conci caldi delle mura
MORTAR = (.46, .36, .27)
CHAR = (.17, .14, .13)          # legno carbonizzato
CHAR_GREY = (.34, .30, .28)     # carbone coperto di cenere
TILE = ((1.0, .80, .68), (.92, .68, .54), (1.0, .90, .76), (.84, .60, .48))


def shade(mb, start, tint):
    """Moltiplica la tinta dei vertici aggiunti da `start` in poi."""
    for i in range(start, len(mb.c)):
        mb.c[i] = tuple(c * t for c, t in zip(mb.c[i], tint))


def core(mb, R, c, size, tint=MORTAR):
    """Riempimento scuro dietro i conci: chiude le fughe."""
    rock(mb, random.Random(R.random()), c, size, tint, sq=24, chips=0, rough=0, n=(2, 2, 2))


def block(mb, R, c, size, yaw=0.0, tint=None, rot=None):
    """Concio di muro; da lontano (LOD2) e' un parallelepipedo un filo piu' grande, perche' non si aprano fughe."""
    k = 1.16 if LOD == 2 else 1.0
    rock(mb, random.Random(R.random()), c, tuple(s * k for s in size), tint or R.choice(ASHLAR), sq=7.0, chips=4,
         rough=.05, n=(4, 3, 1), period=.8, ground=0.0, rot=rot or Matrix.Rotation(yaw, 4, 'Z'))


def courses(R, z0, z1, lo=.27, hi=.40):
    hs, tot = [], 0.0
    while tot < z1 - z0:
        h = R.uniform(lo, hi)
        hs.append(h)
        tot += h
    z = z0
    for h in hs:
        h *= (z1 - z0) / tot
        yield z, h
        z += h


def square_pillar(mb, R, cx, w, z0, z1, cy=0.0):
    """Pilastro quadrato a conci ammorsati (a girandola, con verso alternato a ogni corso)."""
    core(mb, R, (cx, cy, (z0 + z1) / 2 - .05), (w * .86, w * .86, z1 - z0))
    t = w * .42
    for i, (z, h) in enumerate(courses(R, z0, z1)):
        m = -1 if i % 2 else 1
        for k in range(4):
            turn = Matrix.Rotation(k * math.pi / 2, 4, 'Z')
            p = turn @ Vector((-m * t / 2, -(w - t) / 2, 0))
            block(mb, R, (cx + p.x, cy + p.y, z + h / 2), (w - t, t, h * 1.04),
                  yaw=k * math.pi / 2 + R.uniform(-.015, .015))


def tufts_line(mb, R, x0, x1, y, count, h=(.12, .38)):
    for _ in range(count):
        tuft(mb, R, R.uniform(x0, x1), y + R.uniform(-.08, .08), count=(14, 6, 3), h=h)


# ---------- 1. porta con campana: varco ad arco ribassato, due pilastri, torretta sul pilastro destro
HALF, SPRING, RISE_A, RING, WALL_D = 2.50, 3.65, 1.05, .50, 1.10
RAD = (HALF ** 2 + RISE_A ** 2) / (2 * RISE_A)
CZ = SPRING + RISE_A - RAD


def extrados(x):
    return CZ + math.sqrt(max(0, (RAD + RING) ** 2 - x * x))


def tiled_pyramid(mb, R, c, half, z0, z1):
    """Tetto a quattro falde di coppi, con colmi e pomo."""
    cx, cy = c
    apex = z1 - z0
    rows = (10, 6, 1)[LOD]
    for side in range(4):
        turn = Matrix.Rotation(side * math.pi / 2, 4, 'Z')

        def pt(u, t, lift=0.0):
            w = half * (1 - t)
            v = turn @ Vector((u * w, -w - lift * .6, t * apex + lift * .8 + .10 * (1 - t) ** 4))
            return v + Vector((cx, cy, z0))

        # sottofondo e intradosso
        for lift, tint, flip in ((-.015, (.55, .34, .26), False), (-.10, (.34, .26, .20), True)):
            pts = [pt(-1, 0, lift), pt(1, 0, lift), pt(0, 1, lift)]
            mb.add(pts, [(2, 1, 0) if flip else (0, 1, 2)], [uv(TERRA, 0, 0), uv(TERRA, 1, 0), uv(TERRA, .5, 1)],
                   [tint] * 3, smooth=False)
        if LOD == 2:
            continue
        for row in range(rows):
            t0, t1 = row / rows, min(.985, (row + 1.35) / rows)
            n = max(1, int(round(2 * half * (1 - t0) / (.27, .44)[LOD])))
            for i in range(n):
                u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
                um = (u0 + u1) / 2
                tint = R.choice(TILE)
                lo = R.uniform(.055, .08)
                pts = [pt(u0, t0, .012), pt(um, t0 - .012, lo + .035), pt(u1, t0, .012),
                       pt(u0, t1), pt(um, t1, .045), pt(u1, t1)]
                us = [uv(TERRA, .1, .1), uv(TERRA, .3, .08), uv(TERRA, .5, .1), uv(TERRA, .1, .6), uv(TERRA, .3, .6),
                      uv(TERRA, .5, .6)]
                mb.add(pts, [(0, 1, 4, 3), (1, 2, 5, 4)], us,
                       [tuple(min(1, c_ * k) for c_ in tint) for k in (.7, 1.0, .7, .8, 1.0, .8)], smooth=False)
    # colmi inclinati
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        foot = Vector((cx + half * 1.414 * math.cos(a), cy + half * 1.414 * math.sin(a), z0 + .16))
        top = Vector((cx, cy, z1 + .05))
        s = len(mb.v)
        log(mb, random.Random(R.random()), foot, top, .085, .07, wob=.10, seg=(8, 4, 1)[LOD])
        shade(mb, s, (1.0, .50, .34))
    lathe(mb, (cx, cy, z1 - .06), [(.17, 0), (.20, .12), (.08, .20), (.14, .30), (.10, .40), (.015, .50)],
          PLASTER, (.80, .36, .22))


def bell_gate(mb, R):
    r = random.Random(R.random())
    lx, rx = -3.30, 3.40
    # pilastri
    square_pillar(mb, R, lx, 1.60, -.10, 5.90)
    square_pillar(mb, R, rx, 1.80, -.10, 5.95)
    for cx, w, z in ((lx, 1.60, .0), (rx, 1.80, .0)):                      # zoccolo
        for k in range(4):
            turn = Matrix.Rotation(k * math.pi / 2, 4, 'Z')
            if k == (1 if cx < 0 else 3):                                   # niente zoccolo verso il passaggio
                continue
            p = turn @ Vector((0, -w / 2 - .02, 0))
            block(mb, R, (cx + p.x, p.y, .22), (w * 1.04, .22, .46), yaw=k * math.pi / 2)
    for cx, w, z in ((lx, 1.60, 5.90), (rx, 1.80, 5.95)):                   # cornice
        for dx in (-1, 1):
            for dy in (-1, 1):
                block(mb, R, (cx + dx * w * .27, dy * w * .27, z + .12), (w * .58, w * .58, .26), tint=ASHLAR[0])
    # merli del pilastro sinistro
    for dx in (-1, 1):
        for dy in (-1, 1):
            block(mb, R, (lx + dx * .62, dy * .62, 6.40), (.46, .46, .48))
            block(mb, R, (lx + dx * .62, dy * .62, 6.70), (.56, .56, .16), tint=ASHLAR[0])
    # conci dell'arco
    a0 = math.asin(HALF / RAD)
    n = 13
    for i in range(n):
        a = -a0 + (i + .5) * 2 * a0 / n
        key = i == n // 2
        d = RAD + RING / 2 + (.04 if key else 0)
        block(mb, R, (d * math.sin(a), 0, CZ + d * math.cos(a)),
              (2 * d * a0 / n * (1.02 if not key else 1.10), WALL_D + (.14 if key else .06), RING + (.14 if key else 0)),
              tint=ASHLAR[0] if i % 2 else ASHLAR[2], rot=Matrix.Rotation(a, 4, 'Y'))
    # timpani: corsi di muratura sopra l'estradosso, fino al camminamento
    top = 5.62
    for row, (z, h) in enumerate(courses(R, SPRING + .15, top, .26, .34)):
        x = -HALF
        while x < HALF - .05:
            w = R.uniform(.42, .74)
            w = HALF - x if HALF - x - w < .3 else w
            base = max(z, extrados(x + w / 2) - .08)
            if z + h - base > .09:
                block(mb, R, (x + w / 2, 0, (base + z + h) / 2), (w * 1.03, WALL_D - .12, (z + h - base) * 1.04))
            x += w
    for i in range(10):                                                    # fondo scuro a gradini dietro i timpani
        x = -HALF + .25 + i * .5
        base = extrados(x) - .12
        if top - base > .15:
            core(mb, R, (x, 0, (base + top) / 2 - .03), (.52, WALL_D - .34, top - base))
    x = -2.55
    while x < 2.45:                                                        # copertina
        w = R.uniform(.55, .85)
        w = 2.5 - x if 2.5 - x - w < .35 else w
        block(mb, R, (x + w / 2, 0, top + .10), (w, WALL_D + .18, .22), tint=ASHLAR[0])
        x += w
    # ferri dei cardini (il varco e' aperto: le ante non ci sono piu')
    for s in (-1, 1):
        for z in (.7, 2.6):
            K["quad"](mb, [(s * 2.47, -.40, z), (s * 2.47, -.40 + .02, z), (s * 2.47, -.10, z + .09),
                           (s * 2.47, -.12, z)][::s], K["IRON"], .8)
            log(mb, r, (s * 2.55, -.30, z), (s * 2.36, -.30, z), .045, .045, wob=0)
    # ---- torretta: solaio, quattro montanti, saette, parapetto, campana, coppi
    z0 = 6.18
    for y in (-.80, -.40, 0, .40, .80):
        plank(mb, r, (rx, y, z0 + .06), (2.15, .39, .10))
    for s in (-1, 1):
        log(mb, r, (rx - 1.15, s * .92, z0 - .02), (rx + 1.15, s * .92, z0 - .02), .11, .11, wob=.05)
        log(mb, r, (rx + s * .92, -1.15, z0 + .08), (rx + s * .92, 1.15, z0 + .08), .10, .10, wob=.05)
    corners = [(rx + dx * .82, dy * .82) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    zt = 8.55
    for x, y in corners:
        log(mb, r, (x, y, z0), (x, y, zt), .13, .115, wob=.06)
    for i in range(4):
        a, b = Vector((*corners[i], 0)), Vector((*corners[(i + 1) % 4], 0))
        d = (b - a).normalized()
        for z, th in ((zt - .02, .12), (z0 + .95, .065)):
            log(mb, r, a - d * .16 + Vector((0, 0, z)), b + d * .16 + Vector((0, 0, z)), th, th, wob=.06)
        log(mb, r, a + Vector((0, 0, zt - .62)), a + d * .50 + Vector((0, 0, zt - .10)), .06, .055, wob=.05)
        log(mb, r, b + Vector((0, 0, zt - .62)), b - d * .50 + Vector((0, 0, zt - .10)), .06, .055, wob=.05)
        for t in (.25, .5, .75):                                            # balaustri
            p = a.lerp(b, t)
            log(mb, r, p + Vector((0, 0, z0 + .10)), p + Vector((0, 0, z0 + .95)), .04, .038, wob=.08)
    log(mb, r, (rx - .9, 0, zt - .08), (rx + .9, 0, zt - .08), .10, .10, wob=.04)
    for s in (-.16, .16):
        rope(mb, R, (rx + s, 0, zt - .14), (rx + s * .7, 0, 7.93), r=.03)
    lathe(mb, (rx, 0, 7.02), [(.52, 0), (.54, .07), (.43, .14), (.36, .36), (.32, .62), (.25, .80), (.12, .90),
                              (.09, .98)], PLASTER, BRONZE)
    lathe(mb, (rx, 0, 6.90), [(.02, 0), (.09, .06), (.03, .14), (.02, .34)], PLASTER, (.34, .26, .2))
    rope(mb, R, (rx - .1, -.05, 7.05), (rx - .78, -.80, 6.9), sag=.18, r=.022)
    tiled_pyramid(mb, R, (rx, 0), 1.50, zt + .08, 10.62)
    # macerie ed erba ai piedi e sul camminamento
    for x0, x1 in ((-4.3, -2.7), (2.8, 4.45)):
        for y in (-1.0, 1.0):
            tufts_line(mb, R, x0, x1, y, 5)
    for _ in range(9):
        tuft(mb, R, R.uniform(-2.3, 2.1), R.uniform(-.5, .5), top + .20, count=(10, 4, 2), h=(.08, .20))


# ---------- 2. tratto di mura (4 x 2,6 x 0,8)
def town_wall(mb, R, variant):
    core(mb, R, (0, 0, 1.14), (3.94, .52, 2.34))
    for i, (z, h) in enumerate(courses(R, -.10, 2.38, .29, .43 if variant else .38)):
        x = -2.0
        while x < 1.95:
            w = R.uniform(.40, .92) if variant else R.uniform(.46, .80)
            w = 2.0 - x if 2.0 - x - w < .30 else w
            d = R.uniform(.72, .80) if i else .84
            block(mb, R, (x + w / 2, R.uniform(-.02, .02), z + h / 2), (w * .995, d, h * 1.03),
                  yaw=R.uniform(-.012, .012))
            x += w
    x = -2.0
    while x < 1.95:                                                        # copertina (un concio manca nella b)
        w = R.uniform(.44, .72)
        w = 2.0 - x if 2.0 - x - w < .30 else w
        gone = variant and -.3 < x < .4
        block(mb, R, (x + w / 2, 0, 2.48 if not gone else 2.40), (w * .99, .88 if not gone else .6,
                                                                  .24 if not gone else .12), tint=ASHLAR[0])
        x += w
    for y in (-.5, .5):
        tufts_line(mb, R, -1.85, 1.85, y, 7)
    pebbles(mb, R, 10, (-1.9, 1.9, -.75, -.5))
    for _ in range(3 + 3 * variant):
        tuft(mb, R, R.uniform(-1.7, 1.7), R.uniform(-.2, .2), 2.56, count=(9, 4, 2), h=(.06, .16))


def wall_pillar(mb, R):
    square_pillar(mb, R, 0, 1.12, -.10, 3.02)
    block(mb, R, (0, 0, 3.11), (1.24, 1.24, .22), tint=ASHLAR[0])
    lathe(mb, (0, 0, 3.20), [(.62, 0), (.40, .09), (.20, .17), (.03, .21)], PLASTER, (.95, .86, .70))
    for y in (-.66, .66):
        tufts_line(mb, R, -.55, .55, y, 3)


# ---------- 3. recinto bruciato, albero carbonizzato, chiazza di cenere
def charred_log(mb, R, a, b, r0, r1, tint=None, wob=.16):
    s = len(mb.v)
    log(mb, random.Random(R.random()), a, b, r0, r1, wob=wob)
    shade(mb, s, tint or R.choice((CHAR, CHAR, CHAR, CHAR_GREY)))


def splinters(mb, R, top, r, n=3):
    """Punte spezzate in cima a un legno bruciato."""
    if LOD == 2:
        return
    for i in range(n):
        a = i * 6.283 / n + R.uniform(-.5, .5)
        base = Vector(top) + Vector((math.cos(a) * r * .45, math.sin(a) * r * .45, -.03))
        charred_log(mb, R, base, base + Vector((math.cos(a) * r * .5, math.sin(a) * r * .5, R.uniform(.08, .2))),
                    r * .45, .006, CHAR)


def char_tufts(mb, R, x, y, n, h=(.05, .16), spread=.12):
    r = random.Random(R.random())
    for _ in range((n, max(2, n // 3), max(1, n // 6))[LOD]):
        blade(mb, r, (x + r.gauss(0, spread), y + r.gauss(0, spread), -.01), r.uniform(*h), .016 * (1, 2.1, 3.6)[LOD],
              r.uniform(.2, .8), r.uniform(0, 6.28), r.choice((0, 1, 3)), .28)


def ash_heap(mb, R, x, y, sx, sy, sz, tint=CHAR_GREY):
    rock(mb, random.Random(R.random()), (x, y, sz * .1), (sx, sy, sz), tint, sq=2.4, chips=3, rough=.16,
         n=(5, 3, 2), period=.5, rot=Matrix.Rotation(R.uniform(-3, 3), 4, 'Z'))


def burnt_fence(mb, R):
    posts = ((-1.45, 1.20), (-.50, .55), (.48, 1.02), (1.45, .78))
    tops = []
    for x, h in posts:
        top = Vector((x + R.uniform(-.08, .08), R.uniform(-.07, .07), h))
        charred_log(mb, R, (x, 0, -.2), top, .09, .065)
        splinters(mb, R, top, .08)
        tops.append(top)
        ash_heap(mb, R, x, 0, .34, .28, .09)
    charred_log(mb, R, (-1.48, -.09, .86), (-.55, -.09, .42), .055, .03)       # traversa crollata
    charred_log(mb, R, (-1.50, -.09, .44), (.05, -.10, .06), .05, .035)
    charred_log(mb, R, (.45, -.09, .78), (1.50, -.09, .62), .052, .042)
    charred_log(mb, R, (.48, -.09, .40), (.95, -.12, .34), .05, .012)
    charred_log(mb, R, (-.35, .28, .05), (.75, -.34, .05), .05, .04)
    charred_log(mb, R, (.9, .22, .04), (1.38, .36, .04), .04, .02)
    for i in range(9):
        char_tufts(mb, R, -1.4 + i * .35, R.uniform(-.18, .18), 12)


def tube(mb, R, pts, radii, tint=CHAR):
    """Legno continuo lungo una spezzata (senza le strozzature fra un tratto e l'altro), sezione storta."""
    n = (8, 5, 3)[LOD]
    wood = WOODS[R.randrange(len(WOODS))]
    lumps = [R.uniform(.82, 1.14) for _ in range(8)]
    vs, us, cs = [], [], []
    run = 0.0
    for q, (p, rad) in enumerate(zip(pts, radii)):
        d = (pts[min(q + 1, len(pts) - 1)] - pts[max(q - 1, 0)]).normalized()
        sx = d.orthogonal().normalized() if q == 0 else (sx - d * sx.dot(d)).normalized()
        sy = d.cross(sx)
        run += (p - pts[q - 1]).length if q else 0.0
        for i in range(n + 1):
            a = 2 * math.pi * (i % n) / n
            vs.append(p + (sx * math.cos(a) + sy * math.sin(a)) * rad * lumps[(i % n + q // 2) % 8])
            v = i / n * 2
            us.append(uv(wood, tri_wave(run / 2.2), .06 + .88 * (v if v <= 1 else 2 - v)))
            cs.append(tint)
    m = n + 1
    mb.add(vs, [(q * m + i, q * m + i + 1, (q + 1) * m + i + 1, (q + 1) * m + i)
                for q in range(len(pts) - 1) for i in range(n)], us, cs)


def branch(mb, R, p, d, length, r, depth):
    """Ramo storto a due tratti; si biforca finche' depth > 0."""
    d = d.normalized()
    mid = p + d * length * .55 + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, .6))) * length * .10
    end = mid + (d + Vector((R.uniform(-.4, .4), R.uniform(-.4, .4), R.uniform(.0, .5)))).normalized() * length * .45
    end.z = min(end.z, 2.98)
    tube(mb, R, [p, p.lerp(mid, .5), mid, mid.lerp(end, .5), end],
         [r, r * .86, r * .74, r * .58, r * (.45 if depth else .08)])
    if depth and not (LOD == 2 and depth < 2):
        for start, turn in ((mid, 1), (end, -1), (end, 1)):
            side = d.orthogonal().normalized()
            side.rotate(Matrix.Rotation(R.uniform(0, 6.28), 4, d))
            branch(mb, R, start, d * .7 + side * turn * .8 + Vector((0, 0, .35)), length * R.uniform(.52, .66),
                   r * .45, depth - 1)


def burnt_tree(mb, R):
    trunk = [Vector((0, 0, -.15)), Vector((.07, .02, .55)), Vector((-.06, .0, 1.15)), Vector((.02, -.03, 1.65))]
    tube(mb, R, trunk, [.29, .20, .17, .13])
    for i in range(5):                                                      # radici
        a = i * 1.26 + R.uniform(-.3, .3)
        charred_log(mb, R, (math.cos(a) * .12, math.sin(a) * .12, .22),
                    (math.cos(a) * .55, math.sin(a) * .55, -.06), .10, .03)
    branch(mb, R, trunk[3], Vector((-.75, .1, .8)), 1.05, .11, 2)
    branch(mb, R, trunk[3], Vector((.6, -.25, 1.0)), 1.10, .10, 2)
    branch(mb, R, trunk[2], Vector((.95, .35, .45)), .80, .075, 1)
    branch(mb, R, trunk[3], Vector((.0, .55, 1.0)), .80, .07, 1)
    splinters(mb, R, trunk[3] + Vector((0, 0, .10)), .13, 4)
    ash_heap(mb, R, 0, 0, 1.3, 1.1, .12)
    for i in range(10):
        a, d = R.uniform(0, 6.28), R.uniform(.35, .85)
        char_tufts(mb, R, d * math.cos(a), d * math.sin(a), 12)


def burnt_ground(mb, R):
    rings, seg = ((12, 56), (6, 28), (3, 14))[LOD]
    phase = R.uniform(0, 30)

    def radius(a):
        return 2.30 * (1 + .14 * n3((math.cos(a), math.sin(a), phase), 1.6, 3) + .10 * n3(
            (math.cos(a), math.sin(a), phase), 4.5, 5))

    vs, cs, us = [], [], []
    for j in range(rings + 1):
        t = j / rings
        for i in range(seg):
            a = 2 * math.pi * i / seg
            d = t * radius(a)
            x, y = d * math.cos(a), d * math.sin(a)
            vs.append(Vector((x, y, .035 * (1 - t ** 2) + .012)))
            burn = min(1, max(0, (t - .45) / .55 + .35 * n3((x, y, phase), 1.3, 7)))
            grain = 1 + .25 * n3((x, y, phase), 3.1, 9)
            cs.append(tuple(min(1, lerp(c0, c1, burn) * grain) for c0, c1 in zip((.13, .11, .11), (.80, .66, .42))))
            us.append(uv(PLASTER, .5 + x / 5.6, .5 + y / 5.6))
    faces = []
    for j in range(rings):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            faces.append((a, a + seg, b + seg) if j == 0 else (a, a + seg, b + seg, b))
    mb.add(vs, faces, us, cs)
    for a, b, th in (((-1.6, -.5, .08), (.5, .2, .07), .085), ((-.2, -1.5, .07), (.3, .1, .12), .07),
                     ((.3, .5, .07), (1.7, -.4, .06), .075), ((-1.0, 1.2, .06), (.6, .9, .06), .065),
                     ((.9, 1.5, .05), (1.5, .6, .05), .05)):
        charred_log(mb, R, a, b, th, th * .75)
    for i in range(34):                                                     # erba rimasta sul bordo
        a = i * .1848 + R.uniform(-.09, .09)
        d = R.uniform(2.05, 2.45)
        tuft(mb, R, d * math.cos(a), d * math.sin(a), count=(9, 4, 2), h=(.08, .24), spread=.10)
    for _ in range(26):
        a, d = R.uniform(0, 6.28), math.sqrt(R.random()) * 1.8
        ang = R.uniform(0, 3.14)
        l = R.uniform(.12, .4)
        p = Vector((d * math.cos(a), d * math.sin(a), .06))
        if LOD < 2:
            charred_log(mb, R, p, p + Vector((math.cos(ang) * l, math.sin(ang) * l, 0)), .03, .02)
    for _ in range(9):
        a, d = R.uniform(0, 6.28), math.sqrt(R.random()) * 1.7
        ash_heap(mb, R, d * math.cos(a), d * math.sin(a), R.uniform(.25, .6), R.uniform(.2, .45), .10,
                 R.choice((CHAR_GREY, CHAR, (.52, .48, .45))))
    for _ in range(40):
        a, d = R.uniform(0, 6.28), R.uniform(.5, 2.25)
        char_tufts(mb, R, d * math.cos(a), d * math.sin(a), 9)


# ---------- 4. rifugio di paglia aperto davanti, con giaciglio e focolare spento
def shelter(mb, R):
    r = random.Random(R.random())
    X, Y = 1.72, 1.30
    for x in (-X, X):
        for y in (-Y, Y):
            log(mb, r, (x, y, -.15), (x, y, 2.30), .11, .095, wob=.08)
    for y in (-Y, Y):
        log(mb, r, (-X - .22, y, 2.22), (X + .22, y, 2.22), .10, .09, wob=.06)
    for x in (-X, X):
        log(mb, r, (x, -Y - .2, 2.34), (x, Y + .2, 2.34), .09, .09, wob=.06)
        log(mb, r, (x, 0, 2.34), (x, 0, 3.15), .075, .07, wob=.06)
        for y in (-Y, Y):
            log(mb, r, (x, y * .98, 2.42), (x, 0, 3.17), .065, .06, wob=.08)
        for y in (-Y, Y):
            log(mb, r, (x, y, 1.75), (x * .66, y, 2.18), .055, .05, wob=.08)
    log(mb, r, (-X - .15, 0, 3.17), (X + .15, 0, 3.17), .085, .085, wob=.05)
    # zoccolo di pietra su tre lati, assi sul fondo
    for z, h in courses(R, -.08, .80, .26, .34):
        x = -X + .08
        while x < X - .1:
            w = R.uniform(.34, .62)
            w = X - .08 - x if X - .08 - x - w < .25 else w
            block(mb, R, (x + w / 2, Y + .02, z + h / 2), (w, .30, h * 1.04), yaw=R.uniform(-.03, .03))
            x += w
        for s in (-1, 1):
            y = -.15
            while y < Y - .12:
                w = R.uniform(.34, .58)
                w = Y - .08 - y if Y - .08 - y - w < .25 else w
                block(mb, R, (s * X, y + w / 2, z + h / 2), (w, .30, h * 1.04), yaw=math.pi / 2)
                y += w
    x = -X + .12
    while x < X - .15:
        h = R.uniform(1.22, 1.42)
        plank(mb, r, (x + .12, Y + .05, .78 + h / 2), (.23, .06, h),
              Matrix.Rotation(r.uniform(-.015, .015), 4, 'Y'), long=2)
        x += .25
    # tetto di paglia del kit, scalato su 4 x 3,5
    kc = K["C"]
    roof = K["roof"](random.Random(R.random()), L=3.3, x_end=(.40, .40), cover='thatch')
    K["C"] = kc
    base = len(mb.v)
    mb.v += [Vector((v.x - 1.65, v.y * .66, 2.40 + (v.z - 2.42) * .72)) for v in roof.v]
    mb.f += [[base + i for i in f] for f in roof.f]
    mb.uv += roof.uv
    mb.c += roof.c
    mb.m += roof.m
    mb.sm += roof.sm
    # giaciglio: telaio basso, paglia, coperta e rotolo
    bx, by = -.55, .68
    for y in (by - .45, by + .45):
        log(mb, r, (bx - 1.0, y, .10), (bx + 1.0, y, .10), .08, .075)
    for x in (bx - 1.0, bx + 1.0):
        log(mb, r, (x, by - .50, .12), (x, by + .50, .12), .075, .07)
    rock(mb, random.Random(R.random()), (bx, by, .15), (1.95, .86, .20), (1.0, .84, .46), sq=4, chips=3, rough=.08,
         n=(9, 5, 3), region=THATCH)
    rock(mb, random.Random(R.random()), (bx + .30, by - .02, .25), (1.15, .90, .09), RUST, sq=5, chips=3, rough=.06,
         n=(9, 5, 3), region=PLASTER)
    rock(mb, random.Random(R.random()), (bx - .70, by, .31), (.32, .66, .17), (1.0, .93, .78), sq=3, chips=2,
         n=(8, 4, 2), region=PLASTER)
    for i in range(14):
        grass_clump(mb, R, bx + R.uniform(-.95, .95), by + R.choice((-.42, .42)), 14, R.uniform(.10, .20), spread=.07,
                    ears=False, z=.08)
    # focolare spento, sul davanti a destra
    fx, fy = .85, -.55
    for i in range(10):
        a = i * .6283
        stone(mb, R, (fx + .40 * math.cos(a), fy + .40 * math.sin(a), .07), (.27, .19, .18), yaw=a + 1.57,
              tint=(.66, .58, .52), n=(5, 3, 2))
    ash_heap(mb, R, fx, fy, .62, .62, .10, (.55, .50, .46))
    for i in range(5):
        a = i * 1.26 + R.uniform(-.2, .2)
        charred_log(mb, R, (fx + .30 * math.cos(a), fy + .30 * math.sin(a), .07), (fx, fy, .17), .045, .035)
    # orcio, ciocco per sedersi e legna
    lathe(mb, (1.30, .82, 0), [(.14, 0), (.26, .12), (.29, .30), (.17, .48), (.12, .53), (.16, .58)], PLASTER,
          (.86, .52, .34))
    log(mb, r, (-.45, -.85, -.02), (-.45, -.85, .42), .22, .20, wob=.08, flat=1.0)
    for i, (y, z) in enumerate(((-.05, .09), (.17, .09), (.06, .25))):
        log(mb, r, (1.22, y, z), (1.66, y + R.uniform(-.03, .03), z), .09, .085, wob=.12)
    for x in (-X, X):
        for y in (-Y, Y):
            for _ in range(3):
                tuft(mb, R, x + R.uniform(-.25, .25), y + R.uniform(-.22, .22), h=(.10, .30))
    tufts_line(mb, R, -1.6, 1.6, Y + .28, 8)


def walls(half, depth, z0, z1, x=0.0):
    return ((x - half, -depth, z0), (x + half, depth, z1))


GATE_BOXES = [walls(.80, .80, 0, 6.9, -3.30), walls(.90, .90, 0, 10.7, 3.40),
              walls(2.50, .55, 4.75, 5.85), walls(.12, .55, 3.90, 4.75, -2.40), walls(.12, .55, 3.90, 4.75, 2.40)]

# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "borgo_bell_gate": (bell_gate, GATE_BOXES, 211),
    "borgo_town_wall": (lambda mb, R: town_wall(mb, R, 0), [walls(2.0, .40, 0, 2.6)], 223),
    "borgo_town_wall_b": (lambda mb, R: town_wall(mb, R, 1), [walls(2.0, .40, 0, 2.55)], 227),
    "borgo_wall_pillar": (wall_pillar, [walls(.60, .60, 0, 3.4)], 229),
    "borgo_burnt_fence": (burnt_fence, [walls(1.52, .14, 0, 1.0)], 233),
    "borgo_burnt_tree": (burnt_tree, [walls(.25, .25, 0, 2.0)], 239),
    # la chiazza e' solo da guardare: la collisione e' una lastra sotto il terreno (in catalogo "collide": "none")
    "borgo_burnt_ground": (burnt_ground, [walls(2.3, 2.3, -.12, -.02)], 241),
    "borgo_shelter": (shelter, [((-1.80, 1.15, 0), (1.80, 1.45, 2.2)),
                                ((-1.87, -.15, 0), (-1.57, 1.30, .80)), ((1.57, -.15, 0), (1.87, 1.30, .80)),
                                ((-1.83, -1.41, 0), (-1.61, -1.19, 2.3)), ((1.61, -1.41, 0), (1.83, -1.19, 2.3))], 251),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "borgo_gate_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
