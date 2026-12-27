"""Rovine e resti delle Pianure (tavola concept 122), in Blender, zero crediti (D-055): arco in rovina, fornace
crollata, angolo di casa con camino, recinto di funi su cavalletti, muro con finestra.
Uso: python hollow_plains_ruins.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py (lette, non modificate), atlante di hp_house_kit: nessuna texture nuova.
X = larghezza, Z in alto, -Y davanti. Misure in ruins_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

# pietra crema calda della tavola
CUT = ((1.0, .97, .88), (1.0, .93, .80), (1.0, .99, .93), (.94, .84, .68))
SOOT = (.20, .15, .12)
TIMBER_DARK = (.55, .42, .32)


def block(mb, R, c, size, yaw=0.0, tilt=0.0, tint=None, ground=0.0):
    """Concio squadrato leggero (i ruderi ne usano centinaia)."""
    rock(mb, random.Random(R.random()), c, size, tint or R.choice(CUT), sq=8.0, chips=4, rough=.045, ground=ground,
         n=(3, 2, 1), period=.7, rot=Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y'))


def rubble(mb, R, count, box, smin=.14, smax=.42):
    """Macerie leggere (la versione delle primitive costa il triplo dei triangoli)."""
    for i in range(count):
        s = R.uniform(smin, smax)
        x, y = R.uniform(box[0], box[1]), R.uniform(box[2], box[3])
        r = random.Random(R.random())
        if LOD == 2 and s < (smin + smax) / 2:
            continue
        rock(mb, r, (x, y, s * .2), (s * 1.3, s, s * .6), r.choice(CUT), sq=4.5, chips=5, ground=0.0, n=(3, 2, 1),
             period=.6, rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(r.uniform(-.35, .35), 4, 'X'))


def place(mb, start, M):
    """Sposta con la matrice M i vertici aggiunti dopo l'indice `start`."""
    for i in range(start, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def timber(mb, R, a, b, r0, r1=None, wob=.08):
    log(mb, random.Random(R.random()), a, b, r0, r1 or r0 * .92, wob=wob)


def board(mb, R, c, size, rot=None, long=0):
    plank(mb, random.Random(R.random()), c, size, rot, long)


def band(mb, R, c, size, rot=None):
    """Fascia di rame arrugginito con due borchie."""
    rot = rot or Matrix()
    rock(mb, random.Random(R.random()), c, size, RUST, sq=14, chips=0, rough=.01, rot=rot, n=(3, 2, 1))
    if LOD == 0:
        for s in (-1, 1):
            p = Vector(c) + rot @ Vector((s * size[0] * .3, -size[1] / 2 - .004, 0))
            rock(mb, random.Random(R.random()), p, (.035, .025, .035), (.55, .30, .18), sq=2, chips=0, n=(2, 2, 1))


def ring(mb, R, c, radius, r=.018, region_axis='XZ'):
    """Anello di ferro o fune arrotolata (XZ = appeso, XY = a terra)."""
    seg = (14, 8, 5)[LOD]
    c = Vector(c)
    pts = []
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        d = Vector((math.cos(a), 0, math.sin(a))) if region_axis == 'XZ' else Vector((math.cos(a), math.sin(a), 0))
        pts.append(c + d * radius)
    for p, q in zip(pts, pts[1:]):
        log(mb, random.Random(R.random()), p, q, r, r, wob=.03, seg=1, ends=(0, 0))


def tufts_at(mb, R, spots, n=18, h=(.20, .55), z=-.03):
    n = int(n * .65)
    for i, (x, y) in enumerate(spots):
        grass_clump(mb, R, x, y, n, R.uniform(*h), spread=.11, ears=i % 3 == 0, z=z)


def wall(mb, R, origin, yaw, length, th, prof, holes=(), course=.28):
    """Muro di conci lungo X locale (0..length): prof(u) = quota della cresta, holes = [(u0, u1, z0, z1)]."""
    start = len(mb.v)
    k = 0
    while True:
        z0 = k * course - .06 if k else -.12
        z1 = (k + 1) * course - .06
        zm = (z0 + z1) / 2
        if zm > max(prof(length * i / 40) for i in range(41)):
            break
        spans = [(0.0, length)]
        for a, b, lo, hi in holes:
            if lo - .06 < zm < hi - .06:
                spans = [p for s, e in spans for p in ((s, min(e, a)), (max(s, b), e)) if p[1] - p[0] > .06]
        for s, e in spans:
            x = s
            first = True
            while x < e - .01:
                w = R.uniform(.40, .72) * (.6 if first and k % 2 else 1)
                first = False
                if e - x - w < .24:
                    w = e - x
                if zm <= prof(x + w / 2):
                    out = .05 if (x < .01 or x + w > length - .01) else 0
                    block(mb, R, (x + w / 2, R.uniform(-.025, .025), (z0 + z1) / 2),
                          (w * 1.01 + out * R.random(), th * R.uniform(.93, 1.08), (z1 - z0) * 1.04),
                          yaw=R.uniform(-.035, .035), tilt=R.uniform(-.025, .025))
                x += w
        k += 1
    place(mb, start, Matrix.Translation(Vector(origin)) @ Matrix.Rotation(yaw, 4, 'Z'))


def profile(*pts):
    """Cresta spezzata: interpolazione lineare fra punti (u, z)."""
    def f(u):
        for (a, za), (b, zb) in zip(pts, pts[1:]):
            if a <= u <= b:
                return za + (zb - za) * (u - a) / (b - a)
        return pts[0][1] if u < pts[0][0] else pts[-1][1]
    return f


def paving(mb, R, x0, x1, y0, y1, count):
    """Lastre piatte affioranti, calpestabili."""
    for _ in range(count):
        s = R.uniform(.22, .48)
        r = random.Random(R.random())
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        if LOD == 2:
            continue
        rock(mb, r, (x, y, -.02), (s * 1.3, s, .07), r.choice(CUT), sq=5, chips=6, rough=.09, n=(3, 2, 1),
             rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z'))


def voussoirs(mb, R, cx, y, spring, r_in, ring_w, depth, count):
    """Ghiera di conci a tutto sesto nel piano XZ."""
    for i in range(count):
        a = math.pi * (i + .5) / count
        mid = r_in + ring_w / 2
        step = math.pi * mid / count
        key = i == count // 2
        block(mb, R, (cx - math.cos(a) * mid, y + R.uniform(-.02, .02), spring + math.sin(a) * mid),
              (step * 1.02, depth * R.uniform(.95, 1.05), ring_w * (1.12 if key else R.uniform(.92, 1.04))),
              tilt=a - math.pi / 2, ground=None)


# ---------- 1. arco in rovina: piedritti, ghiera, mensola di legno a sinistra, ammorsature rotte a destra
def ruin_arch(mb, R):
    spring = 2.02
    for side in (-1, 1):
        cx = side * 1.03
        z, k = -.12, 0
        while z < spring - .02:
            h = min(.34, spring - z)
            w = .56 * (1.16 if k == 0 else 1.0)
            parts = ((0, 1),) if k % 2 else ((0, .5), (.5, 1))
            for u0, u1 in parts:                              # in profondita': conci di testa e di fascia alternati
                d = .66 * (u1 - u0)
                block(mb, R, (cx + R.uniform(-.02, .02), -.33 + .66 * u0 + d / 2, z + h / 2),
                      (w * R.uniform(.95, 1.05), d * 1.02, h * 1.03), yaw=R.uniform(-.035, .035))
            z += h
            k += 1
    voussoirs(mb, R, 0, 0, spring, .75, .46, .64, 11)
    # sperone diroccato a destra: conci sporgenti a scalare
    z = -.1
    for k, w in enumerate((.66, .60, .46, .52, .34, .42, .24, .30)):
        x = 1.31
        while x < 1.31 + w - .1:
            bw = min(R.uniform(.26, .42), 1.31 + w - x)
            block(mb, R, (x + bw / 2, R.uniform(-.08, .08), z + .15), (bw * 1.04, R.uniform(.46, .66), .31),
                  yaw=R.uniform(-.14, .14), tilt=R.uniform(-.08, .08))
            x += bw
        z += .29
    block(mb, R, (1.16, 0, 2.55), (.38, .52, .30), tilt=.5, ground=None)
    block(mb, R, (.93, .02, 2.98), (.34, .5, .26), tilt=.75, ground=None)
    # architrave di legno rotto a sinistra, con montante e saetta
    for dy, dz, x0 in ((-.17, 0, -2.0), (.17, .02, -1.86)):
        board(mb, R, ((x0 - .62) / 2, dy, 3.04 + dz), (-.62 - x0, .30, .17))
    board(mb, R, (-1.33, 0, 3.17), (1.20, .50, .08))
    timber(mb, R, (-1.47, .12, -.2), (-1.46, .12, 2.95), .11, .095)
    timber(mb, R, (-1.47, .12, 2.40), (-1.04, .12, 2.96), .065)
    band(mb, R, (-1.33, -.17, 3.05), (.11, .35, .21))
    paving(mb, R, -1.0, 1.1, -1.1, 1.1, 16)
    block(mb, R, (.95, -.78, .11), (.52, .34, .25), yaw=.35)
    rubble(mb, R, 12, (1.3, 2.4, -.8, .6), .14, .36)
    rubble(mb, R, 7, (-2.1, -1.2, -.7, .6), .12, .30)
    grass_clump(mb, R, .55, 0, 16, .42, spread=.07, z=3.16)
    tufts_at(mb, R, ((-1.55, -.4), (-1.3, .5), (-1.95, .1), (1.5, -.5), (1.95, .15), (1.55, .55), (2.2, -.35),
                     (-.75, .55), (.8, .6), (-1.0, -.55)), 22, (.3, .8))


# ---------- 2. fornace crollata: tino di conci, bocca ad arco con griglia, cappa di assi caduta
def ruin_kiln(mb, R):
    door = .50                                               # mezza larghezza della bocca
    spring = .90

    def top(a):                                              # a = angolo dal fronte (0 = -Y), + verso +X
        d = math.atan2(math.sin(a), math.cos(a))
        if -2.1 < d < .25:
            return 2.45
        if .25 <= d < 1.5:
            return 2.45 - .55 * (d - .25) / 1.25
        return 1.35 + .35 * math.sin(d * 5.0)

    z, k = -.12, 0
    while z < 2.45:
        h = .26
        zm = z + h / 2
        radius = 1.36 - .11 * max(0, zm)                     # tino rastremato
        count = max(12, int(2 * math.pi * radius / .52))
        gap = 0.0
        if zm < spring + door + .28:
            reach = door + .12 if zm < spring else math.sqrt(max(0, (door + .30) ** 2 - (zm - spring) ** 2))
            gap = math.asin(min(1, reach / radius))
        span = 2 * math.pi - 2 * gap
        count = max(3, int(count * span / (2 * math.pi)))
        cuts = [gap] + [gap + span * (i + (.5 if k % 2 else 0) + R.uniform(-.12, .12)) / count
                        for i in range(0 if k % 2 else 1, count)] + [gap + span]
        for a0, a1 in zip(cuts, cuts[1:]):
            a = (a0 + a1) / 2
            if zm > top(a) or a1 - a0 < .05:
                continue
            block(mb, R, (radius * math.sin(a), -radius * math.cos(a), zm),
                  ((a1 - a0) * radius * 1.03, .34 * R.uniform(.92, 1.08), h * 1.05), yaw=a)
        z += h
        k += 1
    # bocca: stipiti, ghiera e soglia
    for side in (-1, 1):
        zz = -.1
        while zz < spring - .05:
            h = min(.34, spring - zz)
            block(mb, R, (side * (door + .14), -1.30, zz + h / 2), (.30, .46, h * 1.03), yaw=R.uniform(-.04, .04))
            zz += h
    voussoirs(mb, R, 0, -1.30, spring, door, .30, .46, 9)
    for x in (-.34, .34):
        block(mb, R, (x, -1.34, .02), (.68, .55, .14))
    # interno annerito e griglia di ferro tonda
    for i in range(11):
        a = -1.25 + .25 * i
        x, y = .80 * math.sin(a), .80 * math.cos(a) - .42
        rock(mb, random.Random(R.random()), (x, y, .68), (.26, .14, 1.55), SOOT, sq=8, chips=0, n=(3, 2, 1),
             rot=Matrix.Rotation(-a, 4, 'Z'))
    for i in range(6):
        x = -.33 + .132 * i
        yy = -.62 - .22 * math.sqrt(max(0, 1 - (x / .40) ** 2))
        band_h = .82 if abs(x) < .3 else .66
        rock(mb, random.Random(R.random()), (x, yy, .08 + band_h / 2), (.040, .040, band_h), (.42, .26, .18), sq=8,
             chips=0, n=(2, 2, 1))
    for zz in (.22, .48, .74):
        for x0, x1 in ((-.36, -.12), (-.12, .12), (.12, .36)):
            y0 = -.62 - .22 * math.sqrt(max(0, 1 - (x0 / .40) ** 2))
            y1 = -.62 - .22 * math.sqrt(max(0, 1 - (x1 / .40) ** 2))
            timber(mb, R, (x0, y0 - .03, zz), (x1, y1 - .03, zz), .022)
    for i in range(14):                                      # mattoni e cenere sul fondo
        s = R.uniform(.12, .24)
        rock(mb, random.Random(R.random()), (R.uniform(-.45, .45), R.uniform(-1.05, -.2), s * .2),
             (s * 1.3, s, s * .6), R.choice((SOOT, (.55, .40, .30))), chips=3, n=(2, 2, 1))
    # trave sporgente a sinistra in alto e mensola
    board(mb, R, (-1.33, -.30, 1.98), (1.10, .20, .16), rot=Matrix.Rotation(.06, 4, 'Y'))
    board(mb, R, (-1.33, .02, 1.95), (.85, .18, .10), rot=Matrix.Rotation(.10, 4, 'Y'))
    # telo di ruggine gettato sul bordo, a destra del fronte
    s = len(mb.v)
    cloth(mb, R, (-.36, 0, 0), (.36, 0, 0), .90, RUST, ragged=.5)
    place(mb, s, Matrix.Translation(Vector((1.01, -1.01, 1.78))) @ Matrix.Rotation(.80, 4, 'Z'))
    timber(mb, R, (.72, -1.24, 1.82), (1.29, -.72, 1.78), .035)
    # cappa di assi a cono, rovesciata contro il fianco destro
    s = len(mb.v)
    nb = (14, 14, 7)[LOD]
    tall, rad = 1.20, .66
    slope = math.atan2(rad - .10, tall)
    for i in range(nb):
        a = 2 * math.pi * i / nb
        rot = Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-slope, 4, 'Y')
        rm = (rad + .10) / 2
        ln = math.hypot(tall, rad - .10) * R.uniform(.90, 1.06)
        board(mb, R, (rm * math.cos(a), rm * math.sin(a), tall / 2),
              (.045, 2 * math.pi * rm / nb * (14 / nb) * .98, ln), rot=rot, long=2)
    for zz in (.22, .80):
        rr = rad + (.10 - rad) * zz / tall + .035
        ring(mb, R, (0, 0, zz), rr, .028, 'XY')
    place(mb, s, Matrix.Translation(Vector((1.85, -.35, .42))) @ Matrix.Rotation(.62, 4, 'Y')
          @ Matrix.Rotation(-.25, 4, 'X'))
    block(mb, R, (1.20, -1.55, .15), (.66, .36, .30), yaw=.42)
    block(mb, R, (1.35, -.95, .17), (.48, .40, .34), yaw=-.5, tilt=.2)
    rubble(mb, R, 18, (.8, 2.3, -1.6, .9), .12, .34)
    rubble(mb, R, 10, (-2.0, -.9, -1.5, .8), .12, .30)
    tufts_at(mb, R, ((-1.6, -.6), (-1.75, .2), (-1.1, -1.45), (.75, -1.75), (2.2, -.9), (2.3, .25), (1.5, .9),
                     (-1.0, 1.35), (.3, 1.5), (-.95, -1.7)), 20, (.25, .65))


# ---------- 3. angolo di casa crollata con camino
def ruin_house_corner(mb, R):
    # fondo: da sinistra (angolo col camino) a destra, col timpano spezzato
    wall(mb, R, (-2.35, 1.55, 0), 0, 4.7, .44,
         profile((0, 3.05), (1.0, 2.75), (2.2, 3.35), (2.75, 3.6), (3.4, 2.7), (4.0, 2.0), (4.7, .7)),
         holes=((2.45, 2.85, 2.2, 2.76),))
    # fianco sinistro: porta architravata, poi scende verso il fronte
    wall(mb, R, (-2.35, -1.75, 0), math.pi / 2, 3.08, .44,
         profile((0, 1.7), (.35, 2.55), (1.9, 2.5), (2.4, 2.85), (3.08, 3.05)), holes=((.75, 1.75, -.2, 2.2),))
    # fronte: muretto basso mezzo crollato con finestra bassa
    wall(mb, R, (-2.13, -1.75, 0), 0, 2.35, .40, profile((0, 1.45), (.9, 1.4), (1.5, .95), (2.35, .35)))
    # camino sull'angolo: canna di conci e cappello
    z = 2.72
    while z < 4.20:
        for dx, dy, sx, sy in ((0, -.19, .60, .24), (0, .19, .60, .24), (-.19, 0, .24, .24), (.19, 0, .24, .24)):
            block(mb, R, (-2.28 + dx, 1.52 + dy, z + .135), (sx, sy, .28), ground=None)
        z += .27
    for dx, dy, sx, sy in ((0, -.25, .76, .24), (0, .25, .76, .24), (-.26, 0, .24, .28), (.26, 0, .24, .28)):
        block(mb, R, (-2.28 + dx, 1.52 + dy, z + .10), (sx, sy, .22), tint=CUT[2], ground=None)
    # architravi, anta rotta
    board(mb, R, (-2.37, -.50, 2.29), (.52, 1.30, .17), long=1)
    board(mb, R, (.30, 1.55, 2.85), (.66, .52, .13))
    for i, ht in enumerate((2.0, 1.72, .9)):
        board(mb, R, (-2.30, -.90 + .24 * i, ht / 2), (.07, .22, ht), rot=Matrix.Rotation(.02 * i, 4, 'X'), long=2)
    # travetti del solaio appoggiati al muro di fondo, piu' la trave di bordo
    for i, x in enumerate((-.55, -.05, .42, .90)):
        timber(mb, R, (x, 1.75, 2.72 - .02 * i), (x + .06, R.uniform(.15, .55), 2.45 - .05 * i), .085, .07)
    board(mb, R, (.20, .85, 2.66), (1.85, .15, .11), rot=Matrix.Rotation(.04, 4, 'Y'))
    # trave caduta fra il fianco e il muretto
    timber(mb, R, (-2.62, .10, 2.42), (-.55, -1.70, 1.42), .13, .11)
    band(mb, R, (-2.30, -.18, 2.28), (.20, .34, .28), Matrix.Rotation(-.72, 4, 'Z'))
    # telo su un bastone e anello con la fune sul muretto
    timber(mb, R, (-1.72, -2.01, 1.20), (-.80, -2.01, 1.16), .030)
    cloth(mb, R, (-1.60, -1.99, 1.17), (-.95, -1.99, 1.14), .82, RUST, ragged=.4)
    ring(mb, R, (-.55, -1.98, .92), .09, .022)
    rope(mb, R, (-.55, -2.0, .84), (-.46, -2.02, .34), r=.026)
    rope(mb, R, (-.46, -2.02, .34), (-.10, -2.08, .06), r=.026)
    # assi cadute, conci sparsi, pavimento
    board(mb, R, (.62, -1.65, .28), (1.10, .18, .10), rot=Matrix.Rotation(.45, 4, 'Y'))
    board(mb, R, (1.00, -1.90, .09), (1.05, .17, .10), rot=Matrix.Rotation(.35, 4, 'Z'))
    paving(mb, R, -1.9, .6, -1.3, 1.1, 18)
    for x, y, s in ((1.5, .7, .42), (1.9, 1.05, .34), (-1.6, .9, .40), (-1.25, 1.1, .32), (.5, -2.1, .36)):
        block(mb, R, (x, y, s * .35), (s * 1.3, s * .85, s * .75), yaw=R.uniform(-1, 1), tilt=R.uniform(-.2, .2))
    rubble(mb, R, 16, (.3, 2.5, -1.4, 1.3), .12, .36)
    rubble(mb, R, 9, (-2.9, -1.8, -2.3, -1.2), .12, .30)
    rubble(mb, R, 8, (-1.8, .2, -.6, 1.2), .10, .24)
    tufts_at(mb, R, ((-2.8, -1.2), (-2.75, .6), (-2.8, 1.7), (-1.9, -2.15), (-.9, -2.2), (.15, -2.15), (1.4, -1.5),
                     (2.3, .2), (2.55, 1.35), (.9, 1.9), (-1.0, 1.95), (-1.75, .5), (.2, .3), (.75, .95),
                     (-.6, 1.15)), 22, (.25, .7))


# ---------- 4. recinto di funi su cavalletti: due plinti di conci, pali a puntone, assi spezzate
def rope_trestle_fence(mb, R):
    for side in (-1, 1):
        cx = side * 1.62
        for z, parts in ((.11, (-.30, .10, .44)), (.33, (-.14, .28))):
            for i, dx in enumerate(parts):
                block(mb, R, (cx + side * dx * .8, R.uniform(-.03, .03), z), (.40 if z < .2 else .42, .46, .23),
                      yaw=R.uniform(-.07, .07))
        # palo maestro e puntone esterno
        top = Vector((cx - side * .02, 0, 1.78 if side < 0 else 1.55))
        foot = Vector((cx - side * .30 if side < 0 else cx + .02, 0, -.1))
        timber(mb, R, foot, top, .105, .09)
        timber(mb, R, (cx + side * .68, -.04, .34), (cx + side * .06, -.02, top.z - .36), .075, .065)
        zb = top.z - .42
        px = foot.x + (top.x - foot.x) * (zb + .1) / (top.z + .1)
        band(mb, R, (px, -.01, zb), (.24, .24, .11))
        ring(mb, R, (px + side * -.02, -.15, zb - .14), .085, .022)
        lashing(mb, R, (px, 0, zb - .02), .12, .10, coils=3)
    # fune a cappio a sinistra e tiranti
    rope(mb, R, (-1.66, -.17, 1.12), (-1.58, -.18, .62), r=.022)
    rope(mb, R, (-1.50, -.17, 1.12), (-1.58, -.18, .62), r=.022)
    rope(mb, R, (-1.54, -.06, 1.34), (-1.08, -.08, .98), sag=.06)
    rope(mb, R, (1.56, -.12, .98), (1.62, -.16, .45), r=.022)
    # montantini
    for x0, x1, h in ((-1.20, -.98, 1.02), (1.10, 1.02, .98)):
        board(mb, R, ((x0 + x1) / 2, -.08, h / 2), (.14, .09, h + .08),
              rot=Matrix.Rotation(math.atan2(x1 - x0, h), 4, 'Y'), long=2)
        band(mb, R, (x1 - (x1 - x0) * .15, -.09, h - .15), (.19, .14, .10))
    # traversa alta incurvata
    pts = [(-1.15, .92), (-.55, .76), (0, .72), (.55, .77), (1.50, .97)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        board(mb, R, ((xa + xb) / 2, -.13, (za + zb) / 2), (math.hypot(xb - xa, zb - za) + .03, .085, .15),
              rot=Matrix.Rotation(-math.atan2(zb - za, xb - xa), 4, 'Y'))
    # traversa bassa rotta in due
    board(mb, R, (-.58, -.10, .42), (1.00, .06, .14), rot=Matrix.Rotation(.33, 4, 'Y'))
    board(mb, R, (.62, -.10, .24), (.92, .06, .13), rot=Matrix.Rotation(-.20, 4, 'Y'))
    lashing(mb, R, (.02, -.13, .72), .10, .09, coils=3)
    ring(mb, R, (.02, -.20, .56), .055, .016)
    cloth(mb, R, (.86, -.17, .40), (1.10, -.17, .36), .34, RUST, ragged=.45)
    for i, rr in enumerate((.27, .22, .17)):                 # fune arrotolata a terra
        ring(mb, R, (.95, -.62, .03 + .022 * i), rr, .024, 'XY')
    rubble(mb, R, 16, (-2.3, 2.3, -.65, .45), .09, .26)
    tufts_at(mb, R, ((-2.3, .1), (-2.05, -.4), (-1.3, .32), (-.8, -.3), (-.2, .25), (.4, -.25), (.7, .3),
                     (1.35, -.4), (2.25, .2), (-1.6, .42)), 18, (.18, .42))
    grass_clump(mb, R, -2.35, .15, 34, 1.05, spread=.10)


# ---------- 5. muro con finestra: modulo di rovina con davanzale, architrave e anta
def ruin_wall_window(mb, R):
    wall(mb, R, (-1.6, 0, 0), 0, 3.2, .46,
         profile((0, 1.25), (.45, 2.05), (.95, 2.62), (2.0, 2.45), (2.35, 1.85), (2.8, 1.35), (3.2, .75)),
         holes=((1.05, 1.95, .90, 1.96),))
    board(mb, R, (-.10, 0, 2.00), (1.24, .56, .17))                                  # architrave
    block(mb, R, (-.10, -.04, .87), (1.10, .60, .12), tint=CUT[2], ground=None)      # davanzale
    for x in (-.52, .32):
        board(mb, R, (x, .02, 1.40), (.07, .14, 1.02), long=2)
    board(mb, R, (-.10, .02, 1.40), (.055, .08, 1.00), rot=Matrix.Rotation(.05, 4, 'Y'), long=2)
    board(mb, R, (-.10, .02, 1.48), (.82, .07, .055))
    # anta rotta appesa fuori
    rot = Matrix.Rotation(.13, 4, 'Y')
    for i in range(3):
        ht = (.95, .90, .62)[i]
        board(mb, R, (.46 + .13 * i, -.29, 1.88 - ht / 2 - .05 * i), (.12, .045, ht), rot=rot, long=2)
    for z in (1.68, 1.22):
        band(mb, R, (.56, -.32, z), (.36, .03, .065), rot)
    # trave con fascia in testa al muro e telo legato
    timber(mb, R, (-1.55, -.04, 2.10), (-.62, -.02, 2.66), .085, .075)
    band(mb, R, (-.98, -.04, 2.44), (.13, .22, .22), Matrix.Rotation(-.54, 4, 'Y'))
    cloth(mb, R, (-1.30, -.27, 1.45), (-.82, -.27, 1.50), .70, RUST, ragged=.45)
    timber(mb, R, (-1.38, -.28, 1.45), (-.74, -.28, 1.51), .028)
    block(mb, R, (1.25, -.62, .13), (.52, .34, .28), yaw=.45, tilt=.15)
    block(mb, R, (-.35, -.70, .09), (.40, .30, .20), yaw=-.3)
    rubble(mb, R, 12, (-1.8, 1.9, -.85, -.35), .10, .32)
    rubble(mb, R, 8, (-1.6, 1.8, .35, .8), .10, .28)
    tufts_at(mb, R, ((-1.75, -.25), (-1.2, -.5), (-.6, .42), (.05, -.45), (.75, -.55), (1.55, -.3), (1.8, .2),
                     (.9, .45), (-1.6, .4)), 20, (.22, .65))


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "ruin_arch": (ruin_arch, [((-1.72, -.36, 0), (-.75, .36, 2.05)), ((.75, -.36, 0), (1.36, .36, 2.05)),
                              ((1.36, -.30, 0), (1.90, .30, 1.20)), ((-.95, -.33, 2.55), (.95, .33, 3.20))], 307),
    "ruin_kiln": (ruin_kiln, [((-1.45, -.75, 0), (1.45, 1.30, 1.45)), ((-1.20, -1.52, 0), (1.20, -.75, 1.45)),
                              ((-1.15, -1.15, 1.45), (1.15, .80, 2.40)), ((1.40, -.85, 0), (2.45, .15, .95))], 311),
    "ruin_house_corner": (ruin_house_corner, [
        ((-2.58, 1.32, 0), (1.45, 1.78, 2.55)), ((1.45, 1.32, 0), (2.40, 1.78, 1.05)),
        ((-2.58, -1.95, 0), (-2.12, -1.00, 2.20)), ((-2.58, .00, 0), (-2.12, 1.32, 2.60)),
        ((-2.12, -1.96, 0), (-.90, -1.54, 1.40)), ((-.90, -1.96, 0), (.20, -1.54, .80))], 313),
    "rope_trestle_fence": (rope_trestle_fence, [((-2.2, -.24, 0), (-1.25, .24, 1.0)),
                                               ((1.25, -.24, 0), (2.2, .24, 1.0)),
                                               ((-1.25, -.17, 0), (1.25, -.05, 1.0))], 317),
    "ruin_wall_window": (ruin_wall_window, [((-1.6, -.25, 0), (-.55, .25, 2.10)), ((-.55, -.25, 0), (.35, .25, .93)),
                                            ((.35, -.25, 0), (.85, .25, 2.30)), ((.85, -.25, 0), (1.6, .25, 1.20)),
                                            ((-.55, -.25, 1.95), (.35, .25, 2.45))], 331),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "ruins_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
