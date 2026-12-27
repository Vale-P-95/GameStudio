"""Zona botteghe del borgo di Hollow Plains (tavole hollow-plains-estensione 4 e 5), in Blender, zero crediti (D-055):
fucina aperta (la sola struttura), forno da vasaio, vasca d'argilla, rastrelliera, passerella sui tetti, catasta.
Uso: python hollow_plains_workshops.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in workshop_stats.json.
Fornace, mantice, incudine, mola, banco e attrezzi NON sono modellati qui: sono gli arredi gia' esistenti
(interiors/furniture); le loro posizioni dentro la fucina stanno in workshop_stats.json alla voce "arredo"."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

THATCH = K["THATCH"]
CLAY = (.92, .58, .37)          # argilla cotta: forno e orci
CLAY_DARK = (.78, .45, .29)
MUD = (.72, .47, .33)           # argilla fresca nella vasca
HIDE = (.74, .50, .32)
MAT = (1.0, .84, .52)
OAK = (.95, .80, .62)


def patch_grid(mb, fn, nx, ny, region, tint, flip=False, period=1.6):
    """Falda a griglia: fn(u, v) -> punto; colore mosso dal rumore."""
    vs = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    cs = [tuple(min(1, c * (.90 + .18 * n3(v, 1.6, 4.0))) for c in tint) for v in vs]
    us = [uv(region, tri_wave(v.x / period), tri_wave((v.y + v.z) / period)) for v in vs]
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f = (a, a + 1, a + nx + 2, a + nx + 1)
            faces.append(f[::-1] if flip else f)
    mb.add(vs, faces, us, cs)


def straw(mb, R, count, box, h=(.18, .40), spread=.10, z=-.03):
    for _ in range(count):
        grass_clump(mb, R, R.uniform(box[0], box[1]), R.uniform(box[2], box[3]), 14, R.uniform(*h), spread=spread,
                    ears=False, z=z)


def jar(mb, R, x, y, h, z=0.0, tint=None):
    """Orcio di terracotta con bocca scura."""
    w = h * .42
    tint = tint or R.choice((CLAY, CLAY_DARK, (.98, .66, .42)))
    lathe(mb, (x, y, z), [(w * .5, 0), (w * .92, h * .18), (w, h * .48), (w * .82, h * .72), (w * .45, h * .86),
                          (w * .62, h), (w * .46, h * 1.01)], PLASTER, tint, seg=(14, 9, 5))
    lathe(mb, (x, y, z), [(w * .46, h * 1.01), (w * .30, h * .93), (.005, h * .92)], DARK, (.9, .7, .6), seg=(14, 9, 5))


def post(mb, R, x, y, h, r=.11):
    rr = random.Random(R.random())
    log(mb, rr, (x, y, -.1), (x, y, h), r * 1.08, r * .92, wob=.10)
    stone(mb, R, (x, y, .07), (r * 3.4, r * 3.4, .16), n=(4, 2, 1))


# ---------- 1. fucina aperta: pali, falda unica d'erba (alta davanti), muro di fondo basso, travi per gli attrezzi
def roof_top(x, y):
    t = (y + 2.15) / 4.3
    return 3.46 - .72 * t + .045 * n3(Vector((x, y, 0)), 1.3, 2.0)


def workshop_forge(mb, R):
    r = random.Random(R.random())
    for x in (-2.95, 2.95):
        post(mb, R, x, -1.75, 3.16, .12)
        post(mb, R, x, 1.80, 2.56, .12)
    post(mb, R, -.75, 1.80, 2.56, .10)
    for y, z in ((-1.75, 3.14), (1.80, 2.55)):
        log(mb, r, (-3.2, y, z), (3.2, y, z), .11, .10, wob=.06)
        for side in (-1, 1):                                              # saette
            log(mb, r, (side * 2.93, y, z - .65), (side * 2.30, y, z - .05), .07, .06, wob=.08)
            lashing(mb, R, (side * 2.95, y, z - .20), .125, .14)
    for x in (-2.95, 0.0, 2.95):                                          # puntoni inclinati
        log(mb, r, (x, -2.12, 3.28), (x, 2.12, 2.57), .085, .08, wob=.05)
    nx, ny = (16, 10, 4)[LOD], (10, 6, 3)[LOD]
    patch_grid(mb, lambda u, v: Vector((-3.25 + 6.5 * u, -2.2 + 4.4 * v, 0)) +
               Vector((0, 0, roof_top(-3.25 + 6.5 * u, -2.2 + 4.4 * v))), nx, ny, TURF, (.95, .86, .62))
    patch_grid(mb, lambda u, v: Vector((-3.25 + 6.5 * u, -2.2 + 4.4 * v, 3.33 - .72 * ((-2.2 + 4.4 * v + 2.15) / 4.3))),
               4, 4, K["WOODS"][1], (.66, .56, .46), flip=True)
    for i in range((13, 13, 1)[LOD]):                                     # assi del bordo, davanti e dietro
        for y in (-2.2, 2.2):
            x = -3.0 + i * .5 if LOD < 2 else 0.0
            plank(mb, r, (x, y, roof_top(x, y) - .09), (.50 if LOD < 2 else 6.5, .07, .17))
    for x in (-3.27, 3.27):
        log(mb, r, (x, -2.22, roof_top(x, -2.2) - .07), (x, 2.22, roof_top(x, 2.2) - .07), .085, .085, wob=.06)
    for i in range(140):                                                  # erba sul tetto e frangia in gronda
        x = R.uniform(-3.15, 3.15)
        y = R.uniform(-2.1, 2.1) if i > 45 else R.choice((-2.18, -2.14, 2.16))
        grass_clump(mb, R, x, y, 11, R.uniform(.12, .24), spread=.10, ears=False, z=roof_top(x, y) - .03)
    # muro di fondo in pietra, con trave per gli attrezzi
    z, course = -.06, 0
    while z < 1.55:
        h = R.uniform(.24, .30)
        x = -2.85 + (course % 2) * .18
        while x < 2.82:
            w = min(R.uniform(.40, .70), 2.85 - x)
            if w > .16:
                stone(mb, R, (x + w / 2, 1.70 + R.uniform(-.02, .02), z + h / 2), (w * 1.02, .34, h * 1.05),
                      yaw=R.uniform(-.04, .04), n=(5, 3, 1))
            x += w
        z += h * .97
        course += 1
    plank(mb, r, (0, 1.68, z + .03), (5.8, .42, .09))
    log(mb, r, (-.75, 1.72, 2.06), (2.95, 1.72, 2.06), .055, .05, wob=.05)
    for x in (.2, 1.2, 2.3):                                              # ferri di cavallo appesi
        seg = (9, 6, 4)[LOD]
        pts = [Vector((x + .11 * math.cos(a), 1.64, 1.86 + .12 * math.sin(a)))
               for a in (math.radians(-55 + 290 * i / seg) for i in range(seg + 1))]
        for p, q in zip(pts, pts[1:]):
            log(mb, random.Random(R.random()), p, q, .018, .018, wob=0, seg=4, ends=(0, 0))
    # lastre a terra, trucioli, carbone
    for i in range(44):
        x, y = -2.6 + (i % 9) * .64 + R.uniform(-.14, .14), -1.7 + (i // 9) * .68 + R.uniform(-.14, .14)
        rr = random.Random(R.random())
        if LOD < 2 or i % 3 == 0:
            rock(mb, rr, (x, y, -.03), (rr.uniform(.45, .72), rr.uniform(.45, .66), .09), rr.choice((CHALK, WARM, WARM)),
                 sq=5.0, chips=5, rough=.08, n=(5, 3, 1), rot=Matrix.Rotation(rr.uniform(-3, 3), 4, 'Z'))
    pebbles(mb, R, 40, (-2.9, -1.0, -.1, .5), tint=(.22, .19, .18))
    straw(mb, R, 9, (-3.35, -3.05, -1.9, 1.9))
    straw(mb, R, 9, (3.05, 3.35, -1.9, 1.9))
    straw(mb, R, 7, (-2.9, 2.9, 1.98, 2.15))


# ---------- 2. forno da vasaio a cupola con gli orci
DOME = [(1.62, .0), (1.68, .25), (1.64, .55), (1.66, .62), (1.58, .70), (1.55, 1.10), (1.45, 1.45), (1.49, 1.52),
        (1.36, 1.62), (1.12, 2.02), (.82, 2.32), (.48, 2.52), (.24, 2.60)]


def dome_r(z):
    for (r0, z0), (r1, z1) in zip(DOME, DOME[1:]):
        if z0 <= z <= z1:
            return lerp(r0, r1, (z - z0) / (z1 - z0))
    return .2


def workshop_kiln(mb, R):
    lathe(mb, (0, 0, 0), DOME, PLASTER, CLAY, seg=(36, 20, 10))
    lathe(mb, (0, 0, 2.56), [(.30, 0), (.33, .10), (.22, .16), (.20, .36), (.28, .40), (.26, .47)], PLASTER, CLAY_DARK)
    lathe(mb, (0, 0, 3.02), [(.26, .01), (.14, -.05), (.005, -.06)], DARK, (.8, .6, .5))
    for i in range(30):                                                   # zoccolo di pietre
        a = 2 * math.pi * i / 30
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < .36:
            continue
        stone(mb, R, (1.68 * math.cos(a), 1.68 * math.sin(a), .13), (.24, .38, .28), yaw=a, n=(4, 2, 1))
    for _ in range(11):                                                   # chiazze di zolla sulla cupola
        a, z = R.uniform(-.4, 2.3), R.uniform(1.55, 2.25)
        d = dome_r(z) - .02
        rr = random.Random(R.random())
        slope = math.atan2(dome_r(z - .15) - dome_r(z + .15), .3)
        rock(mb, rr, (d * math.cos(a), d * math.sin(a), z), (.09, rr.uniform(.35, .7), rr.uniform(.22, .4)),
             (.86, .78, .48), sq=2.4, chips=3, rough=.16, region=TURF, n=(5, 3, 2),
             rot=Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-slope, 4, 'Y'))
        if LOD < 2:
            grass_clump(mb, R, (d + .03) * math.cos(a), (d + .03) * math.sin(a), 8, .12, spread=.07, ears=False, z=z)
    # bocca: fondo nero, stipiti e arco di conci su due anelli
    seg = 12
    arch = [Vector((-.46, -1.76, .0)), Vector((.46, -1.76, .0))] + \
           [Vector((.46 * math.cos(math.pi * i / seg), -1.76, .62 + .46 * math.sin(math.pi * i / seg)))
            for i in range(seg + 1)]
    mb.add(arch, [tuple(range(len(arch)))], [uv(DARK, .5 + p.x / 2, p.z / 1.4) for p in arch],
           [(.55, .36, .28)] * len(arch), smooth=False)
    for y, rad, tint in ((-1.78, .56, (.98, .76, .56)), (-1.58, .66, (.90, .64, .46))):
        for side in (-1, 1):
            for k in range(3):
                stone(mb, R, (side * rad, y, .11 + k * .21), (.24, .30, .22), tint, n=(4, 2, 1))
        for i in range(9):
            a = math.pi * (i + .5) / 9
            stone(mb, R, (rad * math.cos(a), y, .62 + rad * math.sin(a)), (.24, .30, rad * math.pi / 9 * 1.06), tint,
                  tilt=-a, n=(4, 2, 1))
    rr = random.Random(R.random())
    for i in range(4):                                                    # legna accesa e braci
        log(mb, rr, (-.3 + i * .2, -1.79, .07), (-.18 + i * .14, -2.05, .07), .05, .045)
    for _ in range(18):
        s = R.uniform(.05, .10)
        rock(mb, random.Random(R.random()), (R.uniform(-.34, .34), R.uniform(-1.84, -1.76), s * .4), (s, s, s * .7),
             R.choice(((1.0, .42, .08), (1.0, .66, .16), (.55, .14, .08))), chips=3, n=(3, 2, 1))
    # orci attorno, a gruppi
    for x, y, h in ((-1.75, -.85, .78), (-2.02, -.38, .62), (-1.90, .18, .86), (-1.78, -1.30, .46), (-2.14, -.85, .42),
                    (-1.55, 1.05, .58), (1.78, -.70, .80), (2.06, -.18, .58), (1.83, .36, .72), (1.55, -1.28, .50),
                    (2.10, -.72, .38), (1.45, 1.25, .48)):
        jar(mb, R, x, y, h)
    for i in range(11):                                                   # fascine per il fuoco
        x, z = 1.05 + R.uniform(-.06, .06) + (i % 4) * .10, .06 + (i // 4) * .10
        log(mb, random.Random(R.random()), (x, -2.30, z), (x + R.uniform(-.05, .25), -1.75, z + R.uniform(-.02, .04)),
            .045, .035, wob=.2)
    pebbles(mb, R, 36, (-1.2, .8, -2.4, -1.9), tint=(.75, .68, .62))
    for _ in range(26):
        a = R.uniform(0, 6.28)
        if math.sin(a) < -.75:
            continue
        grass_clump(mb, R, 2.02 * math.cos(a), 2.02 * math.sin(a), 16, R.uniform(.2, .5), spread=.10, ears=False)


# ---------- 3. vasca dell'argilla 3x3 con sponde di assi e pale
def mud_z(x, y):
    return .15 + .05 * n3(Vector((x, y, 0)), 1.5, 8.0) + .02 * n3(Vector((x, y, 0)), 4.0, 3.0)


def shovel(mb, R, foot, lean_yaw, lean):
    r = random.Random(R.random())
    rot = Matrix.Rotation(lean_yaw, 4, 'Z') @ Matrix.Rotation(lean, 4, 'X')
    at = lambda z: Vector(foot) + rot @ Vector((0, 0, z))
    plank(mb, r, at(.12), (.24, .035, .34), rot, long=2)
    log(mb, r, at(.26), at(1.30), .028, .026, wob=.04)
    log(mb, r, at(1.30) + rot @ Vector((-.11, 0, 0)), at(1.30) + rot @ Vector((.11, 0, 0)), .028, .028, wob=.05)


def workshop_clay_pit(mb, R):
    r = random.Random(R.random())
    n = (24, 14, 6)[LOD]
    patch_grid(mb, lambda u, v: Vector((-1.4 + 2.8 * u, -1.4 + 2.8 * v,
                                        mud_z(-1.4 + 2.8 * u, -1.4 + 2.8 * v))), n, n, PLASTER, MUD)
    for side in range(4):
        rot = Matrix.Rotation(side * math.pi / 2, 4, 'Z')
        for k, z in enumerate((.08, .23)):
            p = rot @ Vector((R.uniform(-.02, .02), -1.45, z))
            plank(mb, r, p, (3.02 - k * .06, .09, .14),
                  rot @ Matrix.Rotation(r.uniform(-.008, .008), 4, 'Y'))
        for x in (-.55, .6):                                              # paletti di ritegno
            p = rot @ Vector((x, -1.54, 0))
            log(mb, r, (p.x, p.y, -.1), (p.x, p.y, .42), .055, .045)
        p = rot @ Vector((-1.47, -1.47, 0))
        log(mb, r, (p.x, p.y, -.1), (p.x, p.y, .50), .09, .075)
        lashing(mb, R, (p.x, p.y, .26), .095, .12, coils=3)
    for _ in range(16):                                                   # zolle d'argilla
        x, y, s = R.uniform(-.2, 1.15), R.uniform(.1, 1.15), R.uniform(.12, .28)
        rock(mb, random.Random(R.random()), (x, y, mud_z(x, y) + s * .15), (s * 1.3, s, s * .7), (.80, .52, .36),
             region=PLASTER, chips=4, rough=.14, n=(5, 3, 2))
    shovel(mb, R, (-.62, .25, .08), .5, .30)
    shovel(mb, R, (.30, -.55, .08), -.9, -.38)
    plank(mb, r, (-.3, -.95, .335), (.42, 1.25, .06), Matrix.Rotation(.12, 4, 'Z'), long=1)   # tavola d'appoggio
    jar(mb, R, 1.85, -.9, .5)
    jar(mb, R, 1.95, -.4, .38)
    straw(mb, R, 6, (-1.9, -1.65, -1.6, 1.6), (.2, .42))
    straw(mb, R, 6, (-1.6, 1.6, 1.65, 1.85), (.2, .42))


# ---------- 4. rastrelliera di essiccazione con stuoie e pelli
def workshop_rack(mb, R):
    r = random.Random(R.random())
    for x in (-1.45, 0.0, 1.45):
        for y in (-.42, .42):
            log(mb, r, (x, y * 1.12, -.1), (x, y * .86, 2.0), .065, .05, wob=.10)
            lashing(mb, R, (x, y * .87, 1.86), .066, .12, coils=3)
        for z in (.55, 1.86):
            log(mb, r, (x, -.50, z), (x, .50, z), .04, .038)
    for y in (-.36, .36):
        log(mb, r, (-1.62, y, 1.92), (1.62, y, 1.93), .05, .045, wob=.06)
        log(mb, r, (-1.55, y * 1.2, .58), (1.55, y * 1.2, .58), .045, .04, wob=.06)
    log(mb, r, (-1.50, -.47, .20), (-.05, -.40, 1.50), .032, .03)          # controventi
    log(mb, r, (1.50, .47, .20), (.05, .40, 1.50), .032, .03)
    for i in range(7):                                                     # ripiano di doghe
        plank(mb, r, (0, -.39 + i * .13, .63 + r.uniform(-.005, .005)), (2.95, .09, .035))
    cloth(mb, R, (-1.36, -.38, 1.95), (-.62, -.38, 1.95), 1.05, HIDE, ragged=.28)
    cloth(mb, R, (-.50, -.38, 1.95), (-.04, -.38, 1.95), .70, (.60, .40, .28), ragged=.3)
    cloth(mb, R, (.14, -.38, 1.95), (1.34, -.38, 1.95), .82, MAT, ragged=.10)
    cloth(mb, R, (-1.20, .38, 1.95), (-.20, .38, 1.95), .80, MAT, ragged=.12)
    cloth(mb, R, (.30, .38, 1.95), (1.25, .38, 1.95), 1.0, (.86, .60, .40), ragged=.3)
    for x, rad in ((-1.0, .13), (-.62, .11), (.72, .14)):                  # stuoie arrotolate sul ripiano
        lathe(mb, (x, 0, .65), [(.01, 0), (rad, .005), (rad * 1.05, .06), (rad, .12), (.01, .13)], THATCH, MAT,
              seg=(14, 9, 5))
    log(mb, r, (.05, -.20, .76), (1.25, -.18, .76), .11, .11, wob=.05)
    straw(mb, R, 9, (-1.6, 1.6, -.55, .55), (.15, .32))


# ---------- 5. passerella sui tetti: due blocchi di pietra, assi, funi e rampa
RAMP_Y0, RAMP_Y1, RAMP_X = -6.0, -.80, 3.30        # piede e testa della rampa: 3 m su 5.2 m = 30 gradi


def block(mb, R, cx):
    plank(mb, random.Random(R.random()), (cx, 0, 1.4), (1.24, 1.24, 2.8))  # anima piena dietro i conci
    z, course = -.05, 0
    while z < 2.86:
        h = min(.31, 2.90 - z)
        for side in range(4):
            rot = Matrix.Rotation(side * math.pi / 2, 4, 'Z')
            split = R.uniform(.35, .65)
            parts = ((-.80, -.80 + 1.42 * split), (-.80 + 1.42 * split, .62)) if (course + side) % 3 else \
                ((-.80, -.30), (-.30, .16), (.16, .62))
            for x0, x1 in parts:
                p = rot @ Vector(((x0 + x1) / 2, -.66, z + h / 2))
                stone(mb, R, (cx + p.x, p.y, p.z), ((x1 - x0) * 1.04, .30, h * 1.06), yaw=side * math.pi / 2,
                      n=(3, 2, 1))
        z += h * .98
        course += 1
    for i in range(3):                                        # lastre di coronamento, filo a z = 3
        for j in range(3):
            rock(mb, random.Random(R.random()), (cx - .53 + i * .53, -.53 + j * .53, 2.915), (.57, .57, .19),
                 R.choice((CHALK, WARM, WHITE)), sq=8.0, chips=3, rough=.03, n=(4, 2, 1))
    lo, hi = (-.74, -.30) if cx < 0 else (.30, .74)          # zolla sul lato esterno, fuori dal passaggio
    patch_grid(mb, lambda u, v: Vector((cx + lo + (hi - lo) * u, -.74 + 1.48 * v,
                                        3.012 + .012 * math.sin(u * math.pi) * math.sin(v * math.pi))),
               3, 5 if LOD < 2 else 2, TURF, (.95, .86, .62))
    for _ in range(9):
        x, y = R.uniform(-.7, .7), R.choice((-.74, .74)) if cx < 0 else .74
        grass_clump(mb, R, cx + x, y, 12, R.uniform(.12, .24), spread=.06, ears=False, z=2.97)
    for _ in range(12):
        a = R.uniform(0, 6.28)
        x, y = cx + 1.02 * math.cos(a), 1.02 * math.sin(a)
        if cx > 0 and y < -.5:
            continue
        grass_clump(mb, R, x, y, 14, R.uniform(.2, .45), spread=.09, ears=False)


def workshop_walkway(mb, R):
    r = random.Random(R.random())
    for cx in (-3.3, 3.3):
        block(mb, R, cx)
    n = (21, 21, 7)[LOD]                                      # assi del piano
    for i in range(n):
        x = -2.62 + (i + .5) * 5.24 / n
        plank(mb, r, (x, r.uniform(-.02, .02), 2.97 + r.uniform(-.004, .004)),
              (5.24 / n - .025, 1.40 + r.uniform(-.06, .08), .06), Matrix.Rotation(r.uniform(-.015, .015), 4, 'Z'),
              long=1)
    for y in (-.55, .55):
        log(mb, r, (-2.75, y, 2.85), (2.75, y, 2.85), .09, .085, wob=.05)
    for y in (-.74, .74):
        tops = []
        for x in (-2.55, 0.0, 2.55):
            log(mb, r, (x, y, 2.70 if x == 0 else 2.90), (x, y, 4.02), .065, .052, wob=.08)
            lashing(mb, R, (x, y, 3.88), .065, .12, coils=3)
            tops.append(Vector((x, y, 3.90)))
        for a, b in zip(tops, tops[1:]):
            rope(mb, R, a, b, sag=.13, r=.028)
            rope(mb, R, a - Vector((0, 0, .45)), b - Vector((0, 0, .45)), sag=.09, r=.02)
            m = a.lerp(b, .5)
            rope(mb, R, m - Vector((0, 0, .13)), (m.x, y, 2.95), r=.014)
    # rampa: assi di traverso sul piano inclinato, listelli, travi e puntelli
    run, rise = RAMP_Y1 - RAMP_Y0, 3.0
    ang, length = math.atan2(rise, run), math.hypot(run, rise)
    rot = Matrix.Rotation(ang, 4, 'X')
    along = Vector((0, math.cos(ang), math.sin(ang)))
    up = Vector((0, -math.sin(ang), math.cos(ang)))
    foot = Vector((RAMP_X, RAMP_Y0, 0))
    n = (24, 24, 6)[LOD]
    for i in range(n):
        p = foot + along * ((i + .5) * length / n) - up * .032
        plank(mb, r, p, (1.34 + r.uniform(-.05, .06), length / n - .02, .06), rot)
    if LOD < 2:
        for i in range(1, 13):                                # listelli antiscivolo
            p = foot + along * (i * length / 13) + up * .012
            plank(mb, r, p, (1.24, .07, .03), rot)
    for s in (-.55, .55):
        a = foot + Vector((s, 0, 0)) - up * .14
        log(mb, r, a + along * .25, a + along * length, .085, .08, wob=.04)
        for t in (.45, .74):
            q = a + along * (length * t)
            log(mb, r, (q.x, q.y, -.1), (q.x, q.y, q.z - .03), .085, .07, wob=.08)
            stone(mb, R, (q.x, q.y, .06), (.34, .34, .16), n=(4, 2, 1))
        tops = []
        for t in (.04, .52, .99):
            q = foot + Vector((s * 1.27, 0, 0)) + along * (length * t)
            log(mb, r, q - Vector((0, 0, .25)), q + Vector((0, 0, .98)), .055, .045, wob=.08)
            tops.append(q + Vector((0, 0, .88)))
        for a_, b_ in zip(tops, tops[1:]):
            rope(mb, R, a_, b_, sag=.14, r=.025)
    straw(mb, R, 8, (1.9, 2.45, -5.2, -1.6), (.2, .45))
    straw(mb, R, 8, (4.15, 4.7, -5.2, -1.6), (.2, .45))


def slab_pts(x0, x1, y0, y1, top0, top1, thick):
    """Otto punti di una lastra inclinata lungo Y (ordine x, y, z come le scatole)."""
    return [(x, y, z) for x in (x0, x1) for y, t in ((y0, top0), (y1, top1)) for z in (t - thick, t)]


# ---------- 6. catasta di travi e assi
def workshop_lumber(mb, R):
    r = random.Random(R.random())
    for x in (-1.05, 0.0, 1.05):
        plank(mb, r, (x, 0, .07), (.18, 1.95, .14), long=1)
    for level, count in enumerate((5, 5, 4, 2)):              # travi squadrate, dietro
        for i in range(count):
            y = .08 + i * .185 + level * .06 + (.05 if level == 3 else 0)
            plank(mb, r, (r.uniform(-.16, .16), y, .23 + level * .178), (2.8 + r.uniform(-.18, .14), .17, .17),
                  Matrix.Rotation(r.uniform(-.012, .012), 4, 'Z'), bev=.018)
    for level in range(7):                                    # assi con listelli, davanti
        z = .17 + level * .082
        for i in range(3):
            plank(mb, r, (r.uniform(-.14, .14), -.82 + i * .25, z), (2.6 + r.uniform(-.25, .2), .23, .048),
                  Matrix.Rotation(r.uniform(-.015, .015), 4, 'Z'))
        if level < 6 and LOD < 2:
            for x in (-1.05, 1.05):
                plank(mb, r, (x, -.57, z + .040), (.07, .76, .03), long=1)
    for i in range(3):                                        # assi appoggiate al mucchio
        x = -.7 + i * .62 + r.uniform(-.1, .1)
        plank(mb, r, (x, -1.09, .34), (.2, .05, .86), Matrix.Rotation(-.50, 4, 'X') @
              Matrix.Rotation(r.uniform(-.08, .08), 4, 'Y'), long=2)
    for i, (y, z) in enumerate(((1.18, .12), (1.45, .12), (1.31, .33))):   # tondi non ancora squadrati
        log(mb, r, (-1.45 + r.uniform(-.1, .1), y, z), (1.40 + r.uniform(-.1, .1), y, z), .13, .115, wob=.10)
    pebbles(mb, R, 30, (-1.6, 1.6, -1.4, -1.0), tint=(1.0, .82, .56))
    straw(mb, R, 7, (-1.75, -1.55, -1.0, 1.3), (.2, .42))
    straw(mb, R, 7, (1.55, 1.75, -1.0, 1.3), (.2, .42))


def around(x, y, r, h):
    return ((x - r, y - r, 0), (x + r, y + r, h))


# nome: (funzione, solidi di collisione [(min, max) oppure otto punti], seme)
PIECES = {
    "workshop_forge": (workshop_forge,
                       [around(x, y, .13, 3.1 if y < 0 else 2.5) for x in (-2.95, 2.95) for y in (-1.75, 1.80)]
                       + [around(-.75, 1.80, .11, 2.5), ((-2.85, 1.52, 0), (2.85, 1.90, 1.66))], 211),
    "workshop_kiln": (workshop_kiln, [((-1.2, -1.65, 0), (1.2, 1.65, 1.5)), ((-1.65, -1.2, 0), (1.65, 1.2, 1.5)),
                                      ((-.9, -.9, 1.5), (.9, .9, 2.55)), ((-2.25, -1.45, 0), (-1.65, .45, .7)),
                                      ((1.65, -1.45, 0), (2.25, .6, .7))], 223),
    "workshop_clay_pit": (workshop_clay_pit, [((-1.52, -1.52, 0), (1.52, -1.38, .30)), ((-1.52, 1.38, 0), (1.52, 1.52, .30)),
                                              ((-1.52, -1.38, 0), (-1.38, 1.38, .30)), ((1.38, -1.38, 0), (1.52, 1.38, .30)),
                                              ((-1.38, -1.38, 0), (1.38, 1.38, .15))], 227),
    "workshop_rack": (workshop_rack, [((-1.55, -.48, 0), (1.55, .48, 2.0))], 229),
    "workshop_walkway": (workshop_walkway,
                         [((-4.1, -.8, 0), (-2.5, .8, 3.0)), ((2.5, -.8, 0), (4.1, .8, 3.0)),
                          ((-2.5, -.70, 2.82), (2.5, .70, 3.0)),
                          ((-2.55, -.78, 3.0), (2.55, -.70, 3.9)), ((-2.55, .70, 3.0), (2.55, .78, 3.9)),
                          slab_pts(RAMP_X - .68, RAMP_X + .68, RAMP_Y0, RAMP_Y1, 0.0, 3.0, .2)], 233),
    "workshop_lumber": (workshop_lumber, [((-1.45, -.95, 0), (1.45, -.20, .72)), ((-1.45, -.02, 0), (1.45, 1.02, .85)),
                                          ((-1.5, 1.05, 0), (1.45, 1.58, .46))], 239),
}

# arredi esistenti dentro la fucina, in coordinate Godot relative al pezzo: (x, quota, z); -Y di Blender = +Z
FORGE_FURNITURE = [
    {"kind": "forge_hearth", "at": [-1.95, 0.0, -1.36], "yaw": 0},
    {"kind": "smith_bellows", "at": [-2.55, 0.0, 0.55], "yaw": 0},
    {"kind": "smith_bench", "at": [0.75, 0.0, -1.12], "yaw": 0},
    {"kind": "smith_tools", "at": [0.9, 1.62, -1.45], "yaw": 0},
    {"kind": "anvil", "at": [-0.95, 0.0, 0.45], "yaw": 0},
    {"kind": "grindstone", "at": [2.35, 0.0, 0.15], "yaw": 0},
]

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "workshop_stats.json")
# oltre alle scatole, solidi dati per otto punti (la rampa)
_tail = _tail.replace("""        for a, b in boxes:
            k = len(vs)
            vs.extend((x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))""",
                      """        for solid in boxes:
            k = len(vs)
            vs.extend(solid if len(solid) == 8 else
                      [(x, y, z) for x in (solid[0][0], solid[1][0]) for y in (solid[0][1], solid[1][1])
                       for z in (solid[0][2], solid[1][2])])""")
assert "len(solid) == 8" in _tail
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
if "workshop_forge" in stats:
    stats["workshop_forge"]["arredo"] = FORGE_FURNITURE
    json.dump(stats, open(stats_path, "w"), indent=1)
