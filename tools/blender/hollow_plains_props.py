"""Prop e resti delle Pianure (tavole concept 118, 122, 124, 125, 128-131), in Blender, zero crediti (D-055).
Uso: python hollow_plains_props.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in props_stats.json."""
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


def pot(mb, c, r, h, tint, region=None):
    lathe(mb, c, [(r * .15, 0), (r * .8, h * .12), (r, h * .45), (r * .78, h * .82), (r * .92, h), (r * .70, h * .96),
                  (r * .1, h * .80)], region or PLASTER, tint, seg=(20, 12, 7))


def bell_shape(mb, c, r):
    """Campana appesa: c = cima."""
    h = r * 1.7
    lathe(mb, (c[0], c[1], c[2] - h), [(r * 1.12, 0), (r * .98, h * .10), (r * .72, h * .35), (r * .62, h * .72),
                                      (r * .45, h * .92), (r * .08, h)], IRON, BRONZE, seg=(24, 14, 8))


def bell_post(mb, R):
    wood(mb, R, (-.55, 0, -.2), (-.50, 0, 2.75), .13, .10)
    wood(mb, R, (-.62, 0, 2.55), (.75, 0, 2.62), .09, .075)
    wood(mb, R, (-.50, 0, 1.85), (.05, 0, 2.55), .06)
    lashing(mb, R, (-.51, 0, 2.55), .14, .22, coils=5)
    rope(mb, R, (.45, 0, 2.56), (.45, 0, 2.28), r=.022)
    bell_shape(mb, (.45, 0, 2.30), .27)
    rope(mb, R, (.45, 0, 1.86), (.45, 0, 1.45), r=.018)
    cloth(mb, R, (-.62, -.10, 2.45), (-.34, -.12, 2.45), .75, RUST, ragged=.45)
    rubble(mb, R, 10, (-1.0, -.1, -.45, .45), .12, .34)
    base_grass(mb, R, .75, .55)


def ribbon_pole(mb, R):
    wood(mb, R, (0, 0, -.2), (.22, 0, 2.9), .075, .05, wob=.16)
    wood(mb, R, (.0, 0, 2.55), (.46, 0, 2.75), .035)
    lashing(mb, R, (.19, 0, 2.6), .09, .2, coils=5)
    for k, tint in enumerate((RUST, OCHRE, CREAM, BLUE, RUST, OCHRE)):
        x, z = .20 + .02 * k, 2.82 - .09 * k
        y = -.05 + .02 * (k % 3)
        cloth(mb, R, (x, y, z), (x + .07, y, z - .06), R.uniform(.7, 1.35), tint, flap=R.uniform(.25, .75), ragged=.1)
    rubble(mb, R, 8, (-.45, .45, -.4, .4), .14, .34)
    base_grass(mb, R, .5, .45)


def roof(mb, R, z, half_w, depth, rise):
    """Tettuccio a due falde di assicelle."""
    for side in (-1, 1):
        ang = math.atan2(rise, half_w)
        rot = Matrix.Rotation(side * ang, 4, 'Y')
        for k in range(4):
            u = (k + .5) / 4
            board(mb, R, (side * half_w * u, R.uniform(-.015, .015), z + rise * (1 - u) + .012 * k),
                  (half_w / 4 / math.cos(ang) * 1.25, depth + R.uniform(-.04, .05), .045), rot=rot, long=1)
    wood(mb, R, (0, -depth / 2 - .06, z + rise + .05), (0, depth / 2 + .06, z + rise + .05), .05)


def offering_shrine(mb, R):
    for course, (w, zc) in enumerate(((1.25, .12), (1.12, .36), (1.02, .60))):
        for x in (-w / 4, w / 4):
            stone(mb, R, (x + R.uniform(-.02, .02), 0, zc), (w / 2 * 1.02, .72, .25), yaw=R.uniform(-.04, .04))
    stone(mb, R, (0, 0, .78), (1.22, .86, .13), n=(8, 5, 2))
    for x in (-.48, .48):
        wood(mb, R, (x, .12, .8), (x, .12, 1.95), .065)
        lashing(mb, R, (x, .12, 1.86), .08, .12)
    wood(mb, R, (-.58, .12, 1.90), (.58, .12, 1.90), .055)
    roof(mb, R, 1.92, .82, .80, .34)
    rope(mb, R, (.0, .05, 1.88), (.0, .05, 1.70), r=.016)
    bell_shape(mb, (0, .05, 1.72), .13)
    for x, r in ((-.33, .13), (.05, .10), (.36, .12)):
        pot(mb, (x, -.14, .845), r, r * .9, COPPER, IRON)
    cloth(mb, R, (.18, -.45, .84), (.55, -.45, .84), .50, RUST, ragged=.2)
    base_grass(mb, R, .85, .65, 16)


def offering_ring(mb, R):
    for i in range(14):
        a = 2 * math.pi * i / 14
        stone(mb, R, (1.05 * math.cos(a), 1.05 * math.sin(a), .06), (.38, .30, .17), yaw=a + 1.57, n=(5, 4, 2))
    z = 0.0
    for w, h in ((.62, .22), (.44, .18), (.30, .15), (.18, .16)):
        rock(mb, random.Random(R.random()), (R.uniform(-.03, .03), R.uniform(-.03, .03), z + h / 2), (w, w * .85, h),
             CHALK, sq=3.0, chips=4, rough=.07, ground=0.0, n=(8, 4, 2))
        z += h * .9
    for i in range(5):
        a = R.uniform(0, 6.28)
        pot(mb, (.62 * math.cos(a), .62 * math.sin(a), 0), .09, .09, COPPER, IRON)
    base_grass(mb, R, 1.35, 1.35, 18, (.15, .35))


def lantern_shrine(mb, R):
    rock(mb, random.Random(R.random()), (0, 0, .12), (.85, .75, .32), CHALK, sq=4.0, chips=6, ground=0.0, n=(9, 5, 3))
    lathe(mb, (0, 0, .22), [(.24, 0), (.16, .12), (.14, .62), (.22, .74), (.34, .80), (.34, .86), (.05, .87)],
          PLASTER, CHALK, seg=(16, 10, 6))
    z = 1.09
    board(mb, R, (0, 0, z), (.58, .58, .06))
    for x in (-.23, .23):
        for y in (-.23, .23):
            board(mb, R, (x, y, z + .28), (.065, .065, .52), long=2)
    for k in range(-2, 3):
        for y in (-.235, .235):
            board(mb, R, (k * .085, y, z + .28), (.022, .022, .50), long=2)
        for x in (-.235, .235):
            board(mb, R, (x, k * .085, z + .28), (.022, .022, .50), long=2)
    pot(mb, (0, 0, z + .04), .12, .20, EMBER)
    board(mb, R, (0, 0, z + .55), (.60, .60, .06))
    lathe(mb, (0, 0, z + .57), [(.50, 0), (.36, .10), (.16, .30), (.04, .36)], STRAW[0], (.72, .50, .30), seg=(4, 4, 4))
    cloth(mb, R, (-.08, -.30, z), (.10, -.30, z), .42, RUST, ragged=.3)
    base_grass(mb, R, .6, .55)


def brazier_great(mb, R):
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        x, y = math.cos(a), math.sin(a)
        stone(mb, R, (x * .66, y * .66, .09), (.30, .30, .22), yaw=a, n=(5, 4, 2))
        wood(mb, R, (x * .66, y * .66, .16), (x * .46, y * .46, .86), .085, .07)
        lashing(mb, R, (x * .47, y * .47, .80), .09, .12)
    lathe(mb, (0, 0, .62), [(.06, 0), (.40, .07), (.68, .26), (.76, .40), (.82, .44), (.74, .45), (.62, .34),
                            (.10, .22)], IRON, COPPER, seg=(32, 18, 10))
    for i in range(16):
        a, d = R.uniform(0, 6.28), R.uniform(0, .5)
        rock(mb, random.Random(R.random()), (d * math.cos(a), d * math.sin(a), .98), (.16, .14, .10),
             EMBER if i % 2 else (.22, .18, .16), sq=2.5, chips=3, n=(5, 3, 2))
    base_grass(mb, R, .95, .95, 14, (.12, .30))


def torch_post(mb, R):
    wood(mb, R, (0, 0, -.2), (0, 0, 1.62), .075, .065)
    lathe(mb, (0, 0, 1.55), [(.08, 0), (.17, .14), (.25, .34), (.27, .38), (.22, .37), (.06, .20)], STRAW[1],
          (.80, .56, .30), seg=(18, 10, 6))
    for i in range(12):
        a = 2 * math.pi * i / 12
        wood(mb, R, (.06 * math.cos(a), .06 * math.sin(a), 1.50), (.29 * math.cos(a), .29 * math.sin(a), 2.02), .018)
    for z, r in ((1.66, .19), (1.88, .26)):
        lashing(mb, R, (0, 0, z), r, .05, coils=2)
    for i in range(10):
        a, d = R.uniform(0, 6.28), R.uniform(0, .14)
        rock(mb, random.Random(R.random()), (d * math.cos(a), d * math.sin(a), 1.92), (.12, .11, .13),
             EMBER, sq=2.5, chips=3, n=(5, 3, 2))
    rubble(mb, R, 7, (-.35, .35, -.35, .35), .12, .28)
    base_grass(mb, R, .4, .4, 10)


def cloth_tent(mb, R):
    posts = [(-1.6, -1.1, 2.05), (1.6, -1.1, 2.15), (-1.6, 1.1, 2.55), (1.6, 1.1, 2.65)]
    for x, y, h in posts:
        wood(mb, R, (x * 1.04, y * 1.04, -.2), (x, y, h + .12), .08, .065)
        lashing(mb, R, (x, y, h), .09, .16)
    wood(mb, R, (-1.75, -1.1, 2.04), (1.75, -1.1, 2.16), .055)
    wood(mb, R, (-1.75, 1.1, 2.54), (1.75, 1.1, 2.66), .055)
    nx, ny = (12, 6, 3)[LOD], (8, 4, 2)[LOD]
    patches = (CREAM, OCHRE, CREAM, RUST, OCHRE, CREAM)
    for k in range(6):                                  # tetto a toppe: tre per due
        cx, cy = k % 3, k // 3
        vs, us, cs = [], [], []
        px, py = max(2, nx // 3), max(2, ny // 2)
        for j in range(py + 1):
            for i in range(px + 1):
                u, v = (cx + i / px) / 3, (cy + j / py) / 2
                sag = .16 * math.sin(math.pi * u) * math.sin(math.pi * v) + .03 * math.sin(u * 19)
                vs.append(Vector((-1.68 + 3.36 * u, -1.22 + 2.44 * v,
                                  2.05 + .10 * u + .52 * (v * 2.44 - .12) / 2.2 + .07 - sag)))
                us.append(uv(CLOTH, i / px, j / py))
                cs.append(tuple(min(1, c * (.88 + .18 * math.sin(u * 11 + v * 7))) for c in patches[k]))
        faces = [(j * (px + 1) + i, j * (px + 1) + i + 1, (j + 1) * (px + 1) + i + 1, (j + 1) * (px + 1) + i)
                 for j in range(py) for i in range(px)]
        mb.add(vs, faces, us, cs)
        mb.add([v - Vector((0, 0, .012)) for v in vs], [f[::-1] for f in faces], us, cs)
    cloth(mb, R, (-1.6, 1.12, 2.52), (-.1, 1.12, 2.58), 2.2, OCHRE, ragged=.18)
    cloth(mb, R, (.1, 1.12, 2.58), (1.6, 1.12, 2.62), 1.7, RUST, ragged=.3)
    cloth(mb, R, (-1.6, -1.12, 2.0), (-1.05, -1.12, 2.03), 1.75, CREAM, ragged=.25)
    for x, y in ((-.9, .55), (-.35, .7), (.95, .6)):
        pot(mb, (x, y, 0), .25, .52, CREAM, CLOTH)
    board(mb, R, (.45, .35, .42), (.95, .5, .07))
    for x in (.08, .82):
        board(mb, R, (x, .35, .20), (.09, .42, .40), long=2)
    base_grass(mb, R, 1.95, 1.45, 14)


def rug_rail(mb, R):
    for x in (-.95, .95):
        wood(mb, R, (x, 0, -.2), (x, 0, 1.22), .075, .065)
        lashing(mb, R, (x, 0, 1.08), .085, .12)
        rubble(mb, R, 4, (x - .25, x + .25, -.25, .25), .12, .26)
    wood(mb, R, (-1.15, 0, 1.10), (1.15, 0, 1.10), .055)
    for y, drop in ((-.07, .86), (.09, .62)):
        for k, tint in enumerate((RUST, CREAM, OCHRE, RUST)):      # tappeto a bande
            x0 = -.70 + k * .35
            cloth(mb, R, (x0, y, 1.16), (x0 + .35, y, 1.16), drop, tint, ragged=.06)
    base_grass(mb, R, 1.15, .45)


def net_rack(mb, R):
    for x in (-1.0, 1.0):
        wood(mb, R, (x, 0, -.2), (x * .97, 0, 2.0), .075, .06)
    wood(mb, R, (-1.2, 0, 1.88), (1.2, 0, 1.92), .05)
    tops = [(-.85 + .17 * i, -.05, 1.86) for i in range(7)]
    for i in range(7):
        for d in (-3, 3):
            j = max(0, min(6, i + d))
            rope(mb, R, tops[i], (-.75 + .15 * j + R.uniform(-.03, .03), -.09, .80 + .1 * abs(3 - j) / 3), sag=.04, r=.010)
    for z in (1.55, 1.22, .95):
        rope(mb, R, (-.80, -.10, z), (.20, -.10, z - .04), sag=.07, r=.010)
    for x, z, r in ((.45, 1.25, .15), (.72, 1.45, .12), (.90, 1.10, .10)):
        rope(mb, R, (x, -.04, 1.90), (x, -.04, z + r * 1.4), r=.012)
        pot(mb, (x, -.04, z - r * .2), r, r * 1.8, (.86, .66, .42), CLOTH)
    base_grass(mb, R, 1.15, .4)


def onion_rack(mb, R):
    for x in (-.85, .85):
        wood(mb, R, (x, 0, -.2), (x, 0, 2.05), .07, .06)
        lashing(mb, R, (x, 0, 1.90), .08, .12)
    wood(mb, R, (-1.05, 0, 1.92), (1.05, 0, 1.95), .055)
    for k, x in enumerate((-.58, -.20, .19, .57)):
        low = R.uniform(.62, .95)
        rope(mb, R, (x, -.05, 1.92), (x, -.05, low), r=.014)
        z = low
        while z < 1.74:
            for side in (-1, 1):
                pot(mb, (x + side * R.uniform(.03, .065), -.05 + R.uniform(-.04, .04), z), R.uniform(.055, .08), .12,
                    ONION if k % 2 == 0 else (.92, .66, .34), PLASTER)
            z += .115
    for x, r in ((-.55, .22), (.5, .18)):
        pot(mb, (x, .28, 0), r, r * 1.6, (.74, .40, .22))
    base_grass(mb, R, 1.0, .45)


def cauldron_tripod(mb, R):
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        wood(mb, R, (.78 * math.cos(a), .78 * math.sin(a), -.1), (-.10 * math.cos(a), -.10 * math.sin(a), 1.85), .055, .04)
    lashing(mb, R, (0, 0, 1.66), .10, .18, coils=5)
    rope(mb, R, (0, 0, 1.62), (0, 0, 1.00), r=.016)
    lathe(mb, (0, 0, .46), [(.05, 0), (.27, .06), (.38, .24), (.34, .44), (.29, .50), (.33, .55), (.27, .54), (.05, .42)],
          IRON, (.62, .36, .22), seg=(28, 16, 9))
    for i in range(9):
        a = 2 * math.pi * i / 9
        stone(mb, R, (.52 * math.cos(a), .52 * math.sin(a), .07), (.24, .18, .17), yaw=a + 1.57, n=(5, 3, 2))
    for i in range(5):
        a = i * 1.26
        wood(mb, R, (.34 * math.cos(a), .34 * math.sin(a), .05), (-.08 * math.cos(a), -.08 * math.sin(a), .20), .045)
        rock(mb, random.Random(R.random()), (.12 * math.cos(a), .12 * math.sin(a), .12), (.14, .12, .12), EMBER,
             sq=2.5, chips=3, n=(5, 3, 2))
    base_grass(mb, R, .95, .95, 12, (.12, .28))


def tool_rest(mb, R):
    """Cavalletto con forcone e falce, vaglio di paglia e macina a mano."""
    for x in (-.9, .1):
        wood(mb, R, (x, .1, -.15), (x, .1, .95), .065)
    wood(mb, R, (-1.05, .1, .88), (.25, .1, .88), .05)
    wood(mb, R, (-.62, -.45, .03), (-.55, .08, 1.55), .026)                       # forcone
    wood(mb, R, (-.69, .09, 1.55), (-.41, .09, 1.55), .022)
    for x in (-.69, -.55, -.41):
        wood(mb, R, (x, .09, 1.55), (x, .14, 1.93), .018, .006, wob=.04)
    wood(mb, R, (-.18, -.45, .03), (-.12, .08, 1.48), .030)                       # falce
    pts = [(-.12 + .52 * math.sin(t * 1.9), .08, 1.46 + .14 * math.sin(t * 3.1) - .16 * t * t) for t in
           (0, .2, .4, .6, .8, 1.0)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        log(mb, random.Random(R.random()), a, b, .045 - .007 * i, .038 - .007 * i, wob=0, seg=3)
    lashing(mb, R, (-.12, .08, 1.40), .05, .10)
    lathe(mb, (.75, -.05, .05), [(.05, 0), (.34, .03), (.46, .12), (.50, .17), (.45, .17), (.30, .09), (.04, .06)],
          STRAW[2], (.86, .64, .34), seg=(30, 16, 9))
    board(mb, R, (-1.55, -.15, .14), (.62, .62, .16))
    lathe(mb, (-1.55, -.15, .22), [(.26, 0), (.27, .10), (.22, .12), (.05, .12)], PLASTER, CHALK, seg=(20, 12, 7))
    lathe(mb, (-1.55, -.15, .345), [(.22, 0), (.20, .10), (.10, .14), (.03, .13)], PLASTER, WHITE, seg=(20, 12, 7))
    wood(mb, R, (-1.43, -.15, .46), (-1.43, -.15, .62), .022)
    base_grass(mb, R, 1.35, .55, 14)


def millstone_remains(mb, R):
    """Ruota di carro spezzata contro due macine (tavola 122)."""
    def disc(c, rad, th, tilt):
        first = len(mb.v)
        lathe(mb, (0, 0, -th / 2), [(.09, 0), (rad * .93, 0), (rad, th * .22), (rad, th * .78), (rad * .93, th),
                                    (.09, th), (.09, 0)], PLASTER, CHALK, seg=(32, 18, 10))
        M = Matrix.Translation(Vector(c)) @ tilt
        for i in range(first, len(mb.v)):
            mb.v[i] = M @ mb.v[i]
    disc((.75, .15, .55), .62, .24, Matrix.Rotation(1.30, 4, 'X'))
    disc((1.15, -.55, .14), .55, .22, Matrix.Rotation(.08, 4, 'Y'))
    hub, rad = Vector((-.55, 0, .80)), .86
    ring = [hub + Vector((rad * math.cos(a), .10 * math.sin(a), rad * math.sin(a))) for a in
            (2 * math.pi * i / 16 for i in range(17))]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        if i not in (2, 3):
            wood(mb, R, a, b, .075, .075, wob=.05)
    for i in range(0, 16, 2):
        wood(mb, R, hub, ring[i] if i != 2 else hub.lerp(ring[i], .6), .038, .032)
    wood(mb, R, hub + Vector((0, -.16, 0)), hub + Vector((0, .16, 0)), .15, .15)
    rubble(mb, R, 14, (-1.7, 1.8, -1.0, .8), .14, .36)
    base_grass(mb, R, 1.6, .9, 20, (.2, .5))


def balanced_rock(mb, R):
    """Masso in bilico su un piede stretto, a strati (tavola 118)."""
    z = -.3
    for w, h, t in ((3.0, .9, WARM), (2.2, .6, CHALK), (1.5, .5, WARM), (1.05, .55, (.86, .62, .44))):
        rock(mb, random.Random(R.random()), (R.uniform(-.06, .06), 0, z + h / 2), (w, w * .85, h * 1.15), t, sq=3.6,
             chips=8, rough=.08, ground=0.0, n=(14, 7, 3), period=1.3)
        z += h * .92
    rock(mb, random.Random(R.random()), (.12, 0, z + 1.0), (2.9, 2.3, 2.15), CHALK, sq=2.7, chips=12, rough=.10,
         ground=0.0, n=(20, 9, 4), period=1.7, rot=Matrix.Rotation(.12, 4, 'Y'))
    rubble(mb, R, 10, (-2.2, 2.2, -1.9, 1.9), .2, .55)
    base_grass(mb, R, 1.8, 1.55, 24, (.3, .65))


def layered_pillar(mb, R):
    """Guglia di arenaria a strati (tavola 118), piu' bassa della guglia lontana: una meta vicina."""
    z = -.35
    for k in range(12):
        t = k / 11
        h = R.uniform(.55, 1.05)
        w = 4.8 * (1 - .55 * t) * (1.0 if k % 3 else 1.14) * R.uniform(.86, 1.08)
        for x0, f in ((0.0, 1.0),) if k % 4 else ((-.18, 1.0), (.55 * (1 - t), .62)):
            rock(mb, random.Random(R.random()), (x0 * w + .5 * t * t + R.uniform(-.1, .1), R.uniform(-.1, .1), z + h / 2),
                 (w * f, w * f * .72, h * 1.12), (WARM, CHALK, (.90, .66, .46))[k % 3], sq=4.6, chips=7, rough=.08,
                 ground=0.0, n=(12, 6, 2), period=1.1, rot=Matrix.Rotation(R.uniform(-.25, .25), 4, 'Z'))
        z += h * .93
    for x, y, s in ((-2.1, .3, 1.5), (2.0, -.5, 1.1), (1.5, 1.0, .9)):
        rock(mb, random.Random(R.random()), (x, y, s * .35), (s * 1.4, s, s), WARM, sq=4.0, chips=9, ground=0.0,
             n=(12, 6, 3))
    rubble(mb, R, 16, (-3.0, 3.0, -2.0, 2.0), .2, .6)
    base_grass(mb, R, 2.6, 1.8, 30, (.3, .7))


def box(w, d, h):
    return [((-w / 2, -d / 2, 0), (w / 2, d / 2, h))]


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "bell_post": (bell_post, [((-.68, -.14, 0), (-.37, .14, 2.7))], 191),
    "ribbon_pole": (ribbon_pole, box(.2, .2, 2.8), 193),
    "offering_shrine": (offering_shrine, box(1.25, .86, .85), 197),
    "offering_ring": (offering_ring, box(.6, .6, .65), 199),
    "lantern_shrine": (lantern_shrine, box(.6, .6, 1.7), 211),
    "brazier_great": (brazier_great, box(1.5, 1.5, 1.05), 223),
    "torch_post": (torch_post, box(.3, .3, 2.0), 227),
    "cloth_tent": (cloth_tent, [((x - .1, y - .1, 0), (x + .1, y + .1, 2.1)) for x in (-1.6, 1.6) for y in (-1.1, 1.1)],
                   229),
    "rug_rail": (rug_rail, box(2.0, .3, 1.15), 233),
    "net_rack": (net_rack, box(2.1, .2, 1.9), 239),
    "onion_rack": (onion_rack, box(1.8, .3, 1.95), 241),
    "cauldron_tripod": (cauldron_tripod, box(.9, .9, 1.0), 251),
    "tool_rest": (tool_rest, [((-1.9, -.5, 0), (.3, .25, .9)), ((.3, -.55, 0), (1.25, .45, .2))], 257),
    "millstone_remains": (millstone_remains, [((-1.45, -.2, 0), (.35, .2, 1.65)), ((.1, -.95, 0), (1.7, .4, .6))], 263),
    "balanced_rock": (balanced_rock, box(2.4, 2.0, 4.0), 269),
    "layered_pillar": (layered_pillar, box(3.0, 2.3, 8.0), 271),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "props_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
