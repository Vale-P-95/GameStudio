"""Acqua, rive e guadi delle Pianure (tavola concept 121), in Blender, zero crediti (D-055).
Uso: python hollow_plains_water.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. L'acqua e' solo una superficie scura colorata. X = larghezza, Z in alto, -Y davanti.
Misure in water_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

WATER = (.20, .34, .42)
MUD = (.66, .47, .32)
MOSS = (.62, .66, .30)
REED = (.50, .30, .18)


def wood(mb, R, a, b, r0, r1=None, wob=.10):
    log(mb, random.Random(R.random()), a, b, r0, r1 or r0 * .9, wob=wob)


def board(mb, R, c, size, rot=None, long=0):
    plank(mb, random.Random(R.random()), c, size, rot, long)


def base_grass(mb, R, rx, ry, count=12, h=(.18, .42)):
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.3, .3)
        grass_clump(mb, R, rx * math.cos(a), ry * math.sin(a), 14, R.uniform(*h), spread=.10, ears=i % 4 == 0)


def cobble(mb, R, x, y, z, s, tint=None, flat=.6):
    """Ciottolo tondo di riva o di fondo; z = base."""
    rock(mb, random.Random(R.random()), (x, y, z + s * flat * .3), (s * R.uniform(1.0, 1.4), s, s * flat),
         tint or R.choice((WHITE, CHALK, WARM, WARM)), sq=2.8, chips=4, rough=.05, ground=z - .03, n=(4, 3, 2),
         period=.6, rot=Matrix.Rotation(R.uniform(-3, 3), 4, 'Z'))


def sheet(mb, R, c, rx, ry, tint, region, sq=2.0, wobble=.08):
    """Superficie piana dal bordo irregolare (acqua o fango), scura al centro."""
    n = (28, 18, 10)[LOD]
    vs = [Vector(c)]
    cs = [tuple(j * .8 for j in tint)]
    us = [uv(region, .5, .5)]
    for k, f in ((.62, .92), (1.0, 1.12)):
        for i in range(n):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            d = (abs(ca) ** sq + abs(sa) ** sq) ** (-1 / sq) * k * (1 + wobble * math.sin(a * 5 + c[0]) * k)
            vs.append(Vector((c[0] + rx * d * ca, c[1] + ry * d * sa, c[2])))
            us.append(uv(region, .5 + .45 * k * ca, .5 + .45 * k * sa))
            cs.append(tuple(min(1, j * f) for j in tint))
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    faces += [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    table = {(k, v): us[v] for k, f in enumerate(faces) for v in f}
    mb.add(vs, faces, lambda fi, i: table[(fi, i)], cs)


def water(mb, R, c, rx, ry, sq=2.0, wobble=.08):
    sheet(mb, R, c, rx, ry, WATER, K["GLASS"], sq, wobble)


def shore(mb, R, cx, cy, rx, ry, count, s=(.16, .32), z=0.0, skip=None):
    """Corona di ciottoli attorno a uno specchio d'acqua."""
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.06, .06)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        if skip and skip(x, y):
            continue
        cobble(mb, R, x, y, z, R.uniform(*s))


def reeds(mb, R, x, y, n, h, spread=.16, heads=4):
    """Canne secche: steli dritti, foglie sottili e qualche pannocchia bruna."""
    global BLADES
    old, kb = BLADES, K["BLADES"]
    K["BLADES"] = BLADES = STRAW
    for i in range((n, n // 2, n // 5)[LOD]):
        r = random.Random(R.random())
        blade(mb, r, (x + r.gauss(0, spread), y + r.gauss(0, spread), -.03), h * r.uniform(.5, 1.0),
              .026 * (1, 2, 3.6)[LOD], r.uniform(.08, .35), r.uniform(0, 6.28), r.choice((0, 1, 3)), .6)
    for i in range(heads):
        r = random.Random(R.random())
        px, py = x + r.gauss(0, spread * .8), y + r.gauss(0, spread * .8)
        top = Vector((px + r.uniform(-.12, .12), py + r.uniform(-.12, .12), h * r.uniform(.85, 1.2)))
        stalk(mb, Vector((px, py, -.03)), top, .016 * (1, 1.6, 2.4)[LOD], 3)
        lathe(mb, top, [(.006, -.02), (.034, .0), (.036, .17), (.010, .20), (.004, .27)], CLOTH, REED, seg=(8, 6, 4))
    K["BLADES"] = kb
    BLADES = old


def moss_tuft(mb, R, x, y, z, rx, ry):
    """Cuscino di muschio."""
    rock(mb, random.Random(R.random()), (x, y, z), (rx, ry, .11), MOSS, sq=2.4, chips=2, rough=.16, n=(5, 3, 2),
         region=TURF)


def bracket(mb, R, c, size, rivets=()):
    """Staffa di rame con i chiodi."""
    rock(mb, random.Random(R.random()), c, size, COPPER, sq=12, chips=0, rough=0, n=(2, 2, 1), region=IRON)
    if LOD == 0:
        for p in rivets:
            rock(mb, random.Random(R.random()), p, (.04, .04, .04), BRONZE, sq=2.2, chips=0, n=(2, 2, 2), region=IRON)


# ---------- 1. fontanile di pietra con vasca
def spring_fountain(mb, R):
    z = -.08
    for course, (w, h) in enumerate(((2.45, .34), (2.35, .30), (2.25, .30), (2.05, .28))):
        parts = 4 if course % 2 == 0 else 3
        x = -w / 2
        for k in range(parts):
            bw = w / parts * (1 + (R.uniform(-.14, .14) if k < parts - 1 else 0))
            bw = min(bw, w / 2 - x) if k < parts - 1 else w / 2 - x
            stone(mb, R, (x + bw / 2, .45, z + h / 2), (bw * 1.02, .46, h * 1.05), yaw=R.uniform(-.03, .03), n=(5, 3, 2))
            x += bw
        z += h * .96
    for x, w in ((-.62, .85), (.18, .80), (.85, .62)):                  # cimasa
        stone(mb, R, (x, .45, z + .07), (w, .60, .17), tilt=R.uniform(-.04, .04), n=(6, 3, 2))
    stone(mb, R, (0, .45, z + .24), (.66, .46, .22), n=(5, 3, 2), sq=3.0)
    # bocca di pietra
    stone(mb, R, (0, .16, .92), (.34, .24, .30), WARM, n=(5, 3, 2), sq=3.5)
    stone(mb, R, (0, -.02, .86), (.17, .30, .11), CHALK, n=(4, 3, 2))
    board(mb, R, (0, .06, .93), (.09, .02, .09), long=2)
    # vasca: fondo, quattro sponde di pietra e l'acqua scura
    stone(mb, R, (0, -.30, .03), (1.95, 1.06, .16), WARM, n=(6, 3, 2))
    for x in (-.50, .50):
        stone(mb, R, (x, -.78, .31), (1.02, .24, .48), n=(7, 4, 2))
    for x in (-.96, .96):
        stone(mb, R, (x, -.28, .31), (.24, .92, .48), n=(6, 4, 2))
    water(mb, R, (0, -.28, .43), .86, .42, sq=12, wobble=.0)
    for x in (-.96, .96):
        bracket(mb, R, (x, -.80, .50), (.28, .28, .07), [(x - .07, -.86, .54), (x + .07, -.74, .54)])
    moss_tuft(mb, R, -.80, .44, 1.33, .55, .50)
    moss_tuft(mb, R, .78, .46, 1.31, .45, .42)
    moss_tuft(mb, R, .95, -.40, .56, .24, .42)
    for i in range(15):                                                 # acciottolato ai piedi
        cobble(mb, R, -1.3 + i * .186 + R.uniform(-.04, .04), R.uniform(-1.22, -1.02), 0, R.uniform(.15, .26), flat=.45)
    for x in (-1.28, 1.28):
        for y in (-.55, -.05, .45):
            cobble(mb, R, x + R.uniform(-.07, .07), y, 0, R.uniform(.22, .34))
        grass_clump(mb, R, x * 1.12, .55, 30, .55, spread=.14)
        grass_clump(mb, R, x * 1.10, -.75, 18, .30, spread=.10, ears=False)
    reeds(mb, R, -1.40, .20, 24, .85, heads=3)
    for x in (-.8, .1, .85):
        grass_clump(mb, R, x, .86, 24, R.uniform(.35, .6), spread=.12)


# ---------- 2. abbeveratoio di sorgente: vasca di assi ferrate, cumulo di sassi e gronda di legno
def spring_trough(mb, R):
    for i, (x, y, z, w, d, h) in enumerate(((.45, .55, .18, .95, .70, .50), (-.45, .60, .16, .85, .66, .44),
                                           (.02, .72, .48, .90, .60, .42), (.55, .58, .52, .55, .48, .34),
                                           (-.42, .66, .50, .50, .46, .30), (.05, .66, .88, .70, .48, .22),
                                           (.45, .70, .80, .40, .36, .24))):
        rock(mb, random.Random(R.random()), (x, y, z), (w, d, h), (WHITE, CHALK, WARM)[i % 3], sq=3.6, chips=7,
             ground=0.0, n=(7, 4, 2), period=.8, rot=Matrix.Rotation(R.uniform(-.3, .3), 4, 'Z'))
    for x, y, z, rx, ry in ((.1, .70, 1.00, .66, .44), (.55, .55, .72, .48, .40), (-.55, .62, .66, .46, .40)):
        moss_tuft(mb, R, x, y, z, rx, ry)
    # gronda di legno: fondo, due sponde e anello di rame in punta
    tip, root = Vector((-.02, .02, .74)), Vector((.02, .52, .84))
    for dx, dz, r in ((0, -.04, .055), (-.075, .03, .038), (.075, .03, .038)):
        wood(mb, R, root + Vector((dx, 0, dz)), tip + Vector((dx, 0, dz)), r, r, wob=.04)
    bracket(mb, R, (-.01, .07, .755), (.24, .07, .16), [(-.09, .03, .77), (.09, .03, .77)])
    # vasca
    board(mb, R, (0, -.28, .12), (1.55, .80, .08))
    for y in (-.70, .14):
        for z in (.24, .44):
            board(mb, R, (0, y, z), (1.66, .09, .19))
    for x in (-.76, .76):
        for z in (.24, .44):
            board(mb, R, (x, -.28, z), (.09, .78, .19), long=1)
    water(mb, R, (0, -.28, .46), .71, .37, sq=12, wobble=.0)
    for x in (-.77, .77):
        for y in (-.71, .15):
            out = y - .06 if y < 0 else y + .06
            wood(mb, R, (x, y, -.08), (x, y, .60), .07, .068, wob=.05)
            bracket(mb, R, (x, out, .34), (.16, .035, .46), [(x, out + (-.025 if y < 0 else .025), z) for z in (.18, .50)])
            bracket(mb, R, (x, y, .615), (.18, .18, .045))
    for i in range(30):
        a = 2 * math.pi * i / 30
        cobble(mb, R, 1.08 * math.cos(a) + R.uniform(-.06, .06), .06 + .98 * math.sin(a) + R.uniform(-.06, .06), 0,
               R.uniform(.15, .27), flat=.5)
    reeds(mb, R, -.92, .35, 34, .95, spread=.13, heads=4)
    reeds(mb, R, .98, .48, 30, .82, spread=.12, heads=3)
    for x, y in ((-.85, -.75), (.9, -.7), (.3, 1.05), (-.4, 1.02)):
        grass_clump(mb, R, x, y, 20, R.uniform(.22, .40), spread=.10, ears=False)


def rope_post(mb, R, x, y, h, lean=.05):
    wood(mb, R, (x, y, -.2), (x + lean, y, h), .085, .07, wob=.12)
    lashing(mb, R, (x + lean * .8, y, h - .24), .085, .14)
    bracket(mb, R, (x + lean, y, h - .08), (.165, .165, .09))


# ---------- 3. guado di pietre passanti: si attraversa lungo Y, l'acqua corre lungo X
def stepping_ford(mb, R):
    water(mb, R, (0, 0, .025), 2.15, 1.25, sq=6, wobble=.04)
    for i in range(34):                                                  # fondo che affiora
        cobble(mb, R, R.uniform(-1.9, 1.9), R.uniform(-1.05, 1.05), -.02, R.uniform(.12, .24), (.55, .56, .50), flat=.3)
    for x, y in ((-.28, -1.05), (.22, -.55), (-.12, -.02), (.30, .50), (-.10, 1.04), (-.72, .46), (.80, -.50)):
        stone(mb, R, (x, y, .075), (R.uniform(.54, .66), R.uniform(.40, .46), .20), R.choice((WHITE, CHALK)),
              yaw=R.uniform(-.3, .3), n=(6, 4, 2), sq=4.5)
    for side in (-1, 1):                                                 # le due rive: sassi ed erba
        for i in range(17):
            x = -2.2 + i * .275 + R.uniform(-.05, .05)
            if abs(x) > .45:
                cobble(mb, R, x, side * (1.32 + R.uniform(-.06, .06)), 0, R.uniform(.22, .36))
                cobble(mb, R, x + .1, side * (1.62 + R.uniform(-.08, .08)), 0, R.uniform(.14, .24), flat=.5)
        for x in (-.2, .3):
            stone(mb, R, (x, side * 1.55, .02), (.52, .44, .11), yaw=R.uniform(-.3, .3), n=(5, 3, 2))
        for x in (-2.05, -1.55, -1.0, .95, 1.55, 2.05):
            grass_clump(mb, R, x, side * R.uniform(1.55, 1.85), 24, R.uniform(.25, .55), spread=.15)
    for side in (-1, 1):
        for y in (-.7, -.2, .3, .8):
            cobble(mb, R, side * (2.14 + R.uniform(-.05, .05)), y, 0, R.uniform(.14, .24), flat=.45)
    rope_post(mb, R, .72, -1.45, .92, .05)
    rope_post(mb, R, -.66, 1.48, .82, -.07)
    reeds(mb, R, -1.85, 1.35, 30, .85, heads=4)
    reeds(mb, R, 1.90, -1.30, 30, .78, heads=3)


# ---------- 4. passerella bassa su un rivo: si attraversa lungo X, l'acqua corre lungo Y
def footbridge_low(mb, R):
    water(mb, R, (0, 0, .025), .92, 1.35, sq=5, wobble=.07)
    for x in (-1.22, 1.22):
        for y, d in ((-.36, .74), (.37, .72)):                           # soglie di pietra bianca
            stone(mb, R, (x, y, .09), (.52, d, .25), R.choice((WHITE, CHALK)), yaw=R.uniform(-.03, .03), n=(6, 4, 2))
        stone(mb, R, (x * 1.45, R.uniform(-.1, .1), .01), (.62, .80, .14), WARM, n=(5, 3, 2))
    for y in (-.40, .40):
        wood(mb, R, (-1.25, y, .17), (1.25, y, .17), .075, .075, wob=.08)
    for i in range(10):
        x = -1.0 + (i + .5) * .20
        board(mb, R, (x, R.uniform(-.03, .03), .265), (.185, 1.12 + R.uniform(-.07, .08), .06),
              rot=Matrix.Rotation(R.uniform(-.025, .025), 4, 'Z'), long=1)
    for x in (-.98, .98):
        bracket(mb, R, (x, 0, .302), (.17, 1.0, .018), [(x, y, .315) for y in (-.40, -.13, .13, .40)])
    tops = []
    for x in (-1.12, 1.12):
        rope_post(mb, R, x, .68, 1.05, x * .04)
        tops.append(Vector((x * 1.03, .68, .83)))
    rope(mb, R, tops[0], tops[1], sag=.16, r=.022)
    for side in (-1, 1):
        for i in range(8):
            y = -1.3 + i * .37
            if abs(y) > .75:
                cobble(mb, R, side * (.98 + R.uniform(-.05, .08)), y, 0, R.uniform(.20, .34))
        for y in (-1.25, -.85, .95, 1.3):
            grass_clump(mb, R, side * R.uniform(1.15, 1.6), y, 22, R.uniform(.28, .55), spread=.13)
    for y in (-1.42, 1.42):
        for x in (-.55, 0, .55):
            cobble(mb, R, x + R.uniform(-.08, .08), y, -.02, R.uniform(.16, .28), flat=.4)
    reeds(mb, R, -1.05, -1.05, 24, .75, spread=.11, heads=3)
    reeds(mb, R, 1.0, 1.15, 22, .70, spread=.11, heads=2)


# ---------- 5. pozzo asciutto con argano: un tratto di ghiera crollato, niente acqua, secchio a terra
def dry_well(mb, R):
    n = 13
    for course in range(4):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (course % 2)) / n
            gap = math.atan2(math.sin(a + 1.05), math.cos(a + 1.05))        # breccia davanti a destra
            if (course == 3 and abs(gap) < .75) or (course == 2 and abs(gap) < .35):
                continue
            stone(mb, R, (.80 * math.cos(a), .80 * math.sin(a), .10 + course * .215), (.30, .40, .22),
                  yaw=a, n=(4, 3, 2) if course > 1 else (3, 3, 2))
    sheet(mb, R, (0, 0, .045), .64, .64, (.16, .12, .09), STONES[13], wobble=0)       # fondo secco in ombra
    for i in range(6):
        cobble(mb, R, R.uniform(-.35, .35), R.uniform(-.35, .35), .03, R.uniform(.12, .22), (.42, .34, .28))
    for x, y, s in ((.75, -1.22, .34), (1.12, -.92, .27), (.42, -1.38, .20)):    # conci caduti
        stone(mb, R, (x, y, s * .25), (s, s * .8, s * .6), yaw=R.uniform(-3, 3), tilt=R.uniform(-.3, .3), n=(4, 3, 2))
    for x in (-.92, .92):
        wood(mb, R, (x, 0, -.2), (x, 0, 2.12), .095, .085, wob=.07)
        lashing(mb, R, (x, 0, 1.80), .11, .16)
        wood(mb, R, (x * 1.45, .06, .05), (x, .03, .95), .05)
    wood(mb, R, (-1.16, 0, 1.96), (1.16, 0, 1.96), .07, .07, wob=.06)           # traversa
    wood(mb, R, (-1.08, 0, 1.62), (1.06, 0, 1.62), .075, .075, wob=.03)         # argano
    for i in range(9):                                                          # fune avvolta, giri verticali
        x = -.22 + i * .052
        ring = [Vector((x, .098 * math.cos(6.283 * k / 8), 1.62 + .098 * math.sin(6.283 * k / 8))) for k in range(9)]
        if LOD < 2 and (LOD == 0 or i % 2 == 0):
            for p, q in zip(ring, ring[1:]):
                log(mb, random.Random(R.random()), p, q, .022, .022, wob=0, seg=4, ends=(0, 0))
    wood(mb, R, (1.08, 0, 1.62), (1.22, 0, 1.62), .035)                          # manovella
    wood(mb, R, (1.20, 0, 1.63), (1.20, -.05, 1.34), .032)
    wood(mb, R, (1.19, -.05, 1.35), (1.40, -.05, 1.35), .028)
    rope(mb, R, (.02, -.095, 1.62), (.02, -.095, .98), r=.018)                   # fune spezzata, col gancio
    bracket(mb, R, (.02, -.095, .95), (.07, .04, .09))
    cloth(mb, R, (1.02, -.10, 2.02), (1.34, -.10, 1.97), .60, RUST, flap=.10, ragged=.45)
    wood(mb, R, (.92, -.02, 2.0), (1.38, -.06, 1.97), .03)
    # secchio di doghe rovesciato
    base = len(mb.v)
    lathe(mb, (0, 0, -.18), [(.02, .02), (.15, 0), (.185, .18), (.20, .36), (.17, .36), (.15, .05)], K["WOODS"][1],
          (.82, .58, .36), seg=(16, 10, 6))
    for z, r in ((.06, .168), (.27, .198)):
        lathe(mb, (0, 0, -.18), [(r, z), (r + .008, z + .02), (r + .006, z + .05)], IRON, COPPER, seg=(16, 10, 6))
    M = Matrix.Translation((-.78, -1.08, .19)) @ Matrix.Rotation(.6, 4, 'Z') @ Matrix.Rotation(1.62, 4, 'Y')
    for i in range(base, len(mb.v)):
        mb.v[i] = M @ mb.v[i]
    for i in range(22):
        a = 2 * math.pi * i / 22
        cobble(mb, R, 1.18 * math.cos(a), 1.18 * math.sin(a), 0, R.uniform(.19, .28), flat=.4)
    base_grass(mb, R, 1.42, 1.42, 11, (.2, .5))


def mud_plates(mb, R, x0, x1, y0, y1, z, step=.42):
    """Fango secco screpolato: zolle piatte a maglia irregolare."""
    j, y = 0, y0
    while y < y1:
        x = x0 + (j % 2) * step * .5
        while x < x1:
            r = random.Random(R.random())
            px, py = x + r.uniform(-.06, .06), y + r.uniform(-.06, .06)
            if LOD < 2 or j % 2 == 0:
                k = 1 if LOD < 2 else 1.7
                rock(mb, r, (px, py, z), (step * 1.02 * k, step * .98 * k, .055), r.choice((MUD, (.74, .54, .37))),
                     sq=5, chips=6, rough=.05, n=(3, 2, 1), region=STONES[13], rot=Matrix.Rotation(r.uniform(-.5, .5), 4, 'Z'))
            x += step
        y += step * .9
        j += 1


# ---------- 6. sponda secca con le canne, modulo di 3,4 m lungo X (l'alveo sta davanti, -Y)
def reed_bank_dry(mb, R):
    sheet(mb, R, (0, -.45, .012), 1.70, .62, (.48, .34, .23), STONES[13], sq=4, wobble=.08)
    mud_plates(mb, R, -1.35, 1.40, -.80, -.20, .012, .36)
    for i, x in enumerate((-1.45, -.92, -.38, .18, .72, 1.28)):
        y = .10 + .10 * math.sin(x * 2.4)
        cobble(mb, R, x, y, 0, R.uniform(.34, .48))
        cobble(mb, R, x + .26, y - .17, 0, R.uniform(.16, .25), flat=.5)
    for i in range(18):
        cobble(mb, R, R.uniform(-1.6, 1.6), R.uniform(-1.0, -.1), 0, R.uniform(.07, .15), flat=.5)
    for x, y, h, k in ((-1.25, .48, 1.25, 6), (-.55, .60, .95, 3), (.62, .46, 1.40, 7), (1.35, .55, .90, 3)):
        reeds(mb, R, x, y, 60, h, spread=.17, heads=k)
    for x in (-1.6, -.9, -.1, .25, 1.0, 1.6):
        grass_clump(mb, R, x, R.uniform(.30, .72), 26, R.uniform(.30, .60), spread=.14)
    for x in (-1.0, .9):                                                  # canne spezzate nell'alveo
        wood(mb, R, (x, -.35, .06), (x + .55, -.62, .05), .013, .008, wob=.2)


# ---------- 7. gradoni di cascata asciutta: tre salti di 0,42 m che salgono verso +Y
def dry_cascade(mb, R):
    levels = ((-1.45, .42), (-.25, .84), (.95, 1.26))                   # (fronte del gradone, quota)
    mud_plates(mb, R, -.90, .95, -2.30, -1.60, .012, .40)
    for i, (y0, top) in enumerate(levels):
        z = top - .42
        # soglia: due lastre chiare a sbalzo sul salto
        for x, w in ((-.50, 1.04), (.52, 1.00)):
            stone(mb, R, (x, y0 + .22, top - .08), (w, .52, .17), R.choice((WHITE, CHALK)), yaw=R.uniform(-.05, .05),
                  n=(5, 4, 2), ground=None)
        for x, w in ((-.66, .72), (.02, .66), (.68, .70)):              # alzata
            stone(mb, R, (x, y0 + .34, z + .13), (w, .42, .30), R.choice((WARM, (.82, .66, .50))), n=(5, 3, 2))
        mud_plates(mb, R, -.78, .85, y0 + .66, y0 + 1.22, top - .04, .46)
        stone(mb, R, (0, y0 + .85, top / 2 - .09), (1.85, 1.10, top - .04), (.66, .46, .34), n=(5, 3, 2))
        for k in range(6):
            cobble(mb, R, R.uniform(-.75, .75), y0 + R.uniform(.55, 1.15), top - .03, R.uniform(.09, .18), flat=.55)
        for side in (-1, 1):                                             # spalle di conci e zolla in cima
            for c in range(i + 1):
                for k in range(2):
                    stone(mb, R, (side * (1.20 + R.uniform(-.05, .05) - .03 * c),
                                  y0 + .32 + k * .60 + (c % 2) * .10, .17 + c * .40), (.52, .62, .42), n=(4, 3, 2))
            rock(mb, random.Random(R.random()), (side * 1.62, y0 + .62, top / 2 + .02), (.82, 1.28, top + .10),
                 (.80, .60, .44), sq=4.5, chips=5, ground=0.0, n=(6, 3, 2), turf=.3)
            for k in range(4):
                grass_clump(mb, R, side * R.uniform(1.30, 1.90), y0 + R.uniform(.1, 1.15), 14, R.uniform(.25, .52),
                            spread=.13, ears=k == 0, z=top + .02)
    for x in (-1.3, 0, 1.3):                                             # testata
        stone(mb, R, (x, 2.35, .55), (1.40, .55, 1.25), WARM, n=(5, 3, 2), sq=3.5)
    for x in (-.8, -.2, .9):
        grass_clump(mb, R, x, 2.30, 24, .45, spread=.14, z=1.14)
    # palo con braccio e fune in cima a sinistra, come sulla tavola
    wood(mb, R, (-1.58, .20, .50), (-1.62, .20, 2.02), .09, .075, wob=.10)
    wood(mb, R, (-1.95, .18, 1.72), (-.85, .18, 1.90), .065, .055)
    lashing(mb, R, (-1.61, .20, 1.76), .095, .18, coils=5)
    lashing(mb, R, (-1.01, .18, 1.87), .068, .10, coils=3)
    rope(mb, R, (-1.60, .11, 1.62), (-1.02, .11, 1.86), sag=.34, r=.018)
    rope(mb, R, (-.99, .12, 1.84), (-.99, .12, 1.05), r=.018)
    for i in range(26):                                                  # massi al piede
        a = math.pi * (.0 + i / 25)
        x, y = 1.85 * math.cos(a), -1.30 - 1.0 * math.sin(a)
        if abs(x) > .5:
            cobble(mb, R, x, y, 0, R.uniform(.24, .40))
    for x, y in ((-1.95, -1.6), (1.95, -1.5), (-1.3, -2.15), (1.35, -2.10)):
        grass_clump(mb, R, x, y, 28, R.uniform(.35, .6), spread=.15)
    reeds(mb, R, 1.55, -1.75, 30, .80, spread=.12, heads=4)


def box(w, d, h):
    return [((-w / 2, -d / 2, 0), (w / 2, d / 2, h))]


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "spring_fountain": (spring_fountain, [((-1.22, .20, 0), (1.22, .70, 1.45)), ((-1.08, -.90, 0), (1.08, .20, .55))],
                        311),
    "spring_trough": (spring_trough, [((-.86, -.78, 0), (.86, .22, .60)), ((-.90, .22, 0), (.95, 1.0, .95))], 313),
    "stepping_ford": (stepping_ford, [((.66, -1.53, 0), (.90, -1.37, .92)), ((-.82, 1.40, 0), (-.60, 1.56, .82))], 317),
    "footbridge_low": (footbridge_low, [((-1.48, -.73, 0), (-.96, .73, .22)), ((-1.0, -.58, .10), (1.0, .58, .30)),
                                        ((.96, -.73, 0), (1.48, .73, .22)), ((-1.25, .60, 0), (-1.03, .76, 1.05)),
                                        ((1.03, .60, 0), (1.25, .76, 1.05))], 331),
    "dry_well": (dry_well, [((-.98, -.55, 0), (.98, .98, .88)), ((-.55, -.98, 0), (.20, -.55, .88)),
                            ((-1.03, -.1, .88), (-.82, .1, 2.05)), ((.82, -.1, .88), (1.03, .1, 2.05))], 337),
    "reed_bank_dry": (reed_bank_dry, None, 347),
    "dry_cascade": (dry_cascade, [((-.95, -1.45, 0), (.95, -.25, .40)), ((-.95, -.25, 0), (.95, .95, .82)),
                                  ((-.95, .95, 0), (.95, 2.10, 1.22)), ((-2.0, -1.45, 0), (-.95, -.25, .50)),
                                  ((.95, -1.45, 0), (2.0, -.25, .50)), ((-2.0, -.25, 0), (-.95, .95, .92)),
                                  ((.95, -.25, 0), (2.0, .95, .92)), ((-2.0, .95, 0), (-.95, 2.60, 1.34)),
                                  ((.95, .95, 0), (2.0, 2.60, 1.34)), ((-.95, 2.10, 0), (.95, 2.62, 1.20))], 349),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "water_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
