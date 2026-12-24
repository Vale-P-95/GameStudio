"""Angoli dei "granai e mulino" delle Hollow Plains (tavola hollow-plains-dettagli 3, i due riquadri in alto), in
Blender, zero crediti (D-055): paranco di legno col sacco appeso, carro rotto col telo, catasta con botte e sacco di
grano rovesciato, stendino corto tra due pali.
Uso: python hollow_plains_granai_corners.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_granai.py (lette, non modificate), atlante di hp_house_kit: nessuna texture nuova.
X = larghezza, Z in alto, -Y davanti. Origine a terra. Misure in granai_corners_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_granai.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("# nome: (funzione, scatole di collisione, seme)")], "hollow_plains_granai.py",
             "exec"), globals())

WOODS_R = K["WOODS"]
TAN, RED, BLUE, CREAM = (.86, .66, .40), (.78, .24, .14), (.36, .50, .66), (.98, .92, .76)
GRAIN = (1.0, .74, .30)


def tinted(mb, start, tint):
    """Moltiplica il colore dei vertici aggiunti da `start` in poi."""
    mb.c[start:] = [tuple(a * b for a, b in zip(c, tint)) for c in mb.c[start:]]


def turned(mb, start, matrix):
    """Applica una matrice ai vertici aggiunti da `start` in poi."""
    mb.v[start:] = [matrix @ Vector(v) for v in mb.v[start:]]


def around(pivot, angle, axis):
    p = Vector(pivot)
    return Matrix.Translation(p) @ Matrix.Rotation(angle, 4, axis) @ Matrix.Translation(-p)


def grid(mb, rows, region, tint, back=(0, .012, 0), shade=None):
    """Superficie a due facce da una griglia di punti (righe di uguale lunghezza)."""
    ny, nx = len(rows) - 1, len(rows[0]) - 1
    vs = [Vector(p) for row in rows for p in row]
    us = [uv(region, i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    cs = [tuple(min(1, c * (shade(i / nx, j / ny) if shade else 1)) for c in tint)
          for j in range(ny + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
          for j in range(ny) for i in range(nx)]
    mb.add(vs, fs, us, cs)
    mb.add([v + Vector(back) for v in vs], [f[::-1] for f in fs], us, cs)


def barrel(mb, R, c, rad=.30, h=.72, matrix=None):
    """Botte a doghe con cerchi di ferro; `matrix` la corica o la inclina."""
    start = len(mb.v)
    c = Vector(c)
    staves = (16, 10, 7)[LOD]
    levels = (0, .12, .3, .5, .7, .88, 1) if LOD == 0 else (0, .2, .5, .8, 1)
    swell = lambda t: rad * (.82 + .18 * math.sin(math.pi * t))
    for s in range(staves):
        a0, a1 = 2 * math.pi * s / staves, 2 * math.pi * (s + .93) / staves
        region = WOODS_R[R.randrange(8)]
        tone = R.uniform(.72, .95)
        vs, us, cs, fs = [], [], [], []
        for t in levels:
            for k, a in enumerate((a0, a1)):
                vs.append(c + Vector((swell(t) * math.cos(a), swell(t) * math.sin(a), t * h)))
                us.append(uv(region, .1 + .7 * t, .2 + .5 * k))
                cs.append((tone, tone * .86, tone * .70))
        for j in range(len(levels) - 1):
            fs.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
        mb.add(vs, fs, us, cs)
    for z in (.10, .90):                                          # fondo e coperchio incassati
        n = (16, 10, 7)[LOD]
        ring = [c + Vector((swell(z) * .96 * math.cos(6.2832 * i / n), swell(z) * .96 * math.sin(6.2832 * i / n),
                            z * h)) for i in range(n)]
        region = K["ENDS"][0]
        us = [uv(region, .5 + .46 * math.cos(6.2832 * i / n), .5 + .46 * math.sin(6.2832 * i / n)) for i in range(n)]
        mb.add(ring + [c + Vector((0, 0, z * h))], [(i, (i + 1) % n, n) for i in range(n)],
               us + [uv(region, .5, .5)], [(.40, .30, .21)] * (n + 1), smooth=False)
    for t in (.08, .30, .70, .92) if LOD < 2 else (.15, .85):
        r = swell(t) + .012
        lathe(mb, (c.x, c.y, c.z + t * h - .025), [(r - .02, 0), (r, .006), (r, .045), (r - .02, .05)], K["IRON"],
              (.62, .50, .44), seg=(20, 12, 7))
    if matrix:
        turned(mb, start, matrix)


def heap(mb, R, x, y, radius, height, scatter):
    """Mucchietto di grano con i chicchi sparsi."""
    lathe(mb, (x, y, -.01), [(radius, 0), (radius * .72, height * .5), (radius * .34, height * .88), (.001, height)],
          STRAW[1], GRAIN, seg=(16, 10, 7))
    for _ in range((150, 45, 10)[LOD]):
        a, d = R.uniform(0, 6.283), radius * R.uniform(.7, scatter)
        p = Vector((x + d * math.cos(a), y + d * math.sin(a), .008))
        s = R.uniform(.012, .022) * (1, 1.6, 2.6)[LOD]
        mb.add([p + Vector((-s, 0, 0)), p + Vector((0, -s * .6, 0)), p + Vector((s, 0, 0)), p + Vector((0, s * .6, 0)),
                p + Vector((0, 0, s * .7))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
               [uv(STRAW[2], .2, .2), uv(STRAW[2], .5, .2), uv(STRAW[2], .8, .2), uv(STRAW[2], .5, .5),
                uv(STRAW[2], .5, .8)], [GRAIN] * 5, smooth=False)


def jug(mb, R, x, y, s=1.0, lie=False):
    """Brocca di terracotta, in piedi o coricata."""
    start = len(mb.v)
    lathe(mb, (x, y, 0), [(.001, 0), (.09 * s, .01), (.15 * s, .10 * s), (.14 * s, .19 * s), (.07 * s, .26 * s),
                          (.055 * s, .31 * s), (.085 * s, .34 * s), (.055 * s, .34 * s), (.001, .30 * s)],
          K["TERRA"], (R.uniform(.85, 1.0), .66, .48), seg=(14, 9, 6))
    if lie:
        turned(mb, start, around((x, y, .15 * s), math.radians(96), 'Y'))


def straw(mb, R, box3, count, z=0.0, length=.3):
    """Steli di paglia sparsi e quasi piatti."""
    x0, x1, y0, y1 = box3
    for _ in range((count, count // 3, count // 9)[LOD]):
        blade(mb, random.Random(R.random()), (R.uniform(x0, x1), R.uniform(y0, y1), z), R.uniform(.6, 1.1) * length,
              .012 * (1, 2, 4)[LOD], R.uniform(1.0, 1.35), R.uniform(0, 6.283), 1, .75)


# ---------- funi leggere: quelle di hollow_plains_entry.py costano troppi triangoli per questi angoli
def strand(mb, R, a, b, radius):
    n = K["C"].log_n
    K["C"].log_n = (5, 4, 3)[LOD]
    log(mb, random.Random(R.random()), a, b, radius, radius, wob=.04, seg=2 if LOD == 0 else 1, ends=(0, 0))
    K["C"].log_n = n


def rope(mb, R, a, b, sag=.0, r=.028):
    a, b = Vector(a), Vector(b)
    steps = (9, 6, 3)[LOD]
    pts = [a.lerp(b, i / steps) - Vector((0, 0, sag * 4 * (i / steps) * (1 - i / steps))) for i in range(steps + 1)]
    for p, q in zip(pts, pts[1:]):
        strand(mb, R, p, q, r)


def lashing(mb, R, c, radius, height, coils=4):
    if LOD == 2:
        return
    seg = (9, 6)[LOD]
    for k in range(coils):
        z = c[2] + (k / coils - .5) * height
        ring = [Vector((c[0] + radius * math.cos(6.283 * i / seg), c[1] + radius * math.sin(6.283 * i / seg),
                        z + .012 * math.sin(i))) for i in range(seg + 1)]
        for p, q in zip(ring, ring[1:]):
            strand(mb, R, p, q, .017)


BURLAP = (.70, .60, .46)


def burlap(mb, R, c, profile, squash=.82, folds=.09, tint=BURLAP, ragged=.0):
    """Sacco di tela: giro a pieghe verticali, fianchi schiacciati e gonfi disuguali; profile = [(raggio, z)]."""
    n = (22, 13, 8)[LOD]
    ph = R.uniform(0, 6.3)
    vs, us, cs, fs = [], [], [], []
    for j, (rad, z) in enumerate(profile):
        for i in range(n + 1):
            a = 6.283 * (i % n) / n
            crease = math.sin(a * 7 + ph + z * 9) * .6 + math.sin(a * 3 - ph + z * 17) * .4
            k = rad * (1 + folds * crease)
            dz = ragged * math.sin(a * 5 + ph) if j == len(profile) - 1 else .012 * math.sin(a * 4 + j * 2.1 + ph)
            vs.append((c[0] + k * math.cos(a), c[1] + k * squash * math.sin(a), c[2] + z + dz))
            us.append(uv(K["CLOTH"], abs((i / n * 2) % 2 - 1), .05 + .9 * j / (len(profile) - 1)))
            shade = .90 + .16 * crease
            cs.append(tuple(v * shade for v in tint))
    m = n + 1
    for j in range(len(profile) - 1):
        for i in range(n):
            fs.append((j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i))
    mb.add(vs, fs, us, cs)


def sack(mb, R, x, y, z, s=1.0):
    """Sacco di grano legato: pancia cadente, collo stretto, orecchie di tela e spago."""
    shape = ((.001, 0), (.19, .015), (.27, .07), (.28, .17), (.235, .30), (.17, .41), (.09, .49), (.055, .53),
             (.075, .57), (.125, .65))
    burlap(mb, R, (x, y, z), [(r * s, h * s) for r, h in shape], ragged=.035 * s)
    lashing(mb, R, (x, y, z + .53 * s), .064 * s, .035 * s, 3)
    rope(mb, R, (x, y - .06 * s, z + .53 * s), (x + .09 * s, y - .13 * s, z + .40 * s), r=.011)


# ---------- 1. paranco: palo con braccio, carrucola e sacco appeso
TIP = Vector((1.62, 0, 3.66))


def hoist(mb, R):
    r = random.Random(R.random())
    log(mb, r, (0, 0, -.25), (0, 0, 3.95), .16, .13, wob=.07)
    for i in range(7):                                            # piede di pietre
        a = 6.283 * i / 7
        stone(mb, R, (.27 * math.cos(a), .27 * math.sin(a), .07), (.28, .26, .22), yaw=a, n=(5, 3, 2))
    log(mb, r, (-.42, 0, 3.22), (TIP.x + .16, 0, TIP.z + .03), .11, .085, wob=.05)         # braccio
    log(mb, r, (.03, 0, 2.35), (.98, 0, 3.42), .075, .065, wob=.08)                        # saetta
    for s in (-1, 1):                                             # puntoni al piede
        log(mb, r, (0, s * .72, -.1), (0, s * .08, 1.05), .065, .055, wob=.10)
    log(mb, r, (-.78, 0, -.1), (-.08, 0, 1.15), .065, .055, wob=.10)
    for z, coils in ((3.40, 6), (3.22, 4), (2.36, 4), (1.12, 4)):
        lashing(mb, R, (0, 0, z), .158, .14, coils)
    rope(mb, R, (-.02, -.02, 3.93), (TIP.x, -.02, TIP.z + .09), sag=.03, r=.022)          # tirante
    for x in (-.36, TIP.x + .02, .98):                            # fasce di ferro
        z = 3.22 + (x + .42) / (TIP.x + .58) * (TIP.z - 3.19)
        plank(mb, r, (x, 0, z), (.07, .24, .23), Matrix.Rotation(-.21, 4, 'Y'), long=1)
        tinted(mb, len(mb.c) - 24, (.34, .30, .30))
    # carrucola: guance, disco scanalato, perno
    wheel = TIP + Vector((0, 0, -.33))
    for s in (-1, 1):
        plank(mb, r, (wheel.x, s * .075, wheel.z + .07), (.19, .035, .36), long=2)
    n = (16, 10, 7)[LOD]
    for i in range(n):
        a0, a1 = 6.283 * i / n, 6.283 * (i + 1) / n
        log(mb, r, wheel + Vector((.12 * math.cos(a0), 0, .12 * math.sin(a0))),
            wheel + Vector((.12 * math.cos(a1), 0, .12 * math.sin(a1))), .035, .035, wob=0, seg=2, ends=(0, 0))
    log(mb, r, wheel + Vector((0, -.11, 0)), wheel + Vector((0, .11, 0)), .045, .045, wob=0)
    for i in range(4):
        d = Vector((math.cos(i * 1.5708 + .4), 0, math.sin(i * 1.5708 + .4))) * .12
        log(mb, r, wheel, wheel + d, .018, .018, wob=0, ends=(0, 0))
    rope(mb, R, TIP, wheel + Vector((0, 0, .22)), r=.03)
    # fune: scende al sacco da un lato, torna alla galloccia del palo dall'altro
    base, s = .42, 1.45
    top = Vector((wheel.x + .14, 0, base + .58 * s))
    rope(mb, R, wheel + Vector((.14, 0, 0)), top + Vector((0, 0, .04)), r=.024)
    for z, rad in ((.12, .055), (.04, .07)):                      # nodo sopra il sacco
        lathe(mb, (top.x, 0, top.z + z), [(.001, 0), (rad, .04), (rad * .8, .09), (.001, .12)], K["CLOTH"],
              (.62, .48, .28), seg=(10, 7, 5))
    sack(mb, R, top.x, 0, base, s)
    rope(mb, R, wheel + Vector((-.11, 0, .05)), (.19, -.05, 1.42), sag=.06, r=.022)
    log(mb, r, (.15, -.20, 1.42), (.15, .12, 1.42), .03, .028, wob=0)
    rope(mb, R, (.18, -.08, 1.40), (.22, -.17, .08), sag=-.05, r=.022)
    for k, rad in enumerate((.20, .17, .14)):                     # rotolo di fune a terra
        lashing(mb, R, (.36, -.34, .04 + k * .035), rad, .03, 2)
    # fune a festone sotto il braccio con due teli stesi
    a, b = Vector((.05, -.17, 2.82)), Vector((1.16, -.12, 3.32))
    rope(mb, R, a, b, sag=.34, r=.02)
    on = lambda t: a.lerp(b, t) - Vector((0, 0, .34 * 4 * t * (1 - t)))
    cloth(mb, R, on(.18), on(.48), 1.02, TAN, ragged=.18)
    cloth(mb, R, on(.54), on(.76), .88, RED, ragged=.3)
    heap(mb, R, 1.66, -.08, .17, .05, 2.6)
    for x, y in ((-.3, .3), (.3, .36), (-.4, -.3)):
        grass_clump(mb, R, x, y, 18, R.uniform(.22, .42), spread=.10)


HOIST_BOXES = [box((0, 0, 1.95), (.32, .32, 3.9)), box((1.76, 0, .85), (.72, .72, .86))]


# ---------- 2. carro agricolo rotto col telo buttato sopra
AXLE_Z, WHEEL_R = .56, .56


def arc_band(mb, R, r0, r1, width, a0, a1, region, tint):
    """Settore di corona nel piano XZ, centrato nell'origine: cerchione o ferro."""
    n = max(3, int((a1 - a0) / 6.283 * (36, 20, 12)[LOD]))
    vs, us, cs, fs = [], [], [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for k, (rad, y) in enumerate(((r0, -width / 2), (r1, -width / 2), (r1, width / 2), (r0, width / 2))):
            vs.append(Vector((rad * math.cos(a), y, rad * math.sin(a))))
            us.append(uv(region, abs((i / n * 3) % 2 - 1), .15 + .22 * k))
            cs.append(tint)
    for i in range(n):
        k = 4 * i
        for q in range(4):
            fs.append((k + q, k + (q + 1) % 4, k + 4 + (q + 1) % 4, k + 4 + q))
    fs += [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
    mb.add(vs, fs, us, cs, smooth=False)


def cart_wheel(mb, R, matrix, a0=0.0, a1=6.2832, spokes=8):
    """Ruota a raggi; con un arco parziale e' la ruota spaccata."""
    start = len(mb.v)
    r = random.Random(R.random())
    arc_band(mb, R, WHEEL_R - .12, WHEEL_R - .025, .10, a0, a1, WOODS_R[2], (.92, .76, .56))
    arc_band(mb, R, WHEEL_R - .025, WHEEL_R + .012, .115, a0, a1, K["IRON"], (.60, .56, .56))
    for i in range(spokes):
        a = 6.283 * i / spokes + .2
        if not a0 <= a <= a1:
            continue
        d = Vector((math.cos(a), 0, math.sin(a)))
        log(mb, r, d * .08, d * (WHEEL_R - .10), .045, .033, wob=.05)
    log(mb, r, (0, -.14, 0), (0, .14, 0), .135, .135, wob=.03)
    log(mb, r, (0, -.19, 0), (0, -.13, 0), .06, .055, wob=0)
    turned(mb, start, matrix)


def cart(mb, R):
    r = random.Random(R.random())
    start = len(mb.v)
    # cassone: longheroni, assi del fondo, sponde a doghe con montanti
    for y in (-.46, .46):
        log(mb, r, (-1.25, y, .66), (1.20, y, .66), .075, .07, wob=.05)
    for i in range(11):
        x = -1.2 + 2.3 * (i + .5) / 11
        plank(mb, r, (x, r.uniform(-.02, .02), .75), (.19, 1.06 - (.3 if i == 10 else 0), .06), long=1)
    for y, side in ((-.57, -1), (.57, 1)):
        for k, z in enumerate((.86, 1.05, 1.24)):
            x1 = 1.18 - (.55 if side > 0 and k == 2 else .12 * k if side < 0 else 0)
            plank(mb, r, ((x1 - 1.22) / 2, y, z), (x1 + 1.22, .05, .16),
                  Matrix.Rotation(r.uniform(-.015, .015), 4, 'Y'))
        for x, top in ((-1.14, 1.52), (-.38, 1.40), (.42, 1.46), (1.06, 1.14)):
            log(mb, r, (x, y * 1.08, .60), (x + r.uniform(-.04, .04), y * 1.10, top), .048, .038, wob=.12)
    for k, z in enumerate((.88, 1.08)):                           # testata
        plank(mb, r, (-1.21, 0, z), (.05, 1.12, .17), long=1)
    for x, y, h in ((1.2, -.3, .34), (1.19, .02, .18), (1.21, .33, .44)):     # testata sfondata
        plank(mb, r, (x, y, .76 + h / 2), (.05, .19, h), Matrix.Rotation(r.uniform(-.25, .25), 4, 'X'), long=2)
    log(mb, r, (-.2, -.82, AXLE_Z), (-.2, .66, AXLE_Z), .065, .065, wob=.03)
    plank(mb, r, (-.2, 0, .61), (.16, 1.0, .10), long=1)
    cart_wheel(mb, R, Matrix.Translation((-.2, -.76, AXLE_Z)))
    # fieno nel cassone
    for x, y, s in ((-.75, .1, 1.0), (-.15, -.1, .8), (.45, .15, .65)):
        rock(mb, random.Random(R.random()), (x, y, .84), (.80 * s, .80 * s, .34 * s), (1.0, .80, .40), sq=2.4,
             chips=0, rough=.20, ground=None, region=K["THATCH"], n=(8, 5, 3))
    straw(mb, R, (-1.1, .8, -.45, .45), 150, z=.90, length=.38)
    # telo buttato sulla sponda davanti: parte dentro, scavalca, pende fuori
    profile = ((-.34, 1.10), (-.48, 1.34), (-.575, 1.39), (-.66, 1.33), (-.69, 1.16), (-.70, .96), (-.72, .72))
    lows = [R.uniform(.0, .22) for _ in range(9)]
    rows = []
    for j, (y, z) in enumerate(profile):
        rows.append([(.20 + .80 * i / 8 + .05 * math.sin(j * 2.2) * (i / 8 - .5),
                      y - (.035 * math.sin(i * 2.1) if j > 2 else 0),
                      z + (lows[i] * (j - 4) / 2 if j > 4 else .012 * math.sin(i * 1.7))) for i in range(9)])
    grid(mb, rows, K["CLOTH"], RED, shade=lambda u, v: .86 + .2 * math.sin(u * 15) * v)
    # tutto il cassone si corica indietro, dove manca la ruota
    tilt = around((0, -.76, AXLE_Z), math.radians(-13), 'X')
    turned(mb, start, tilt)
    # stanghe a terra
    for y in (-.36, .36):
        a = tilt @ Vector((-1.15, y, .64))
        log(mb, r, a, (-2.35, y * .85, .05), .055, .042, wob=.08)
    for k, (x, z) in enumerate(((.05, .09), (.1, .24))):          # ceppi sotto il mozzo mancante
        plank(mb, r, (x, .50, z), (.44, .30, .15), Matrix.Rotation(.3 - .5 * k, 4, 'Z'))
    # ruota spaccata appoggiata alla coda, davanti
    lean = Matrix.Translation((1.55, -.56, .42)) @ Matrix.Rotation(-.55, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'X')
    cart_wheel(mb, R, lean, a0=-.75, a1=3.5)
    for x, y, a in ((1.3, -.95, .4), (1.75, -.2, 2.2), (.7, -1.0, -.3), (1.45, .5, 1.1)):
        plank(mb, r, (x, y, .03), (.55, .09, .045), Matrix.Rotation(a, 4, 'Z'))
    barrel(mb, R, (-1.55, -.75, -.01), .24, .56)
    jug(mb, R, -1.15, -.95, 1.1, lie=True)
    jug(mb, R, .25, -1.02, .9)
    straw(mb, R, (-1.6, 1.7, -1.05, .75), 260, z=-.01, length=.34)
    for x, y in ((-1.9, -.5), (-.9, .75), (.7, .8), (1.9, .25), (-.5, -.9)):
        grass_clump(mb, R, x, y, 16, R.uniform(.18, .38), spread=.11)


CART_BOXES = [aabb((-1.3, -.82, 0), (1.25, .35, 1.25)), aabb((-1.3, .35, 0), (1.25, .75, .95)),
              aabb((-1.8, -1.0, 0), (-1.3, -.5, .56))]


# ---------- 3. catasta di legna, botte e sacco di grano rovesciato
def woodpile(mb, R):
    r = random.Random(R.random())
    y0, y1 = -.34, .34
    rows = (8, 7, 6, 4)
    for row, count in enumerate(rows):
        for i in range(count):
            x = -1.35 + .21 * i + .105 * row + (.21 if row == 3 else 0) + r.uniform(-.012, .012)
            z = .09 + row * .178
            rad = r.uniform(.085, .108)
            j = r.uniform(-.07, .07)
            log(mb, r, (x, y0 + j, z), (x + r.uniform(-.02, .02), y1 + j, z + r.uniform(-.012, .012)), rad,
                rad * .94, wob=.13, seg=3)
    for x in (-1.49, .24):                                        # picchetti di fianco
        for y in (-.24, .24):
            log(mb, r, (x, y, -.15), (x + (-.07 if x < 0 else .07), y, .78), .045, .036, wob=.10)
    for x, y, a in ((-.9, -.66, .35), (-.35, -.74, -.2)):         # legni caduti
        d = Vector((math.cos(a), math.sin(a), 0)) * .34
        log(mb, r, Vector((x, y, .08)) - d, Vector((x, y, .08)) + d, .085, .08, wob=.14, seg=3)
    # ceppo con l'accetta
    log(mb, r, (-1.80, -.12, -.02), (-1.80, -.12, .46), .22, .20, wob=.10)
    log(mb, r, (-1.80, -.12, .50), (-1.50, -.42, .86), .024, .022, wob=.06)
    plank(mb, r, (-1.80, -.12, .50), (.19, .05, .13), Matrix.Rotation(-.78, 4, 'Z'))
    tinted(mb, len(mb.c) - 24, (.36, .34, .36))
    barrel(mb, R, (.66, .08, -.01), .31, .76)
    barrel(mb, R, (.10, -.80, .22), .18, .40,
           matrix=around((.10, -.80, .42), math.radians(92), 'Y') @ around((.10, -.80, .42), .5, 'X'))
    # sacco aperto, afflosciato, col grano che esce
    sx, sy = 1.20, -.45
    start = len(mb.v)
    burlap(mb, R, (sx, sy, -.01), [(.001, 0), (.27, .02), (.33, .12), (.29, .27), (.23, .39), (.23, .45), (.29, .48),
                                   (.28, .54), (.22, .53), (.19, .45)], squash=.90, folds=.07)
    lathe(mb, (sx, sy, .40), [(.205, 0), (.14, .07), (.001, .11)], STRAW[1], GRAIN, seg=(20, 12, 8))
    turned(mb, start, around((sx, sy, 0), .20, 'X') @ around((sx, sy, 0), -.12, 'Y'))
    heap(mb, R, sx - .14, sy - .42, .26, .10, 1.8)
    sack(mb, R, 1.22, .18, -.02, .95)
    straw(mb, R, (-1.9, 1.5, -.95, .45), 180, z=-.01, length=.26)
    for x, y in ((-1.55, .42), (-.6, .50), (.3, .52), (1.55, .0), (-2.0, -.4)):
        grass_clump(mb, R, x, y, 18, R.uniform(.22, .46), spread=.11)


WOOD_BOXES = [aabb((-1.5, -.4, 0), (.27, .4, .75)), aabb((-2.0, -.33, 0), (-1.6, .1, .48)),
              aabb((.36, -.22, 0), (.96, .38, .76)), aabb((.96, -.7, 0), (1.48, .42, .48))]


# ---------- 4. stendino corto fra due pali, da mettere contro un muro
def dryline(mb, R):
    r = random.Random(R.random())
    half, high = 1.55, 1.92
    for s in (-1, 1):
        log(mb, r, (s * half, 0, -.2), (s * (half + .04), 0, high + .10), .075, .058, wob=.10)
        for dx in (-.09, .09):                                    # forcella in cima
            log(mb, r, (s * (half + .04), 0, high), (s * (half + .04) + dx, 0, high + .24), .034, .024, wob=.10)
        log(mb, r, (s * half, .46, -.1), (s * (half + .02), .05, 1.15), .045, .038, wob=.12)      # puntello al muro
        lashing(mb, R, (s * (half + .035), 0, high - .03), .08, .12, 5)
        for i in range(5):
            a = 6.283 * i / 5 + .3
            stone(mb, R, (s * half + .17 * math.cos(a), .17 * math.sin(a), .045), (.20, .17, .14), yaw=a, n=(4, 3, 2))
    a, b = Vector((-half - .03, 0, high + .03)), Vector((half + .03, 0, high + .03))
    sag = .16
    rope(mb, R, a, b, sag=sag, r=.018)
    on = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    for t0, t1, drop, tint, ragged in ((.07, .25, .92, CREAM, .14), (.30, .51, 1.10, RED, .22),
                                       (.57, .73, .78, TAN, .30), (.77, .94, 1.02, BLUE, .18)):
        p, q = on(t0), on(t1)
        mid = on((t0 + t1) / 2)
        for u, v in ((p, mid), (mid, q)):                         # in due meta': l'orlo segue la fune
            cloth(mb, R, u, v, drop * R.uniform(.95, 1.05), tint, ragged=ragged)
        for e in (p.lerp(q, .08), p.lerp(q, .92)):                # mollette
            plank(mb, r, (e.x, -.02, e.z - .01), (.035, .06, .11), long=2)
    rope(mb, R, (-half - .04, -.07, 1.62), (-half - .04, -.09, .92), r=.016)
    for k in range(3):
        lashing(mb, R, (-half - .0, -.0, 1.0 + k * .03), .10, .03, 2)
    # mastello di doghe e brocca
    barrel(mb, R, (-.55, -.42, -.01), .30, .34)
    jug(mb, R, .92, -.18, 1.15)
    jug(mb, R, 1.20, -.02, .8)
    straw(mb, R, (-1.8, 1.8, -.5, .35), 120, z=-.01, length=.22)
    for x, y in ((-1.45, .2), (-.9, .3), (.25, .26), (1.5, -.2), (.7, .34)):
        grass_clump(mb, R, x, y, 18, R.uniform(.18, .40), spread=.11)


DRY_BOXES = [box((s * 1.56, 0, 1.0), (.18, .18, 2.0)) for s in (-1, 1)] + [aabb((-.85, -.72, 0), (-.25, -.12, .34))]


# nome: (funzione, scatole di collisione, seme)
PIECES = {
    "granai_hoist": (hoist, HOIST_BOXES, 401),
    "granai_cart_broken": (cart, CART_BOXES, 409),
    "granai_woodpile": (woodpile, WOOD_BOXES, 419),
    "granai_dryline": (dryline, DRY_BOXES, 421),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "granai_corners_stats.json")
_old = """        for a, b in boxes:
            k = len(vs)
            vs.extend((x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))"""
assert _old in _tail
_tail = _tail.replace(_old, """        for corners in boxes:
            k = len(vs)
            vs.extend(corners)""")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
