"""Cerchio di pietre sulla collina (tavola concept 135), in Blender, zero crediti (D-055): menhir alti e diversi,
la lastra al centro, il palo con lo straccio rosso sulla salita.
Uso: python hollow_plains_circle.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in circle_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

# nome: (altezza, larghezza, spessore, inclinazione, punta che pende)
STONES_SPEC = {"menhir_a": (6.2, 2.5, 1.45, .03, .2), "menhir_b": (5.2, 2.7, 1.35, -.05, -.22), "menhir_c": (4.4, 2.2, 1.55, .08, .12)}


def whole(mb, face0, region):
    """La texture della pietra stesa una volta sola su ogni lato: ripetuta a specchio, sui massi grandi faceva
    una macchia simmetrica."""
    used = {i for f in mb.f[face0:] for i in f}
    lo = [min(mb.v[i][k] for i in used) for k in range(3)]
    size = [max(mb.v[i][k] for i in used) - lo[k] for k in range(3)]
    for fi in range(face0, len(mb.f)):
        pts = [mb.v[i] for i in mb.f[fi]]
        normal = (pts[2] - pts[0]).cross(pts[3] - pts[1])
        axis = max(range(3), key=lambda k: abs(normal[k]))
        a, b = [k for k in range(3) if k != axis]
        mb.uv[fi] = [uv(region, (p[a] - lo[a]) / size[a], (p[b] - lo[b]) / size[b]) for p in pts]


def menhir(mb, R, high, wide, thick, tilt, hook):
    first = len(mb.v)
    face0, region = len(mb.f), STONES[0]
    rock(mb, random.Random(R.random()), (0, 0, high / 2 - .25), (wide, thick, high + .5), R.choice((CHALK, WARM, WHITE)),
         sq=5.0, chips=11, rough=.10, ground=0.0, n=(22, 9, 4), period=1.6, region=region)
    whole(mb, face0, region)
    for i in range(first, len(mb.v)):                        # rastremato in alto, con la punta che pende e la schiena storta
        v = mb.v[i]
        t = max(0.0, min(1.0, v.z / high))
        k = 1.0 - .38 * t * t
        mb.v[i] = Vector((v.x * k + tilt * v.z + hook * t ** 3, v.y * (1.0 - .25 * t), v.z + hook * v.x * .35 * t ** 4))
    rubble(mb, R, 9, (-wide, wide, -thick - .4, thick + .4), .12, .34)
    for i in range(20):
        a = 2 * math.pi * i / 20 + R.uniform(-.2, .2)
        grass_clump(mb, R, (wide * .55 + .1) * math.cos(a), (thick * .55 + .15) * math.sin(a), 20,
                    R.uniform(.3, .75), spread=.13, ears=i % 4 == 0)


def altar_slab(mb, R):
    """La lastra al centro: bassa, ci si sale sopra con un passo; accanto un menhir caduto."""
    for x in (-.8, .8):
        stone(mb, R, (x, 0, .10), (.7, 1.3, .30), n=(5, 3, 2))
    stone(mb, R, (0, 0, .30), (2.8, 1.7, .22), yaw=.03, n=(10, 6, 2))
    rock(mb, random.Random(R.random()), (3.4, 1.2, .28), (3.8, 1.1, .7), CHALK, sq=5.0, chips=10, rough=.09, ground=0.0,
         n=(14, 6, 3), period=1.4, rot=Matrix.Rotation(.7, 4, 'Z') @ Matrix.Rotation(.08, 4, 'Y'))
    for _ in range(24):
        a, d = R.uniform(0, 6.28), R.uniform(1.7, 4.2)
        s = R.uniform(.4, .95)
        stone(mb, R, (d * math.cos(a), d * math.sin(a), -.01), (s * 1.2, s, .09), yaw=a, n=(5, 3, 2), ground=None)
    for _ in range(16):
        a = R.uniform(0, 6.28)
        grass_clump(mb, R, 2.2 * math.cos(a), 1.7 * math.sin(a), 16, R.uniform(.2, .45), spread=.12, ears=False)


def flag_post(mb, R):
    """Il palo dei viandanti con lo straccio rosso e il mucchio di sassi."""
    r = random.Random(R.random())
    log(mb, r, (0, 0, -.2), (.16, 0, 2.55), .14, .09, wob=.18)
    for z in (1.55, 2.25):
        lashing(mb, R, (z * .06, 0, z), .13, .24, coils=5)
    cloth(mb, R, (.12, -.06, 2.28), (-.62, -.10, 2.12), .80, RUST, flap=-.35, ragged=.55)
    for k, (z, w) in enumerate(((.10, .8), (.28, .62), (.44, .46), (.58, .32), (.70, .2))):
        for i in range(max(1, 4 - k)):
            a = i * 2.1 + k
            d = w * .5 if k < 3 else .02
            stone(mb, R, (.85 + d * math.cos(a), .15 + d * math.sin(a), z), (w * .7, w * .6, .2), yaw=a, n=(4, 3, 2))
    for _ in range(14):
        grass_clump(mb, R, R.uniform(-.6, 1.4), R.uniform(-.5, .7), 20, R.uniform(.25, .65), spread=.12, ears=False)


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {name: (lambda mb, R, s=spec: menhir(mb, R, *s),
                 [((-spec[1] * .45, -spec[2] * .45, 0), (spec[1] * .45, spec[2] * .45, spec[0] * .9))], 163 + i * 3)
          for i, (name, spec) in enumerate(STONES_SPEC.items())}
PIECES["altar_slab"] = (altar_slab, [((-1.4, -.85, 0), (1.4, .85, .41))], 179)
PIECES["flag_post"] = (flag_post, [((-.14, -.14, 0), (.28, .14, 2.5))], 181)

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "circle_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
