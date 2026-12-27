"""Villaggio del frutteto abbandonato nelle Hollow Plains (tavola concept 133), in Blender, zero crediti (D-055):
fontana asciutta, pergola e funi con teli, frutta sui rami e a terra.
Uso: python hollow_plains_orchard.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in orchard_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

VERDIGRIS = (.50, .74, .70)     # il bacile di rame ossidato del concept
LINEN = (1.0, .95, .80)
ORANGE, AMBER = (1.0, .52, .10), (1.0, .72, .16)


# ---------- 1. fontana asciutta: vasca tonda di conci, fusto con due bacili, fondo di lastre e foglie
def dry_fountain(mb, R):
    radius = 3.3
    for course, (z, h, grow) in enumerate(((.02, .30, .14), (.29, .26, 0.0), (.55, .14, .12))):
        n = 22
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (course % 2) + R.uniform(-.06, .06)) / n
            r = radius + grow / 2
            if course == 2 and i in (4, 5):                   # due conci di cimasa caduti
                stone(mb, R, ((r + .75) * math.cos(a), (r + .75) * math.sin(a), .10), (.55, .85, .15),
                      yaw=a + R.uniform(-.6, .6), tilt=R.uniform(-.2, .2), n=(5, 3, 2))
                continue
            stone(mb, R, (r * math.cos(a), r * math.sin(a), z + h / 2 - .02), (.46 + grow, 2 * math.pi * r / n * 1.04, h),
                  yaw=a, n=(5, 3, 2))
    for i in range(46):                                       # lastre del fondo
        a, d = R.uniform(0, 6.28), math.sqrt(R.random()) * (radius - .45)
        r = random.Random(R.random())
        if LOD == 2 and i % 3:
            continue
        rock(mb, r, (d * math.cos(a), d * math.sin(a), .02), (r.uniform(.45, .95), r.uniform(.4, .8), .08),
             r.choice((CHALK, WARM, WARM)), sq=5.0, chips=6, rough=.09, n=(6, 3, 2), period=.8,
             rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z'))
    lathe(mb, (0, 0, .02), [(.78, 0), (.80, .14), (.55, .22), (.34, .34), (.28, .90), (.40, 1.02), (.30, 1.08)],
          STONES[13], (1.0, .98, .92))
    lathe(mb, (0, 0, 1.08), [(.30, 0), (.62, .10), (1.12, .30), (1.18, .40), (1.06, .42), (.95, .30), (.22, .20)],
          PLASTER, VERDIGRIS)
    lathe(mb, (0, 0, 1.30), [(.22, 0), (.17, .45), (.24, .55), (.20, .62)], STONES[13], (1.0, .98, .92))
    lathe(mb, (0, 0, 1.90), [(.20, 0), (.52, .14), (.60, .24), (.52, .25), (.14, .14)], PLASTER, VERDIGRIS)
    lathe(mb, (0, 0, 2.02), [(.13, 0), (.09, .25), (.16, .36), (.11, .48), (.02, .60)], PLASTER, VERDIGRIS)
    for i in range((150, 60, 20)[LOD]):                       # foglie secche nella vasca
        a, d = R.uniform(0, 6.28), R.uniform(.9, radius - .35)
        blade(mb, random.Random(R.random()), (d * math.cos(a), d * math.sin(a), .07), R.uniform(.07, .14),
              (.05, .08, .14)[LOD], R.uniform(1.2, 1.5), R.uniform(0, 6.28), R.choice((1, 3)), .4)
    for _ in range(16):
        a = R.uniform(0, 6.28)
        grass_clump(mb, R, (radius + .38) * math.cos(a), (radius + .38) * math.sin(a), 18, R.uniform(.18, .42),
                    spread=.12, ears=False)


# ---------- 2. pergola con i teli (a destra nel concept): sei pali, travi, frasche, teli che pendono
def cloth_pergola(mb, R):
    r = random.Random(R.random())
    for x in (-2.4, 0.0, 2.4):
        for y in (-1.3, 1.3):
            h = 2.45 + R.uniform(-.08, .08)
            log(mb, r, (x + R.uniform(-.05, .05), y, -.15), (x, y, h), .11, .085, wob=.14)
            lashing(mb, R, (x, y, h - .14), .10, .16)
            for i in range(3):
                a = i * 2.1 + R.uniform(-.3, .3)
                stone(mb, R, (x + .2 * math.cos(a), y + .2 * math.sin(a), .06), (.24, .20, .15), yaw=a, n=(4, 3, 2))
    for y in (-1.3, 1.3):
        log(mb, r, (-2.9, y, 2.45), (2.9, y, 2.50), .09, .08, wob=.08)
    for i in range(11):
        x = -2.7 + i * .54 + R.uniform(-.08, .08)
        log(mb, r, (x, -1.7, 2.56), (x + R.uniform(-.12, .12), 1.7, 2.58), .045, .04, wob=.16)
    for i in range((520, 200, 60)[LOD]):                      # frasche secche sopra le traverse
        blade(mb, random.Random(R.random()), (R.uniform(-2.8, 2.8), R.uniform(-1.6, 1.6), 2.6), R.uniform(.18, .42),
              (.05, .09, .18)[LOD], R.uniform(1.15, 1.5), R.uniform(0, 6.28), R.choice((1, 3)), .5)
    cloth(mb, R, (-2.35, -1.38, 2.42), (-.15, -1.38, 2.36), .85, LINEN, flap=.0, ragged=.45)
    cloth(mb, R, (.25, -1.38, 2.40), (2.3, -1.38, 2.44), .50, RUST, flap=.0, ragged=.6)
    cloth(mb, R, (2.45, -1.2, 2.40), (2.45, 1.2, 2.42), 1.35, LINEN, ragged=.4)
    for x in (-1.6, -.8, 1.2):                                # grandi orci e cassa sotto la pergola
        h = R.uniform(.55, .8)
        lathe(mb, (x, .8 + R.uniform(-.2, .2), 0), [(.16, 0), (.30, .14), (.34, h * .55), (.20, h * .85), (.14, h * .92),
                                                    (.18, h)], PLASTER, (.86, .52, .34))
    plank(mb, r, (.35, .9, .26), (.8, .6, .52), Matrix.Rotation(.3, 4, 'Z'))
    for _ in range(14):
        grass_clump(mb, R, R.uniform(-2.8, 2.8), R.choice((-1.5, 1.5)), 18, R.uniform(.25, .5), spread=.12, ears=False)


# ---------- 3. funi fra pali con i panni rimasti (a sinistra nel concept)
def cloth_posts(mb, R):
    r = random.Random(R.random())
    tops = []
    for x, ht, lean in ((-2.0, 1.55, -.10), (0.05, 1.35, .08), (2.0, 1.20, .14)):
        top = Vector((x + lean, 0, ht))
        log(mb, r, (x, 0, -.15), top, .10, .075, wob=.16)
        lashing(mb, R, (x + lean * .8, 0, ht - .18), .092, .14)
        tops.append(top - Vector((0, .07, .18)))
        for i in range(4):
            a = i * 1.57 + R.uniform(-.3, .3)
            stone(mb, R, (x + .2 * math.cos(a), .2 * math.sin(a), .05), (.26, .22, .16), yaw=a, n=(4, 3, 2))
        grass_clump(mb, R, x, .14, 24, .45, spread=.14)
    rope(mb, R, tops[0], tops[1], sag=.26)
    rope(mb, R, tops[1], tops[2], sag=.30)
    a, b = tops[1].lerp(tops[2], .28), tops[1].lerp(tops[2], .70)
    cloth(mb, R, (a.x, a.y - .02, a.z - .24), (b.x, b.y - .02, b.z - .24), .80, LINEN, flap=.12, ragged=.4)
    a = tops[0].lerp(tops[1], .55)
    cloth(mb, R, (a.x, a.y - .02, a.z - .25), (a.x + .42, a.y - .02, a.z - .22), .50, (.78, .50, .38), ragged=.5)
    p = tops[2]
    rope(mb, R, p, p + Vector((.02, -.05, -.34)), r=.018)
    lathe(mb, (p.x + .02, p.y - .05, p.z - .62), [(.12, 0), (.13, .02), (.09, .06), (.075, .18), (.03, .25), (.02, .29)],
          PLASTER, BRONZE)


def fruit(mb, c, radius, tint):
    lathe(mb, c, [(radius * .25, -radius), (radius * .86, -radius * .55), (radius, 0), (radius * .82, radius * .6),
                  (radius * .2, radius * .95)], PLASTER, tint, seg=(8, 6, 4))


# ---------- 4. frutta sui rami (guscio della chioma di un albero da frutto) e caduta ai piedi
def orchard_fruit(mb, R):
    for i in range(150):
        a, up = R.uniform(0, 6.28), R.uniform(-.75, .75)
        flat = math.sqrt(1 - up * up)
        d = R.uniform(.86, 1.02)
        c = (3.0 * flat * d * math.cos(a), 3.0 * flat * d * math.sin(a), 3.9 + 1.55 * up * d)
        size, tint = R.uniform(.085, .125), R.choice((ORANGE, ORANGE, AMBER))
        if LOD == 2 or (LOD == 1 and i % 2):
            continue
        for k in range(R.randint(1, 3)):
            fruit(mb, (c[0] + .17 * k * math.cos(a + 1.6), c[1] + .17 * k * math.sin(a + 1.6), c[2] - .10 * k),
                  size * (1 - .08 * k), tint)
    for i in range(40):
        a, d = R.uniform(0, 6.28), R.uniform(.5, 3.0)
        size = R.uniform(.07, .10)
        if LOD < 2:
            fruit(mb, (d * math.cos(a), d * math.sin(a), size * .7), size, R.choice((ORANGE, AMBER, (.62, .34, .12))))
    for _ in range(12):
        a, d = R.uniform(0, 6.28), R.uniform(.7, 2.6)
        grass_clump(mb, R, d * math.cos(a), d * math.sin(a), 16, R.uniform(.2, .45), spread=.13, ears=False)


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "dry_fountain": (dry_fountain, [((-3.55, -1.4, 0), (-2.6, 1.4, .68)), ((2.6, -1.4, 0), (3.55, 1.4, .68)),
                                    ((-1.4, -3.55, 0), (1.4, -2.6, .68)), ((-1.4, 2.6, 0), (1.4, 3.55, .68)),
                                    ((-.8, -.8, 0), (.8, .8, 2.6))], 131),
    "cloth_pergola": (cloth_pergola, [((x - .12, y - .12, 0), (x + .12, y + .12, 2.5))
                                      for x in (-2.4, 0.0, 2.4) for y in (-1.3, 1.3)], 137),
    "cloth_posts": (cloth_posts, [((-2.12, -.12, 0), (-1.88, .12, 1.55)), ((-.07, -.12, 0), (.17, .12, 1.35)),
                                  ((1.88, -.12, 0), (2.18, .12, 1.2))], 139),
    "orchard_fruit": (orchard_fruit, None, 149),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "orchard_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
