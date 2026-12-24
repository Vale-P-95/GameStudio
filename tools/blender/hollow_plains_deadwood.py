"""Ceppi, tronchi, radici, arbusti e funghi delle Pianure (tavole concept 119, 120), in Blender, zero crediti (D-055).
Uso: python hollow_plains_deadwood.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in deadwood_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

OCHRE, CREAM, ONION = (.93, .62, .24), (1.0, .93, .74), (.90, .50, .22)
BLUE = (.42, .55, .72)
EMBER = (1.0, .42, .10)


def wood(mb, R, a, b, r0, r1=None, wob=.10):
    log(mb, random.Random(R.random()), a, b, r0, r1 or r0 * .9, wob=wob)


def board(mb, R, c, size, rot=None, long=0):
    plank(mb, random.Random(R.random()), c, size, rot, long)


def base_grass(mb, R, rx, ry, count=12, h=(.18, .42)):
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.3, .3)
        grass_clump(mb, R, rx * math.cos(a), ry * math.sin(a), 14, R.uniform(*h), spread=.10, ears=i % 4 == 0)


def box(w, d, h):
    return [((-w / 2, -d / 2, 0), (w / 2, d / 2, h))]


BARK = (.78, .66, .52)
BLEACHED = (1.0, .98, .94)
SAGE, RED, CAP, STEM = (.60, .72, .52), (.80, .30, .14), (.86, .46, .22), (1.0, .92, .76)


def limb(mb, R, start, direction, length, radius, depth, spread=.7):
    """Ramo storto che si biforca: tre segmenti, poi due o tre figli piu' sottili."""
    p, d = Vector(start), Vector(direction).normalized()
    r = radius
    for k in range(3):
        d = (d + Vector((R.uniform(-.35, .35), R.uniform(-.35, .35), R.uniform(-.12, .30)))).normalized()
        q = p + d * length / 3
        wood(mb, R, p, q, r, r * .84, wob=.16)
        p, r = q, r * .84
    if depth <= (1 if LOD == 2 else 0):
        wood(mb, R, p, p + d * length * .35, r * .8, .006, wob=.1)
        return
    for _ in range(R.choice((2, 2, 3))):
        side = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.1, .8))).normalized()
        limb(mb, R, p, d * (1 - spread) + side * spread, length * R.uniform(.62, .8), r * .82, depth - 1, spread)


def roots(mb, R, radius, reach, count):
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.25, .25)
        c, s = math.cos(a), math.sin(a)
        mid = (c * reach * .55, s * reach * .55, R.uniform(.05, .20))
        wood(mb, R, (c * radius * .5, s * radius * .5, radius * 1.3), mid, radius * .55, radius * .32, wob=.2)
        wood(mb, R, mid, (c * reach + R.uniform(-.2, .2), s * reach + R.uniform(-.2, .2), -.08),
             radius * .32, .015, wob=.2)


def dead_tree(mb, R):
    wood(mb, R, (0, 0, -.2), (.12, .05, 1.5), .46, .33, wob=.2)
    wood(mb, R, (.12, .05, 1.45), (-.08, -.04, 2.6), .34, .24, wob=.2)
    limb(mb, R, (-.08, -.04, 2.55), (-.7, 0, .8), 1.9, .22, 2)
    limb(mb, R, (-.02, 0, 2.3), (.8, .2, .6), 1.8, .20, 2)
    limb(mb, R, (.10, .04, 1.6), (.3, -.9, .5), 1.3, .14, 1)
    roots(mb, R, .40, 1.5, 7)
    rubble(mb, R, 6, (-.9, .9, -.9, .9), .12, .3)
    base_grass(mb, R, .75, .75, 14, (.2, .5))


def fallen_trunk(mb, R):
    wood(mb, R, (-1.9, .05, .30), (-.2, -.05, .40), .34, .30, wob=.18)
    wood(mb, R, (-.25, -.05, .40), (1.6, .10, .34), .30, .20, wob=.18)
    for x, d in ((-.9, (.1, -.5, .9)), (.3, (.3, .6, .8)), (1.0, (.5, -.3, .8))):
        limb(mb, R, (x, 0, .52), d, .75, .085, 1)
    for i in range(7):                                        # zolla di radici scalzata
        a = 2 * math.pi * i / 7
        limb(mb, R, (-1.88, .05, .32), (-.6, math.cos(a), math.sin(a) + .25), .65, .10, 0)
    base_grass(mb, R, 1.7, .55, 20, (.2, .5))


def old_stump(mb, R):
    wood(mb, R, (0, 0, -.15), (.02, 0, .62), .44, .36, wob=.14)
    for i in range(7):
        a = R.uniform(0, 6.28)
        wood(mb, R, (.24 * math.cos(a), .24 * math.sin(a), .55), (.29 * math.cos(a), .29 * math.sin(a),
             .62 + R.uniform(.05, .28)), .07, .008, wob=.1)
    roots(mb, R, .34, 1.0, 8)
    base_grass(mb, R, .75, .75, 14, (.18, .4))


def root_tangle(mb, R):
    for i in range(6):
        a = 2 * math.pi * i / 6
        limb(mb, R, (0, 0, .12), (math.cos(a), math.sin(a), R.uniform(.1, .7)), R.uniform(.7, 1.1), .11, 1, .55)
    rock(mb, random.Random(R.random()), (0, 0, .12), (.75, .65, .40), WARM, sq=3.0, chips=8, ground=0.0, n=(9, 5, 3))
    base_grass(mb, R, .8, .8, 12, (.18, .4))


def twigs(mb, R, count, tint, height, spread, leaf=.05, leaves=26):
    """Cespuglio: rametti a raggiera con foglioline a lama."""
    old = K["BLADES"]
    for i in range(count if LOD == 0 else count // (2 if LOD == 1 else 4)):
        a, t = R.uniform(0, 6.28), R.random() ** .6
        tip = Vector((math.cos(a) * spread * t, math.sin(a) * spread * t, height * (1.05 - .55 * t) * R.uniform(.7, 1.1)))
        base = Vector((tip.x * .12, tip.y * .12, 0))
        wood(mb, R, base, tip, .022 * (1.6 if LOD == 2 else 1), .006, wob=.05)
        for j in range(leaves if LOD == 0 else leaves // (2 if LOD == 1 else 4)):
            u = R.uniform(.35, 1.02)
            p = base.lerp(tip, u) + Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), R.uniform(-.04, .04)))
            d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.1, 1))).normalized()
            side = d.orthogonal().normalized() * leaf * (.34 if LOD == 0 else .7)
            end = p + d * leaf * (1.6 if LOD == 0 else 2.6)
            shade = R.uniform(.75, 1.05)
            c = tuple(min(1, v * shade) for v in tint)
            mid = p.lerp(end, .5)
            us = [uv(PLASTER, .1, .1), uv(PLASTER, .9, .4), uv(PLASTER, .5, .9), uv(PLASTER, .1, .5)]
            mb.add([p, mid + side, end, mid - side], [(0, 1, 2, 3)], us, [c] * 4)
            mb.add([p, mid + side, end, mid - side], [(3, 2, 1, 0)], us, [c] * 4)


def sage_bush(mb, R):
    twigs(mb, R, 46, SAGE, .85, .70, leaf=.055)
    base_grass(mb, R, .65, .65, 8, (.15, .3))


def red_bush(mb, R):
    twigs(mb, R, 40, RED, .70, .62, leaf=.040, leaves=20)
    base_grass(mb, R, .6, .6, 8, (.15, .3))


def mushroom_cluster(mb, R):
    for x, y, h, r in ((0, 0, .34, .17), (.24, .10, .22, .12), (-.20, .14, .18, .10), (.10, -.22, .15, .09),
                       (-.16, -.14, .11, .07), (.30, -.10, .09, .055)):
        lathe(mb, (x, y, -.02), [(r * .34, 0), (r * .24, h * .45), (r * .22, h * .8)], PLASTER, STEM, seg=(14, 9, 6))
        lathe(mb, (x, y, h * .66), [(r * .2, h * .10), (r, 0), (r * 1.04, h * .10), (r * .82, h * .28),
                                    (r * .46, h * .40), (r * .05, h * .44)], PLASTER, CAP, seg=(20, 12, 7))
    rubble(mb, R, 5, (-.45, .45, -.45, .45), .07, .15)
    base_grass(mb, R, .42, .42, 10, (.08, .2))


def bleached(fn):
    """Legno secco sbiancato dal sole: la corteccia prende la regione chiara dell'intonaco."""
    def run(mb, R):
        old = K["WOODS"]
        K["WOODS"] = [PLASTER]
        fn(mb, R)
        K["WOODS"] = old
    return run


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "dead_tree": (bleached(dead_tree), box(.55, .55, 2.6), 277),
    "fallen_trunk": (fallen_trunk, [((-2.0, -.33, 0), (1.6, .33, .66))], 281),
    "old_stump": (old_stump, box(.8, .8, .65), 283),
    "root_tangle": (root_tangle, box(.8, .7, .4), 293),
    "sage_bush": (sage_bush, box(.2, .2, .4), 307),
    "red_bush": (red_bush, box(.2, .2, .4), 311),
    "mushroom_cluster": (mushroom_cluster, box(.2, .2, .1), 313),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "deadwood_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
