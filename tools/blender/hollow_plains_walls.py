"""Moduli di recinzione delle Hollow Plains (tavola di dettaglio approvata "5 - muri"), in Blender, zero crediti (D-055):
muro intonacato rotto col graticcio a vista, parete di assi, siepe di vimini, portone ad arco fra pilastri (un'anta
aperta), muro con finestra e panno rosso, tettoia di paglia a parete, steccato a punte con cancello, scala di pietra.
Uso: python hollow_plains_walls.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/walls_<nome>/walls_<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py, roadside.py e gate.py (lette, non modificate), atlante di hp_house_kit: nessuna
texture nuova. Moduli lunghi 3 m lungo X, Z in alto, -Y davanti, origine a terra al centro. Misure in walls_stats.json."""
import bpy, bmesh, os, sys, math, random, json
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
_gate = open(f"{HERE}/hollow_plains_gate.py", encoding="utf-8").read()
exec(compile(_gate[:_gate.index("\n# ---------- 1. porta")], "hollow_plains_gate.py", "exec"), globals())
exec(compile(_gate[_gate.index("def tube("):_gate.index("def branch(")], "hollow_plains_gate.py", "exec"), globals())

CREAM = (1.0, .90, .72)                      # intonaco caldo
MUD = (.82, .56, .32)                        # terra cruda sotto l'intonaco
WOOD = (1.0, .92, .80)
OAK = (.80, .66, .50)
IRONT = (.45, .40, .38)
WARMSTONE = ((1.0, .90, .72), (.96, .83, .60), (.90, .76, .56), (1.0, .95, .80))


BN = [(4, 3, 1)]                             # suddivisione dei conci (scala e portone: piu' rada, sotto 20k triangoli)


def block(mb, R, c, size, yaw=0.0, tint=None, rot=None):
    """Come il concio di gate.py, con la suddivisione regolabile."""
    k = 1.16 if LOD == 2 else 1.0
    rock(mb, random.Random(R.random()), c, tuple(s * k for s in size), tint or R.choice(ASHLAR), sq=7.0, chips=4,
         rough=.05, n=BN[-1], period=.8, ground=0.0, rot=rot or Matrix.Rotation(yaw, 4, 'Z'))


def dress(mb, R, x0, x1, ys=(-.32, .30), n=6, peb=8):
    """Erba secca e sassi ai piedi, sui due lati."""
    for y in ys:
        for i in range(n):
            x = x0 + (i + R.uniform(.1, .9)) * (x1 - x0) / n
            tuft(mb, R, x, y + R.uniform(-.07, .07), count=(13, 6, 3), h=(.08, .30))
        pebbles(mb, R, peb // 2, (x0, x1, y - .1, y + .1))


def footing(mb, R, x0, x1, depth, h, y=0.0, lo=.14, hi=.20):
    """Zoccolo di pietre squadrate."""
    core(mb, R, ((x0 + x1) / 2, y, h / 2 - .05), (x1 - x0 - .06, depth - .08, h))
    for z, ch in courses(R, -.05, h, lo, hi):
        x = x0
        while x < x1 - .02:
            w = R.uniform(.26, .50)
            w = x1 - x if x1 - x - w < .2 else w
            block(mb, R, (x + w / 2, y + R.uniform(-.015, .015), z + ch / 2), (w, depth, ch * 1.05),
                  yaw=R.uniform(-.02, .02), tint=R.choice(WARMSTONE))
            x += w


def slab_xz(mb, R, pts, y0, y1, tint, edge=None, region=None):
    """Lastra estrusa da un profilo (x, z) antiorario visto da -Y: facce piane, spessore y0..y1."""
    region = region or PLASTER
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in pts]])
    n = len(pts)
    sd = R.uniform(0, 30)

    def col(x, z, t):
        k = (1 + .10 * n3((x, z, sd), 1.7, 3) + .06 * n3((x, z, sd), 5.0, 4)) * lerp(.74, 1, min(1, max(0, z / .7)))
        return tuple(min(1, c * k) for c in t)

    for y, front in ((y0, True), (y1, False)):
        vs = [Vector((x, y, z)) for x, z in pts]
        fs = []
        for tri in tris:
            a, b, c = (vs[i] for i in tri)
            ny = (b - a).cross(c - a).y
            fs.append(tuple(tri) if (ny < 0) == front else tuple(tri)[::-1])
        us = [uv(region, tri_wave(x / 2.6 + .2), tri_wave(z / 2.4 + (.1 if front else .6))) for x, z in pts]
        mb.add(vs, fs, us, [col(x, z, tint) for x, z in pts], smooth=False)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    for i in range(n):
        (xa, za), (xb, zb) = pts[i], pts[(i + 1) % n]
        q = [Vector((xa, y0, za)), Vector((xa, y1, za)), Vector((xb, y1, zb)), Vector((xb, y0, zb))]
        out = Vector((zb - za, 0, xa - xb)) * (1 if area > 0 else -1)
        if (q[1] - q[0]).cross(q[3] - q[0]).dot(out) < 0:
            q = q[::-1]
        mb.add(q, [(0, 1, 2, 3)], [uv(region, .1, .1), uv(region, .25, .1), uv(region, .25, .4), uv(region, .1, .4)],
               [col(v.x, v.z, edge or tint) for v in q], smooth=False)


def iron(mb, R, a, b, r=.022):
    s = len(mb.v)
    log(mb, random.Random(R.random()), a, b, r, r, wob=0, seg=1)
    shade(mb, s, IRONT)


def stud(mb, R, x, y, z, r=.028):
    """Testa di chiodo verso -Y (o +Y se y > 0)."""
    if LOD < 2:
        s = 1 if y > 0 else -1
        iron(mb, R, (x, y, z), (x, y + s * .025, z), r)


def beam(mb, R, c, size, tint=WOOD, rot=None, long=0):
    s = len(mb.v)
    plank(mb, random.Random(R.random()), c, size, rot, long=long, bev=.018)
    shade(mb, s, tint)


def brace(mb, R, a, b, width, thick, tint=OAK):
    """Asse inclinata nel piano XZ da a = (x, y, z) a b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    beam(mb, R, (a + b) / 2, (d.length, thick, width), tint, Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y'))


# ---------- 1. muro intonacato rotto, graticcio a vista
def plaster_broken(mb, R):
    footing(mb, R, -1.5, 1.5, .46, .30)
    # intonaco intero a sinistra, con lo strappo diagonale
    left = [(-1.45, .28), (.72, .28), (.66, .52), (.42, .60), (.50, .82), (.20, .96), (.16, 1.22), (-.05, 1.30),
            (.10, 1.62), (.30, 1.78), (.24, 2.02), (.46, 2.20), (-.30, 2.26), (-.62, 2.16), (-1.0, 2.28), (-1.45, 2.22)]
    slab_xz(mb, R, left, -.17, .17, CREAM, edge=MUD)
    # crepe nell'intonaco
    for path in (((-1.05, 2.22), (-.92, 1.98), (-.98, 1.80), (-.84, 1.58)), ((.16, 1.22), (-.14, 1.08), (-.24, .86)),
                 ((-1.45, 1.22), (-1.20, 1.12), (-1.10, .94))):
        for (xa, za), (xb, zb) in zip(path, path[1:]):
            for y in (-.172, .172):
                beam(mb, R, ((xa + xb) / 2, y, (za + zb) / 2), (math.hypot(xb - xa, zb - za), .008, .012),
                     (.70, .48, .30), Matrix.Rotation(-math.atan2(zb - za, xb - xa), 4, 'Y'))
    # fango del riempimento in basso a destra
    low = [(.55, .28), (1.45, .28), (1.45, .52), (1.20, .60), (1.02, .82), (.82, .70), (.62, .92), (.30, .98),
           (.40, .62)]
    slab_xz(mb, R, low, -.12, .12, MUD)
    # graticcio: montanti, listelli, cannicciata dietro
    r = random.Random(R.random())
    for i, x in enumerate((.36, .68, 1.00, 1.32)):
        log(mb, r, (x, -.04, .35), (x + r.uniform(-.03, .03), -.04, (2.28, 2.20, 2.34, 2.12)[i]), .045, .038, wob=.14)
    for i, z in enumerate((.95, 1.22, 1.50, 1.78, 2.04)):
        x1 = (1.44, 1.50, 1.40, 1.48, 1.42)[i]
        beam(mb, R, ((.02 + x1) / 2, -.09, z + r.uniform(-.02, .02)), (x1 - .02, .045, .065), OAK,
             Matrix.Rotation(r.uniform(-.015, .015), 4, 'Y'))
    for k in range((17, 9, 4)[LOD]):
        z = .50 + k * (1.50 / (17, 9, 4)[LOD])
        pts = [Vector((x, .03 + .035 * (-1) ** (j + k), z + r.uniform(-.012, .012)))
               for j, x in enumerate((.10, .36, .68, 1.00, 1.32, 1.42))]
        tube(mb, R, pts, [(.026, .032, .06)[LOD]] * len(pts), (.66, .50, .34))
    # trave di testa, storta, e cavicchi
    log(mb, r, (-1.48, 0, 2.31), (1.46, -.01, 2.40), .085, .075, wob=.05)
    for x, z in ((-.72, 2.05), (-.55, 2.05)):
        iron(mb, R, (x, -.19, z), (x, -.27, z), .018)
    # mattoni e pietre scoperti sul bordo, macerie
    for x, z in ((-1.34, 2.05), (-1.30, 1.88), (-1.36, .48), (-1.12, .44), (.20, .46), (.44, .42)):
        block(mb, R, (x, -.15, z), (.24, .09, .15), tint=(.90, .60, .38), yaw=R.uniform(-.06, .06))
    for x, y, s in ((1.18, -.40, .34), (.82, -.46, .24), (1.40, -.30, .20), (.55, -.38, .15), (1.25, .36, .28),
                    (-.20, -.36, .12)):
        rock(mb, random.Random(R.random()), (x, y, s * .2), (s * 1.3, s, s * .62), R.choice(WARMSTONE), sq=5,
             chips=5, n=(5, 3, 2), ground=0.0, rot=Matrix.Rotation(R.uniform(-3, 3), 4, 'Z'))
    dress(mb, R, -1.4, 1.4)


# ---------- 2. parete di assi
def planks_wall(mb, R):
    footing(mb, R, -1.5, 1.5, .34, .24, lo=.20, hi=.26)
    for s in (-1, 1):
        beam(mb, R, (s * 1.36, 0, 1.25), (.22, .24, 2.20), OAK, long=2)
    x = -1.25
    while x < 1.24:
        w = R.uniform(.19, .29)
        w = 1.25 - x if 1.25 - x - w < .14 else w
        top = R.uniform(2.17, 2.23)
        beam(mb, R, (x + w / 2, R.uniform(-.008, .008), (.22 + top) / 2), (w - .012, .09, top - .22),
             tuple(c * R.uniform(.86, 1.02) for c in WOOD), Matrix.Rotation(R.uniform(-.006, .006), 4, 'Y'), long=2)
        x += w
    beam(mb, R, (0, 0, 2.36), (3.0, .32, .18), WOOD, Matrix.Rotation(.008, 4, 'Y'))
    for side in (-1, 1):
        for z in (.62, 1.72):
            beam(mb, R, (0, side * .085, z), (2.52, .07, .17), (.92, .78, .60))
            for x in (-1.36, -1.12, 1.12, 1.36):
                stud(mb, R, x, side * (.12 if abs(x) < 1.25 else .125), z)
    for x in (-1.36, 1.36):
        stud(mb, R, x, -.16, 2.36, .035)
    dress(mb, R, -1.4, 1.4, n=7)


# ---------- 3. siepe di vimini intrecciati
def wattle(mb, R):
    r = random.Random(R.random())
    xs = (-1.38, -.92, -.46, 0.0, .46, .92, 1.38)
    hs = (1.45, 1.05, 1.15, 1.20, 1.55, 1.30, 1.75)
    for i, (x, h) in enumerate(zip(xs, hs)):
        big = i in (0, 4, 6)
        top = Vector((x + r.uniform(-.05, .05), r.uniform(-.02, .02), h))
        rad = .065 if big else .042
        log(mb, r, (x, 0, -.2), top, rad, rad * .85, wob=.16)
        if big:                                                       # forcella
            for s in (-1, 1):
                log(mb, r, top - Vector((0, 0, .06)), top + Vector((s * .11, 0, .20 + .03 * s)), rad * .7, rad * .4,
                    wob=.1)
    rows = (13, 9, 5)[LOD]
    for k in range(rows):
        t = k / (rows - 1)
        for strand in range(2 if LOD == 0 else 1):
            z = .16 + .84 * t + strand * .033
            pts = []
            knots = [-1.49] + list(xs) + [1.49]
            for j, x in enumerate(knots):
                side = (-1) ** (j + k)
                edge = j in (0, len(knots) - 1)
                slope = .10 * t * (x + 1.5) / 3 * 2                    # la siepe sale verso destra
                pts.append(Vector((x, (0 if edge else side * r.uniform(.055, .075)), z + slope + r.uniform(-.03, .03))))
                if j < len(knots) - 1 and LOD == 0:
                    nx = knots[j + 1]
                    pts.append(Vector(((x + nx) / 2, r.uniform(-.012, .012),
                                       z + .10 * t * ((x + nx) / 2 + 1.5) / 3 * 2 + r.uniform(-.025, .025))))
            rad = (.020, .032, .055)[LOD]
            tube(mb, R, pts, [rad * r.uniform(.85, 1.15) for _ in pts],
                 r.choice(((.80, .62, .42), (.66, .48, .32), (.92, .74, .50))))
    dress(mb, R, -1.4, 1.4, ys=(-.20, .20), n=8, peb=10)


# ---------- 4. portone ad arco fra pilastri, anta destra aperta verso dentro
PX, PW, PH = 1.27, .46, 2.55                  # asse, lato e altezza dei pilastri
HINGE = PX - PW / 2 - .01
OPEN = math.radians(100)


def leaf_top(u):
    """Quota della cima dell'anta, u = distanza dal cardine / larghezza."""
    return 2.02 + .40 * math.sin(u * math.pi / 2)


def leaf(mb, R, side, ang):
    """Anta di assi con sommita' ad arco, incernierata a x = side * HINGE; ang = apertura verso +Y."""
    w = HINGE - .005
    d = Vector((-side * math.cos(ang), math.sin(ang), 0))
    rot = Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
    b, f0 = len(mb.v), len(mb.f)
    n = 6
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        x0, x1 = u0 * w + .004, u1 * w - .004
        slab_xz(mb, R, [(x0, .09), (x1, .09), (x1, leaf_top(u1)), (x0, leaf_top(u0))], -.035, .035,
                tuple(c * R.uniform(.80, 1.0) for c in OAK), region=WOODS[R.randrange(len(WOODS))])
    for z in (.36, 1.55):
        for y in (-.055, .055):
            beam(mb, R, (w / 2, y, z), (w - .04, .04, .13), WOOD)
            for x in (.10, .35, .65, .93):
                stud(mb, R, x * w, y * 1.45, z, .022)
        iron(mb, R, (0, -.085, z), (w * .55, -.085, z), .020)
    for y in (-.055, .055):
        brace(mb, R, (.08, y, .42), (w - .08, y, 1.49), .12, .038, WOOD)
    if LOD < 2:                                                       # anello
        ring = [Vector((w - .14 + .065 * math.cos(a * .785), -.095, 1.10 + .065 * math.sin(a * .785))) for a in range(9)]
        for p, q in zip(ring, ring[1:]):
            iron(mb, R, p, q, .013)
    # dal sistema dell'anta (x dal cardine verso il centro, -y davanti a porta chiusa) a quello del modulo
    side_v = Vector((-d.y, d.x, 0)) * (1 if side < 0 else -1)
    for i in range(b, len(mb.v)):
        v = mb.v[i]
        mb.v[i] = Vector((side * HINGE, 0, v.z)) + d * v.x + side_v * v.y
    if side > 0:                                                      # la trasformazione specchia: rigira le facce
        for k in range(f0, len(mb.f)):
            mb.f[k] = mb.f[k][::-1]
            mb.uv[k] = mb.uv[k][::-1]


def gate_arch(mb, R):
    BN.append((3, 3, 1))
    for s in (-1, 1):
        square_pillar(mb, R, s * PX, PW, -.08, PH)
        block(mb, R, (s * PX, 0, PH + .08), (PW + .0, PW + .08, .18), tint=WARMSTONE[3])
        block(mb, R, (s * PX, 0, .12), (PW + .0, PW + .10, .30), tint=WARMSTONE[2])
    r = random.Random(R.random())
    n = (8, 6, 3)[LOD]
    pts = [Vector((-HINGE - .06 + (2 * HINGE + .12) * i / n, 0, 2.18 + .42 * math.sin(math.pi * i / n)))
           for i in range(n + 1)]
    tube(mb, R, pts, [.11] * len(pts), (.86, .68, .46))
    leaf(mb, R, -1, 0.0)
    leaf(mb, R, 1, OPEN)
    for s in (-1, 1):                                                 # bandelle sui pilastri
        for z in (.36, 1.55):
            iron(mb, R, (s * (HINGE + .03), -.05, z - .09), (s * (HINGE + .03), -.05, z + .09), .028)
    for x, w, y in ((-.55, .80, -.30), (.42, .95, -.33), (.0, .60, .30)):          # soglia bassa
        rock(mb, random.Random(R.random()), (x, y, -.005), (w, .34, .08), R.choice(WARMSTONE), sq=6, chips=5,
             n=(5, 3, 2), rot=Matrix.Rotation(R.uniform(-.1, .1), 4, 'Z'))
    for s in (-1, 1):
        for y in (-.32, .32):
            for k in range(2):
                tuft(mb, R, s * (PX - .12 + .22 * k), y, h=(.10, .30))
    BN.pop()


# ---------- 5. muro con finestra, scuro aperto e panno rosso
def window_wall(mb, R):
    footing(mb, R, -1.5, 1.5, .48, .34)
    wx0, wx1, wz0, wz1 = -.42, .48, 1.02, 1.92
    slab_xz(mb, R, [(-1.45, .32), (1.45, .32), (1.45, wz0), (-1.45, wz0)], -.17, .17, CREAM)
    slab_xz(mb, R, [(-1.45, wz0), (wx0, wz0), (wx0, wz1), (-1.45, wz1)], -.17, .17, CREAM)
    slab_xz(mb, R, [(wx1, wz0), (1.45, wz0), (1.45, wz1), (wx1, wz1)], -.17, .17, CREAM)
    top = [(-1.45, wz1), (1.45, wz1), (1.45, 2.26), (1.30, 2.42), (.95, 2.46), (.62, 2.58), (.05, 2.54),
           (-.45, 2.60), (-.98, 2.48), (-1.30, 2.46), (-1.45, 2.28)]
    slab_xz(mb, R, top, -.17, .17, CREAM, edge=MUD)
    # pietre scoperte dove l'intonaco e' caduto e sugli spigoli
    for x, z, w in ((-1.30, 2.24, .30), (-1.20, 2.08, .34), (-1.34, 1.93, .22), (1.30, .50, .30), (1.18, .66, .24),
                    (-1.32, .48, .28), (1.34, 2.14, .22)):
        for y in (-.155, .155):
            block(mb, R, (x, y, z), (w, .09, .15), tint=R.choice(((.90, .64, .40), (.96, .78, .54))))
    # vano scuro dietro il panno
    slab_xz(mb, R, [(wx0, wz0), (wx1, wz0), (wx1, wz1), (wx0, wz1)], -.015, .015, (.20, .13, .12))
    beam(mb, R, (.04, -.03, 2.00), (1.20, .42, .17), WOOD, Matrix.Rotation(.012, 4, 'Y'))       # architrave
    beam(mb, R, (.05, -.07, .95), (1.14, .46, .15), WOOD)                                       # davanzale
    for x in (wx0 + .03, wx1 - .03):
        beam(mb, R, (x, -.10, (wz0 + wz1) / 2), (.07, .16, wz1 - wz0), OAK, long=2)
    cloth(mb, R, (wx0 + .08, -.12, 1.90), (wx1 - .06, -.12, 1.88), .80, (.80, .22, .13), flap=-.03, ragged=.22)
    iron(mb, R, (wx0 + .02, -.15, 1.90), (wx1 - .02, -.15, 1.89), .014)
    # scuro spalancato contro il muro, a sinistra
    for i in range(3):
        beam(mb, R, (wx0 - .42 + i * .14, -.215, 1.46), (.132, .045, .90),
             tuple(c * R.uniform(.85, 1.0) for c in OAK), long=2)
    for z in (1.16, 1.76):
        beam(mb, R, (wx0 - .28, -.25, z), (.44, .03, .09), WOOD)
        iron(mb, R, (wx0 - .34, -.27, z), (wx0 + .02, -.27, z), .015)
    # ferri a destra
    for z in (1.78, 1.55):
        iron(mb, R, (.98, -.17, z), (.98, -.27, z), .02)
    iron(mb, R, (.98, -.27, 1.80), (.98, -.27, 1.52), .018)
    iron(mb, R, (.80, -.17, 1.32), (.80, -.22, 1.32), .022)
    dress(mb, R, -1.4, 1.4)


# ---------- 6. tettoia di paglia a parete (dorso a +Y, aperta davanti)
EAVE_F, EAVE_B, YF, YB = 1.98, 2.62, -.78, .52


def roof_pt(x, t, lift=0.0):
    """t = 0 gronda davanti, 1 colmo dietro."""
    return Vector((x, lerp(YF, YB, t), lerp(EAVE_F, EAVE_B, t) + lift + .07 * math.sin(math.pi * t)))


def thatch_roof(mb, R):
    nx, ny = ((24, 10), (12, 6), (6, 3))[LOD]
    sd = R.uniform(0, 30)
    for lift, tint, flip in ((.16, (1.0, .86, .50), False), (.02, (.52, .40, .24), True)):
        vs, us, cs = [], [], []
        for j in range(ny + 1):
            t = j / ny
            for i in range(nx + 1):
                x = -1.5 + 3 * i / nx
                bump = .035 * n3((x, t, sd), 3.3, 2) if not flip else 0
                vs.append(roof_pt(x, t, lift + bump))
                us.append(uv(THATCH, tri_wave(x / 1.5), t * .95))
                k = 1 + .18 * n3((x * 3, t, sd), 2.0, 5)
                cs.append(tuple(min(1, c * k) for c in tint))
        fs = []
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i
                f = (a, a + 1, a + nx + 2, a + nx + 1)
                fs.append(f[::-1] if flip else f)
        mb.add(vs, fs, us, cs)
    # bordi spessi: gronda, colmo e fianchi
    def band(pa, pb, outward):
        for i in range(len(pa) - 1):
            q = [pa[i], pa[i + 1], pb[i + 1], pb[i]]
            if (q[1] - q[0]).cross(q[3] - q[0]).dot(outward) < 0:
                q = q[::-1]
            mb.add(q, [(0, 1, 2, 3)], [uv(THATCH, .1, .1), uv(THATCH, .3, .1), uv(THATCH, .3, .3),
                                       uv(THATCH, .1, .3)], [(.82, .66, .36)] * 4, smooth=False)
    xs = [-1.5 + 3 * i / nx for i in range(nx + 1)]
    ts = [j / ny for j in range(ny + 1)]
    for t, out in ((0, Vector((0, -1, 0))), (1, Vector((0, 1, 0)))):
        band([roof_pt(x, t, .02) for x in xs], [roof_pt(x, t, .16) for x in xs], out)
    for x in (-1.5, 1.5):
        band([roof_pt(x, t, .02) for t in ts], [roof_pt(x, t, .16) for t in ts], Vector((x, 0, 0)))

    # paglie: frangia in gronda, ciuffi sui fianchi e file sulla falda
    def straw(p, d, length, width, k):
        s = d.cross(Vector((0, 0, 1)))
        s = (s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))) * width
        rg = STRAW[R.randrange(4)]
        mb.add([p - s, p + s, p + d * length], [(0, 1, 2)], [uv(rg, 0, .3), uv(rg, 1, .3), uv(rg, .5, 1)],
               [(.9 * k, .82 * k, .55 * k)] * 3, mat=1, smooth=False)

    wide = (.012, .025, .05)[LOD]
    for t, count, ln, lift in ((0.0, (420, 130, 40), .17, .09), (.30, (130, 40, 0), .20, .17),
                               (.62, (130, 40, 0), .20, .17)):
        for i in range(count[LOD]):
            x = R.uniform(-1.48, 1.48)
            p = roof_pt(x, t + R.uniform(0, .05), lift + R.uniform(-.06, .05))
            d = (roof_pt(x, 0) - roof_pt(x, .3)).normalized() + Vector((R.uniform(-.25, .25), 0, R.uniform(-.1, .12)))
            straw(p, d.normalized(), R.uniform(.6, 1.3) * ln, wide, R.uniform(.8, 1.12))
    for i in range((70, 24, 8)[LOD]):
        x = R.choice((-1.5, 1.5))
        p = roof_pt(x, R.random(), R.uniform(.03, .15))
        straw(p, Vector((math.copysign(1, x), R.uniform(-.6, .2), R.uniform(-.5, .2))).normalized(),
              R.uniform(.05, .13), wide, R.uniform(.8, 1.1))


def thatch_lean(mb, R):
    r = random.Random(R.random())
    for x in (-1.32, 0.0, 1.32):
        beam(mb, R, (x, .38, 1.22), (.14, .14, 2.50), OAK, long=2)
        # puntone inclinato (falsa capriata) e saetta verso il fronte
        log(mb, r, (x, .50, 2.55), (x, -.82, 1.90), .065, .058, wob=.06)
        log(mb, r, (x, .34, 1.35), (x, -.40, 2.05), .055, .05, wob=.08)
        iron(mb, R, (x, .30, 1.72), (x, .18, 1.72), .035)
    for y, z in ((.38, 2.40), (-.50, 1.98)):
        log(mb, r, (-1.45, y, z), (1.45, y, z + .01), .08, .075, wob=.05)
    thatch_roof(mb, R)
    for t, lift in ((.55, .20), (.97, .19)):                          # pertiche che tengono la paglia
        log(mb, r, roof_pt(-1.45, t, lift), roof_pt(1.45, t, lift), .032, .028, wob=.14)
    # parete di dorso: longherina a terra, traversa, tavole basse
    beam(mb, R, (0, .40, .09), (2.96, .20, .18), OAK)
    beam(mb, R, (0, .38, 1.10), (2.80, .12, .14), WOOD)
    x = -1.25
    while x < 1.24:
        w = R.uniform(.20, .28)
        w = 1.25 - x if 1.25 - x - w < .14 else w
        beam(mb, R, (x + w / 2, .45, .62), (w - .012, .05, .98),
             tuple(c * R.uniform(.7, .9) for c in OAK), long=2)
        x += w
    for s in (-1, 1):
        brace(mb, R, (s * 1.26, .38, .20), (s * .70, .38, 1.06), .09, .08)
    dress(mb, R, -1.45, 1.45, ys=(.30,), n=7, peb=8)


# ---------- 7. steccato a punte con cancello
def stake(mb, R, x, y, h, rad, tint):
    """Palo spaccato a sezione poligonale con la punta."""
    n = (7, 5, 4)[LOD]
    reg = WOODS[R.randrange(len(WOODS))]
    a0 = R.uniform(0, 6.28)
    lean = R.uniform(-.015, .015)
    rings = ((-.12, 1.0), (h - .20, .94), (h, .04))
    u0 = R.uniform(0, .1)
    for i in range(n):
        q, us = [], []
        for (z, k), j in ((rings[0], 0), (rings[0], 1), (rings[1], 1), (rings[1], 0)):
            a = a0 + (i + j) * 6.283 / n
            q.append(Vector((x + lean * z / h + rad * k * math.cos(a), y + rad * k * math.sin(a), z)))
            us.append(uv(reg, u0 + (z + .12) / 2.3, .15 + .7 * j))
        k = .82 + .25 * max(0, math.cos(a0 + (i + .5) * 6.283 / n + 2.2))
        mb.add(q, [(0, 1, 2, 3)], us, [tuple(min(1, c * k) for c in tint)] * 4, smooth=False)
        tip = Vector((x + lean, y, h))
        a, b = q[3], q[2]
        mb.add([a, b, tip], [(0, 1, 2)], [uv(reg, .3, .2), uv(reg, .3, .8), uv(reg, .6, .5)],
               [tuple(min(1, c * k * 1.18) for c in tint)] * 3, smooth=False)


def palisade_gate(mb, R):
    def run(x0, x1):
        n = max(1, round((x1 - x0) / .15))
        step = (x1 - x0) / n
        for i in range(n):
            stake(mb, R, x0 + (i + .5) * step, R.uniform(-.012, .012), R.uniform(1.72, 1.95), step * .55,
                  tuple(c * R.uniform(.82, 1.0) for c in WOOD))
        for z in (.45, 1.35):
            beam(mb, R, ((x0 + x1) / 2, .09, z), (x1 - x0, .06, .12), OAK)

    run(-1.5, -.97)
    run(.97, 1.5)
    for x in (-.89, .89):
        beam(mb, R, (x, 0, 1.01), (.17, .19, 2.18), OAK, long=2)
        beam(mb, R, (x, 0, 2.13), (.22, .24, .08), WOOD)
    for s in (-1, 1):                                                 # due ante chiuse
        n = 5
        for i in range(n):
            x = s * (.012 + (i + .5) * .158)
            stake(mb, R, x, 0, 1.70 + .14 * (1 - i / n) + R.uniform(-.03, .03), .085,
                  tuple(c * R.uniform(.80, 1.0) for c in WOOD))
        for z in (.34, 1.42):
            beam(mb, R, (s * .41, -.09, z), (.78, .05, .12), OAK)
            iron(mb, R, (s * .82, -.125, z), (s * .42, -.125, z), .022)
            iron(mb, R, (s * .83, -.11, z - .09), (s * .83, -.11, z + .09), .03)
            for x in (.10, .40, .72):
                stud(mb, R, s * x, -.12, z, .022)
        brace(mb, R, (s * .76, -.095, .40), (s * .07, -.095, 1.36), .10, .04)
    if LOD < 2:
        ring = [Vector((-.10 + .065 * math.cos(a * .785), -.135, .95 + .065 * math.sin(a * .785))) for a in range(9)]
        for p, q in zip(ring, ring[1:]):
            iron(mb, R, p, q, .013)
    iron(mb, R, (-.20, -.11, 1.04), (.16, -.11, 1.04), .022)
    for x in (-1.35, -.95, .95, 1.35):
        block(mb, R, (x, -.13, .03), (.28, .20, .14), tint=R.choice(WARMSTONE))
    dress(mb, R, -1.45, 1.45, ys=(-.24, .24), n=8, peb=10)


# ---------- 8. scala di pietra di un piano basso: sale da +X verso -X, pianerottolo in cima
SW, RISE, TREAD, STEPS = 1.50, .22, .36, 7
TOP = RISE * STEPS                     # 1,54
XL = 1.5 - TREAD * (STEPS - 1)         # inizio del pianerottolo


def ramp_z(x):
    return TOP * min(1, max(0, (1.5 - x) / (1.5 - XL)))


def stair(mb, R):
    BN.append((3, 2, 1))
    inner = SW / 2 - .22
    for i in range(STEPS):                                            # pedate di lastre e riempimento
        x1 = 1.5 - i * TREAD
        x0 = x1 - TREAD if i < STEPS - 1 else -1.5
        z = (i + 1) * RISE
        core(mb, R, ((x0 + x1) / 2 - .02, 0, (z - .12) / 2), (x1 - x0 - .03, 2 * inner, z - .10))
        xs = [x0, x1] if i < STEPS - 1 else [x0, x0 + (x1 - x0) / 2, x1]
        for a, b in zip(xs, xs[1:]):
            y = -inner
            while y < inner - .02:
                w = R.uniform(.36, .60)
                w = inner - y if inner - y - w < .28 else w
                block(mb, R, ((a + b) / 2 + .02, y + w / 2, z - .075), (b - a + .03, w, .15),
                      yaw=R.uniform(-.015, .015), tint=R.choice(WARMSTONE))
                y += w
        if i and i < STEPS - 1:                                       # alzata sotto la pedata
            y = -inner
            while y < inner - .02:
                w = R.uniform(.30, .55)
                w = inner - y if inner - y - w < .25 else w
                block(mb, R, (x1 - .09, y + w / 2, z - RISE / 2 - .10), (.14, w, RISE * .9), tint=R.choice(WARMSTONE))
                y += w
    # fianchi: muro a corsi che segue la pendenza
    for s in (-1, 1):
        y = s * (SW / 2 - .11)
        for z, h in courses(R, -.05, TOP + .02, .22, .28):
            x = -1.5
            end = min(1.46, 1.5 - (z + h * .55) / TOP * (1.5 - XL) + .08)
            while x < end - .12:
                w = R.uniform(.30, .56)
                w = end - x if end - x - w < .24 else w
                block(mb, R, (x + w / 2, y, z + h / 2), (w, .20, h * 1.04), tint=R.choice(WARMSTONE))
                x += w
        # copertina inclinata (cordolo) e testa piana sul pianerottolo
        a = Vector((1.42, y, ramp_z(1.42) + .07))
        b = Vector((XL, y, TOP + .07))
        d = b - a
        n = 4
        rot = Matrix.Rotation(math.atan2(d.z, -d.x), 4, 'Y')
        for i in range(n):
            p = a + d * ((i + .5) / n)
            block(mb, R, p, (d.length / n * 1.03, .26, .18), tint=R.choice(WARMSTONE[:2]), rot=rot)
        for x0, x1 in ((-1.5, (XL - 1.5) / 2), ((XL - 1.5) / 2, XL + .03)):
            block(mb, R, ((x0 + x1) / 2, y, TOP + .08), (x1 - x0, .26, .18), tint=R.choice(WARMSTONE))
    # fondo del pianerottolo
    for z, h in courses(R, -.05, TOP - .12, .24, .30):
        y = -inner
        while y < inner - .02:
            w = R.uniform(.30, .55)
            w = inner - y if inner - y - w < .25 else w
            block(mb, R, (-1.40, y + w / 2, z + h / 2), (.20, w, h * 1.04), tint=R.choice(WARMSTONE))
            y += w
    for y in (-SW / 2 - .08, SW / 2 + .08):
        tufts_line(mb, R, -1.4, 1.3, y, 8, h=(.08, .28))
    pebbles(mb, R, 12, (-1.4, 1.5, -.95, -.80))
    BN.pop()


def box(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def open_leaf_box():
    d = Vector((-math.cos(OPEN), math.sin(OPEN), 0))
    n = Vector((-d.y, d.x, 0)) * .07
    h = Vector((HINGE, 0, 0))
    e = h + d * (HINGE - .005)
    return [tuple(p + n * s + Vector((0, 0, z))) for p in (h, e) for s in (-1, 1) for z in (0, 2.4)]


def stair_hulls():
    out = [[(x, y, z) for y in (-SW / 2 + .20, SW / 2 - .20) for x, z in ((1.5, 0), (XL, TOP), (XL, 0))],
           box(-1.5, XL, -SW / 2 + .20, SW / 2 - .20, 0, TOP)]
    for s in (-1, 1):
        y0, y1 = sorted((s * (SW / 2 - .24), s * (SW / 2 + .02)))
        out.append([(x, y, z) for y in (y0, y1) for x, z in ((1.5, 0), (1.5, .16), (XL, TOP + .17), (XL, 0))])
        out.append(box(-1.5, XL, y0, y1, 0, TOP + .17))
    return out


COL = {
    "walls_plaster_broken": [box(-1.5, 1.5, -.22, .22, 0, 2.38)],
    "walls_planks": [box(-1.5, 1.5, -.15, .15, 0, 2.45)],
    "walls_wattle": [box(-1.5, 1.5, -.10, .10, 0, 1.30)],
    "walls_gate_arch": [box(s * PX - PW / 2, s * PX + PW / 2, -PW / 2 - .02, PW / 2 + .02, 0, PH + .17)
                        for s in (-1, 1)] + [box(-HINGE, 0, -.08, .08, 0, 2.45), open_leaf_box()],
    "walls_window": [box(-1.5, 1.5, -.22, .22, 0, 2.55)],
    "walls_thatch_lean": [box(-1.45, 1.45, .28, .50, 0, 1.18)] +
                         [box(x - .08, x + .08, .30, .46, 1.18, 2.45) for x in (-1.32, 0, 1.32)] +
                         [[(x, y, z + k) for x in (-1.5, 1.5) for y, z in ((YF, EAVE_F), (YB, EAVE_B))
                           for k in (.02, .18)]],
    "walls_palisade_gate": [box(-1.5, 1.5, -.11, .11, 0, 1.85)],
    "walls_stair": stair_hulls(),
}

# nome: (funzione, scatole: le collisioni sono scritte sotto come inviluppi convessi, seme)
PIECES = {
    "walls_plaster_broken": (plaster_broken, None, 307),
    "walls_planks": (planks_wall, None, 311),
    "walls_wattle": (wattle, None, 313),
    "walls_gate_arch": (gate_arch, None, 317),
    "walls_window": (window_wall, None, 331),
    "walls_thatch_lean": (thatch_lean, None, 337),
    "walls_palisade_gate": (palisade_gate, None, 347),
    "walls_stair": (stair, None, 349),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "walls_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())

for name, hulls in COL.items():
    if ONLY and name not in ONLY:
        continue
    bm = bmesh.new()
    for pts in hulls:
        vs = [bm.verts.new(p) for p in pts]
        got = bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.recalc_face_normals(bm, faces=[g for g in got["geom"] if isinstance(g, bmesh.types.BMFace)])
    me = bpy.data.meshes.new(name + "_col-colonly")
    bm.to_mesh(me)
    bm.free()
    c = bpy.data.objects.new(name + "_col-colonly", me)
    scene_col.objects.link(c)
    K["export"](c, f"{OUT}/{name}/{name}_collision.glb", False)
    bpy.data.objects.remove(c)
