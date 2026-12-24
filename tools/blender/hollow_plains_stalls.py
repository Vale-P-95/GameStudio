"""Botteghe aperte del borgo di Hollow Plains (tavola di dettaglio approvata "negozi"), in Blender, zero crediti (D-055):
panetteria con tenda a righe e forno, bottega di spezie e sementi con tenda verde e bilancia, sellaio/cordaio con telo
azzurro, selle, funi e argano. La fucina e' gia' workshop_forge.
Uso: python hollow_plains_stalls.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti (in Godot il fronte e' +Z). Misure in stall_stats.json.
Pale da forno, scaffale delle sementi, mucchio di sacchi, sgabelli, lanterne, secchio e cesti di paglia NON sono
modellati qui: sono gli arredi gia' esistenti (interiors/furniture), posizioni in stall_stats.json alla voce "arredo"."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

THATCH = K["THATCH"]
STRAWT = (1.0, .74, .34)        # paglia del tetto
LIME = (1.0, .90, .72)          # intonaco a calce
RED = (.66, .17, .09)
CREAM = (1.0, .84, .56)
GREEN = (.30, .40, .17)
BLUE = (.17, .33, .44)
LINEN = (.90, .72, .46)
JUTE = (.80, .60, .34)
HEMP = (1.0, .76, .38)
LEATHER = (.50, .18, .07)
HIDE = (.66, .34, .17)
BREAD = (.86, .46, .14)
CLAYT = (.82, .38, .20)
LEAF = (.26, .44, .14)
IRONT = (.30, .29, .30)
BRASST = (.95, .64, .18)
DOOR = (.90, .66, .44)


# ---------- pezzi comuni
def tinted(mb, n0, tint):
    """Tinge i vertici aggiunti da n0 in poi (per le primitive di legno, che non hanno il parametro)."""
    for i in range(n0, len(mb.c)):
        mb.c[i] = tuple(min(1, a * b) for a, b in zip(mb.c[i], tint))


def beam(mb, R, a, b, r=.08, tint=None, wob=.05, seg=None):
    n0 = len(mb.c)
    log(mb, random.Random(R.random()), a, b, r, r * .93, wob=wob, seg=seg)
    if tint:
        tinted(mb, n0, tint)


def board(mb, R, c, size, rot=None, long=0, tint=None):
    n0 = len(mb.c)
    plank(mb, random.Random(R.random()), c, size, rot, long)
    if tint:
        tinted(mb, n0, tint)


def cord(mb, R, pts, r=.02, tint=HEMP, seg=5):
    """Fune o cinghia tinta lungo una spezzata: un solo tubo continuo (pochi triangoli)."""
    pts = [Vector(p) for p in pts]
    if LOD and len(pts) > 5:
        pts = pts[::LOD + 1] + ([pts[-1]] if (len(pts) - 1) % (LOD + 1) else [])
    n = (min(seg, 5), 4, 3)[LOD]
    vs, us, cs, N = [], [], [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        if t.length < 1e-6:                     # anello chiuso: tangente dal tratto accanto
            t = pts[1] - pts[-2]
        t.normalize()
        N = t.orthogonal().normalized() if N is None else (N - t * N.dot(t)).normalized()
        B = t.cross(N)
        for j in range(n + 1):
            a = 2 * math.pi * (j % n) / n
            vs.append(p + (N * math.cos(a) + B * math.sin(a)) * r)
            us.append(uv(THATCH, tri_wave(i * .35), j / n))
            k = .80 + .22 * math.sin(a + 1.0) + .06 * math.sin(i * 2.6)
            cs.append(tuple(min(1, c * k) for c in tint))
    w = n + 1
    fs = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j)
          for i in range(len(pts) - 1) for j in range(n)]
    mb.add(vs, fs, us, cs)


def ring(c, rx, ry, axis="z", n=None, a0=0.0, a1=2 * math.pi):
    n = n or (14, 9, 6)[LOD]
    c = Vector(c)
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append(c + Vector({"z": (x, y, 0), "y": (x, 0, y), "x": (0, x, y)}[axis]))
    return out


def turned(mb, at, profile, region, tint, rot=None, seg=(14, 9, 6)):
    """Tornito di entry.lathe, poi ruotato e spostato in `at`."""
    n0 = len(mb.v)
    lathe(mb, (0, 0, 0), profile, region, tint, seg=seg)
    M = Matrix.Translation(Vector(at)) @ (rot or Matrix())
    for i in range(n0, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def blob(mb, R, c, size, tint, sq=2.4, rot=None, n=(5, 3, 2), rough=.05, region=None):
    """Volume morbido tinto (pani, sacchi, cuoio, ciuffi)."""
    rock(mb, random.Random(R.random()), c, size, tint, sq=sq, chips=0, rough=rough, n=n,
         region=region or PLASTER, rot=rot)


def leaves(mb, R, c, rad, count, tint=LEAF, size=.07, droop=0.0):
    count = max(3, int(count * (1, .5, .25)[LOD]))
    for _ in range(count):
        p = Vector(c) + Vector((R.gauss(0, rad[0]), R.gauss(0, rad[1]), R.gauss(0, rad[2])))
        a, e = R.uniform(0, 6.28), R.uniform(-.2, .9) - droop
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        s = d.orthogonal().normalized() * size * .45 * (1, 1.3, 1.8)[LOD]
        q = [p, p + d * size * .5 + s, p + d * size * 1.2, p + d * size * .5 - s]
        col = [tuple(min(1, t * R.uniform(.75, 1.2)) for t in tint)] * 4
        us = [uv(PLASTER, .4, .3), uv(PLASTER, .5, .4), uv(PLASTER, .4, .5), uv(PLASTER, .3, .4)]
        mb.add(q, [(0, 1, 2, 3)], us, col, smooth=False)
        back = d.cross(s).normalized() * .004
        mb.add([v - back for v in q], [(3, 2, 1, 0)], us, col, smooth=False)


def fringe(mb, R, a, b, length, count, tint=STRAWT, out=(0, 0, 0)):
    """Frangia di paglia che pende da un bordo."""
    a, b = Vector(a), Vector(b)
    count = max(6, int(count * (1, .5, .25)[LOD]))
    d = (b - a).normalized()
    for i in range(count):
        p = a.lerp(b, (i + R.random()) / count)
        w = d * (b - a).length / count * R.uniform(.45, .8)
        tip = p + d * R.uniform(-.04, .04) + Vector(out) * R.uniform(.3, 1) - Vector((0, 0, length * R.uniform(.5, 1.2)))
        q = [p - w + Vector((0, 0, .03)), p + w + Vector((0, 0, .03)), tip]
        col = [tuple(min(1, t * R.uniform(.8, 1.15)) for t in tint)] * 3
        us = [uv(THATCH, .2, .9), uv(THATCH, .4, .9), uv(THATCH, .3, .1)]
        mb.add(q, [(0, 1, 2)], us, col, smooth=False)
        back = (q[1] - q[0]).cross(q[2] - q[0]).normalized() * .006
        mb.add([v - back for v in q], [(2, 1, 0)], us, col, smooth=False)


def slope(mb, fn, nx, ny, region, tint, thick=None, under=(.62, .45, .26)):
    """Falda o telo: faccia sopra e sotto, qualunque sia il verso di fn."""
    patch_grid(mb, fn, nx, ny, region, tint, flip=False)
    patch_grid(mb, (lambda u, v: fn(u, v) - Vector((0, 0, thick or .012))), nx, ny, region, under, flip=True)


def patch_grid(mb, fn, nx, ny, region, tint, flip=False, period=1.6):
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


def floor(mb, R, x0, x1, y0, y1, step=.66):
    """Lastricato: lastre sfalsate, poco sopra terra, con paglia e sassolini sul bordo."""
    ny = max(1, round((y1 - y0) / step))
    for j in range(ny):
        y = y0 + (j + .5) * (y1 - y0) / ny
        x = x0 + (j % 2) * .22
        while x < x1 - .15:
            w = min(R.uniform(.50, .85), x1 - x)
            tint = R.choice(((1.0, .82, .56), (.92, .72, .48), (1.0, .88, .66)))
            rock(mb, random.Random(R.random()), (x + w / 2, y + R.uniform(-.03, .03), -.015),
                 (w * .99, (y1 - y0) / ny * 1.0, .09), tint, sq=8.0, chips=2, rough=.04, n=(3, 2, 1),
                 rot=Matrix.Rotation(R.uniform(-.04, .04), 4, 'Z'))
            x += w
    pebbles(mb, R, 18, (x0, x1, y0 - .22, y0), tint=(.90, .72, .50))


def tufts_around(mb, R, x0, x1, y0, y1, count=18):
    for i in range(count):
        side = i % 4
        x = x0 - .08 if side == 0 else x1 + .08 if side == 1 else R.uniform(x0, x1)
        y = R.uniform(y0, y1) if side < 2 else (y0 - .1 if side == 2 else y1 + .1)
        grass_clump(mb, R, x, y, 10, R.uniform(.12, .30), spread=.07, ears=False)


def post(mb, R, x, y, h, r=.10):
    beam(mb, R, (x, y, -.05), (x, y, h), r, wob=.07)
    stone(mb, R, (x, y, .09), (r * 3.2, r * 3.2, .18), WARM, n=(4, 2, 1))


def masonry(mb, R, x0, x1, y, z1, thick=.24, yaw=0.0, z0=0.0, tint=None):
    """Muretto di conci: lungo X a quota y (yaw=0) oppure lungo Y a quota x=y (yaw=1)."""
    z, course = z0, 0
    while z < z1 - .06:
        h = min(R.uniform(.20, .27), z1 - z)
        x = x0
        while x < x1 - .02:
            w = R.uniform(.34, .60) * (.6 if x == x0 and course % 2 else 1)
            if x1 - x - w < .16:
                w = x1 - x
            p = (x + w / 2, y, z + h / 2) if not yaw else (y, x + w / 2, z + h / 2)
            stone(mb, R, p, (w * 1.02, thick, h * 1.05), tint or R.choice(((1.0, .84, .58), (.94, .76, .52), WARM)),
                  yaw=0 if not yaw else math.pi / 2, n=(3, 2, 1))
            x += w
        z += h * .98
        course += 1


def plaster_wall(mb, R, a, b, z0, z1, t=.16, tint=LIME):
    """Parete intonacata piena fra due punti (x, y), con superficie mossa."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a
    nrm = Vector((-d.y, d.x, 0)).normalized() * t / 2
    nx, nz = (10, 6, 2)[LOD], (6, 4, 2)[LOD]
    for side, flip in ((-1, False), (1, True)):
        patch_grid(mb, lambda u, v: a + d * u + nrm * side + Vector((0, 0, lerp(z0, z1, v)))
                   + nrm * .25 * n3(a + d * u + Vector((0, 0, v * 2)), 2.0, 3.0), nx, nz, PLASTER, tint, flip=flip)
    for u in (0, 1):
        p = a + d * u
        board(mb, R, (p.x, p.y, (z0 + z1) / 2), (.13, t + .05, z1 - z0), Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'),
              long=2)


def counter(mb, R, x0, x1, y0, y1, h, top=.08, facing=True):
    """Banco: fronte di assi verticali e piano spesso."""
    n = max(2, round((x1 - x0) / .20))
    w = (x1 - x0) / n
    if facing:
        for i in range(n):
            board(mb, R, (x0 + (i + .5) * w, y0 + .08, (h - top) / 2), (w - .012, .06, h - top), long=2)
    for x in (x0 + .05, x1 - .05):
        board(mb, R, (x, (y0 + y1) / 2 + .02, (h - top) / 2), (.10, y1 - y0 - .10, h - top), long=1, tint=(.82, .8, .78))
    board(mb, R, ((x0 + x1) / 2, y0 + .04, .10), (x1 - x0, .08, .12))
    board(mb, R, ((x0 + x1) / 2, y1 - .05, (h - top) / 2), (x1 - x0 - .06, .04, h - top - .05), tint=(.6, .55, .5))
    for k in range(3):
        d = (y1 - y0) / 3
        board(mb, R, ((x0 + x1) / 2, y0 + d * (k + .5), h - top / 2), (x1 - x0 + .12, d - .008, top), tint=(1, .96, .9))


def crumple(mb, n0, x, y, amount, seed):
    """Pieghe del sacco: raggio mosso attorno all'asse verticale."""
    for i in range(n0, len(mb.v)):
        v = mb.v[i]
        d = Vector((v.x - x, v.y - y, 0))
        k = 1 + amount * n3(v, 9.0, seed) + amount * .7 * math.sin(math.atan2(d.y, d.x) * 7 + v.z * 9)
        mb.v[i] = Vector((x + d.x * k, y + d.y * k, v.z))


def open_sack(mb, R, x, y, z, grain, s=1.0):
    n0, seed = len(mb.v), R.uniform(0, 40)
    turned(mb, (x, y, z), [(.001, 0), (.19 * s, 0), (.25 * s, .05 * s), (.23 * s, .15 * s), (.19 * s, .28 * s),
                           (.18 * s, .36 * s), (.21 * s, .42 * s)], CLOTH, JUTE,
           rot=Matrix.Rotation(R.uniform(0, 6), 4, 'Z'), seg=(18, 10, 6))
    crumple(mb, n0, x, y, .07, seed)
    n0 = len(mb.v)
    cord(mb, R, ring((x, y, z + .42 * s), .215 * s, .215 * s), .038 * s, (.98, .80, .50))
    crumple(mb, n0, x, y, .06, seed)
    turned(mb, (x, y, z), [(.20 * s, .41 * s), (.12 * s, .49 * s), (.001, .53 * s)], PLASTER, grain,
           seg=(16, 9, 6))
    for _ in range((22, 8, 0)[LOD]):
        a, q = R.uniform(0, 6.28), R.random() ** .5 * .15 * s
        blob(mb, R, (x + q * math.cos(a), y + q * math.sin(a), z + (.53 - q * .55 / s) * s), (.035, .035, .028), grain,
             n=(2, 2, 1))


def closed_sack(mb, R, x, y, z=0.0, s=1.0, tint=LINEN):
    n0, seed = len(mb.v), R.uniform(0, 40)
    turned(mb, (x, y, z), [(.001, 0), (.22 * s, 0), (.28 * s, .06 * s), (.24 * s, .20 * s), (.18 * s, .32 * s),
                           (.07 * s, .40 * s), (.055 * s, .43 * s), (.13 * s, .50 * s), (.001, .46 * s)], CLOTH, tint,
           rot=Matrix.Rotation(R.uniform(0, 6), 4, 'Z'), seg=(18, 10, 6))
    crumple(mb, n0, x, y, .11, seed)
    cord(mb, R, ring((x, y, z + .42 * s), .068 * s, .068 * s), .016, (.55, .34, .18))


def pot(mb, R, x, y, z, s=1.0, plant=True, flower=None):
    turned(mb, (x, y, z), [(.001, 0), (.10 * s, 0), (.15 * s, .20 * s), (.17 * s, .22 * s), (.17 * s, .26 * s),
                           (.13 * s, .26 * s), (.001, .23 * s)], PLASTER, CLAYT)
    if plant:
        leaves(mb, R, (x, y, z + .36 * s), (.07 * s, .07 * s, .06 * s), 60, size=.09 * s)
    if flower:
        for _ in range(5):
            px, py, pz = x + R.gauss(0, .06 * s), y + R.gauss(0, .06 * s), z + R.uniform(.45, .62) * s
            cord(mb, R, [(x, y, z + .25 * s), (px, py, pz)], .008, (.35, .5, .2), seg=4)
            for k in range(4):
                blob(mb, R, (px + R.gauss(0, .012), py, pz + k * .028 * s), (.05 * s, .05 * s, .045 * s), flower,
                     n=(2, 2, 1))


def small_jar(mb, R, x, y, z, h, tint):
    turned(mb, (x, y, z), [(h * .22, 0), (h * .40, h * .25), (h * .38, h * .65), (h * .22, h * .82), (h * .30, h),
                           (.001, h * .98)], PLASTER, tint, seg=(10, 7, 5))


def crate_box(mb, R, x, y, z, w, d, h):
    for sy in (-1, 1):
        board(mb, R, (x, y + sy * (d / 2 - .02), z + h / 2), (w, .04, h))
    for sx in (-1, 1):
        board(mb, R, (x + sx * (w / 2 - .02), y, z + h / 2), (.04, d - .07, h), long=1)
    board(mb, R, (x, y, z + .03), (w - .06, d - .06, .04))


def bunch(mb, R, x, y, z, tint, L=.6, rad=.14, head=None):
    """Mazzo appeso a testa in giu'."""
    cord(mb, R, [(x, y, z), (x, y, z - .14)], .012, (.7, .55, .3), seg=4)
    n = (34, 16, 7)[LOD]
    for i in range(n):
        a, q = R.uniform(0, 6.28), R.random() ** .5
        end = (x + rad * q * math.cos(a), y + rad * q * math.sin(a), z - L * R.uniform(.75, 1.0))
        cord(mb, R, [(x, y, z - .14), end], .009 * (1, 1.5, 2.4)[LOD], tint, seg=4)
        if head and LOD < 2:
            for k in range(3):
                p = Vector((x, y, z - .14)).lerp(Vector(end), 1 - k * .12)
                blob(mb, R, p, (.045, .045, .08), head, n=(2, 2, 1))
    cord(mb, R, ring((x, y, z - .15), .035, .035, n=8), .014, (.55, .3, .15), seg=4)


def coil(mb, R, x, y, z, rad, turns, r=.032, axis="z"):
    """Rotolo di fune: giri sovrapposti (axis z) oppure appeso di piatto (axis y)."""
    for k in range(turns):
        rr = rad * R.uniform(.93, 1.05)
        c = (x + R.uniform(-.012, .012), y, z + k * r * 1.7) if axis == "z" else \
            (x + R.uniform(-.02, .02), y - k * r * .8, z + R.uniform(-.02, .02))
        cord(mb, R, ring(c, rr, rr if axis == "z" else rr * 1.25, axis=axis), r)


# ---------- tetto di paglia a due falde (colmo lungo X)
def thatch_roof(mb, R, x0, x1, yf, yb, ze, yr, zr, gables=(True, True)):
    nx = (18, 10, 4)[LOD]

    def side(ye):
        def fn(u, v):
            x, y = lerp(x0, x1, u), lerp(yr, ye, v)
            z = lerp(zr, ze, v) + .06 * math.sin(v * math.pi) + .035 * n3(Vector((x, y, 0)), 3.0, 6.0)
            return Vector((x, y, z))
        return fn
    for ye in (yf, yb):
        fn = side(ye)
        slope(mb, fn, nx, (8, 5, 2)[LOD], THATCH, STRAWT, thick=.11)
        fringe(mb, R, fn(0, 1), fn(1, 1), .20, 90, out=(0, (ye - yr) * .04, 0))
        for u in (0, 1):
            fringe(mb, R, fn(u, 0), fn(u, 1), .14, 46, out=((u - .5) * .12, 0, 0))
    for i in range((80, 34, 10)[LOD]):                                    # colmo arruffato
        x = lerp(x0 + .1, x1 - .1, (i + R.random()) / (80, 34, 10)[LOD])
        for sy in (-1, 1):
            blob(mb, R, (x, yr + sy * .09, zr + .02), (.22 * (1, 2, 5)[LOD], .24, .10), STRAWT, region=THATCH,
                 n=(3, 2, 1), rough=.2, rot=Matrix.Rotation(-sy * .45, 4, 'X'))
    for x, on in ((x0 + .25, gables[0]), (x1 - .25, gables[1])):        # capriate a vista
        if not on:
            continue
        for ye in (yf + .12, yb - .12):
            v = (ye - yr) / ((yf if ye < yr else yb) - yr)
            beam(mb, R, (x, ye, lerp(zr, ze, v) - .14), (x, yr, zr - .14), .065)
        beam(mb, R, (x, yf + .12, ze - .10), (x, yb - .12, ze - .10), .085)
        beam(mb, R, (x, yr, ze - .10), (x, yr, zr - .12), .060)
        for sy, ye in ((-1, yf), (1, yb)):
            beam(mb, R, (x, yr, ze - .06), (x, lerp(yr, ye, .48), lerp(zr, ze, .48) - .16), .045)


# ---------- 1. panetteria
def oven(mb, R, cx, y0):
    """Forno a calce su basamento di pietra, bocca ad arco verso -Y; schiena a y0."""
    w, d, base = 1.36, .95, .86
    yc = y0 - d / 2
    masonry(mb, R, cx - w / 2, cx + w / 2, y0 - d + .12, base)
    for sx in (-1, 1):
        masonry(mb, R, y0 - d + .2, y0, cx + sx * (w / 2 - .11), base, thick=.22, yaw=1)
    board(mb, R, (cx, yc, base + .03), (w + .14, d + .08, .10), tint=(1.0, .9, .8))
    dome = [(.66, 0), (.67, .25), (.62, .48), (.50, .68), (.33, .80), (.14, .87), (.001, .89)]
    n0 = len(mb.v)
    lathe(mb, (0, 0, 0), dome, PLASTER, LIME, seg=(24, 16, 9))
    for i in range(n0, len(mb.v)):
        mb.v[i] = Vector((cx + mb.v[i].x * 1.02, yc + mb.v[i].y * .70, base + .08 + mb.v[i].z))
    yf = yc - .50
    z0 = base + .09
    seg = (12, 8, 5)[LOD]
    arch = [Vector((cx - .30, yf, z0)), Vector((cx + .30, yf, z0))] + \
           [Vector((cx + .30 * math.cos(math.pi * i / seg), yf, z0 + .18 + .30 * math.sin(math.pi * i / seg)))
            for i in range(seg + 1)]
    mb.add(arch, [tuple(range(len(arch)))], [uv(DARK, .5 + (p.x - cx), (p.z - z0)) for p in arch],
           [(.50, .28, .18)] * len(arch), smooth=False)
    for i in range(9):                                                    # arco di mattoni
        a = math.pi * (i + .5) / 9
        stone(mb, R, (cx + .37 * math.cos(a), yf - .02, z0 + .18 + .37 * math.sin(a)), (.15, .20, .135),
              (.92, .50, .28), tilt=-a, n=(3, 2, 1))
    for sx in (-1, 1):
        stone(mb, R, (cx + sx * .37, yf - .02, z0 + .09), (.14, .20, .17), (.92, .50, .28), n=(3, 2, 1))
    for i in range(26):                                                   # brace e fiamme
        s = R.uniform(.06, .11)
        blob(mb, R, (cx + R.uniform(-.23, .23), yf - .005 - R.uniform(0, .05), z0 + .02 + R.uniform(0, .06)),
             (s, s, s * .7), R.choice(((1.0, .46, .05), (1.0, .72, .12), (1.0, .22, .03))), n=(2, 2, 1))
    for x, h in ((-.14, .22), (-.03, .34), (.09, .27), (.17, .18)):
        for tint, k in (((1.0, .34, .03), 1.0), ((1.0, .80, .14), .55)):
            turned(mb, (cx + x, yf - .012 - (1 - k) * .03, z0 + .03),
                   [(.001, 0), (.075 * k, h * .2 * k), (.045 * k, h * .55 * k), (.001, h * k)], PLASTER, tint,
                   seg=(8, 6, 4))


def loaf(mb, R, x, y, z, s=.24, yaw=0.0, round_=True):
    rot = Matrix.Rotation(yaw, 4, 'Z')
    blob(mb, R, (x, y, z + s * .2), (s, s * (.92 if round_ else .38), s * .46), BREAD, sq=2.2, rot=rot, n=(4, 3, 2),
         rough=.03)
    if LOD < 2:
        for k in (-.2, .05, .3):
            p = Vector((x, y, z + s * .41)) + rot @ Vector((k * s, 0, 0))
            blob(mb, R, p, (s * .06, s * (.45 if round_ else .24), s * .06), (1.0, .76, .38),
                 rot=rot @ Matrix.Rotation(.35, 4, 'Z'), n=(2, 2, 1))


def stall_bakery(mb, R):
    floor(mb, R, -2.55, 2.55, -1.95, 1.90)
    for x in (-2.20, -.95, 2.20):
        post(mb, R, x, -1.20, 2.42)
    for x in (-2.20, 2.20):
        post(mb, R, x, 1.45, 2.42)
    for y in (-1.20, 1.45):
        beam(mb, R, (-2.45, y, 2.44), (2.45, y, 2.44), .095)
    for x, sx in ((-2.2, 1), (-.95, 1), (-.95, -1), (2.2, -1)):
        beam(mb, R, (x, -1.20, 1.88), (x + sx * .48, -1.20, 2.40), .05)
    thatch_roof(mb, R, -2.55, 2.55, -1.45, 1.85, 2.48, .20, 3.55)
    # fondo a calce e fianco sinistro con la porta
    plaster_wall(mb, R, (-2.2, 1.52), (2.2, 1.52), 0, 2.42)
    plaster_wall(mb, R, (-2.2, .72), (-2.2, 1.45), 0, 2.40)
    plaster_wall(mb, R, (-2.2, -.33), (-2.2, .72), 1.92, 2.40)
    for i in range(5):                                                    # porta di assi
        board(mb, R, (-2.20, -.28 + i * .20, .98), (.07, .19, 1.80), long=2, tint=DOOR)
    for z in (.35, 1.55):
        board(mb, R, (-2.25, .12, z), (.04, .98, .11), long=1, tint=(.7, .55, .4))
    board(mb, R, (-2.22, .12, 1.95), (.18, 1.18, .15), long=1)
    for y in (-.38, .66):
        board(mb, R, (-2.22, y, .96), (.15, .13, 1.90), long=2)
    cord(mb, R, ring((-2.27, .38, .95), .05, .05, axis="x", n=10), .012, IRONT)
    masonry(mb, R, -1.20, -.28, -2.2, .34, yaw=1)
    counter(mb, R, -2.14, -.98, -1.38, -.92, .92, facing=False)            # mensola laterale
    # scaffali del pane sul fondo
    for z in (1.12, 1.52, 1.92):
        board(mb, R, (-1.20, 1.28, z), (1.70, .34, .05))
        for i in range(5):
            x = -1.86 + i * .33 + R.uniform(-.03, .03)
            if z > 1.8 and i in (1, 3):
                small_jar(mb, R, x, 1.26, z + .025, .24, R.choice((CLAYT, (.95, .72, .45))))
            else:
                loaf(mb, R, x, 1.24, z + .02, R.uniform(.22, .28), R.uniform(-.4, .4) + 1.57 * (i % 2), i % 3 != 1)
    for x in (-2.03, -.36):
        board(mb, R, (x, 1.30, 1.45), (.07, .34, 1.20), long=2)
    # trecce d'aglio e mazzetto
    for x, y, z, k in ((-.12, 1.36, 2.20, 14), (-.95, -1.33, 2.12, 18)):
        cord(mb, R, [(x, y, z + .14), (x, y, z - k * .033)], .014, HEMP)
        for i in range(k):
            blob(mb, R, (x + R.uniform(-.07, .07), y + R.uniform(-.06, .04), z - i * .033), (.09, .09, .085),
                 (1.0, .88, .62) if y > 0 else (1.0, .76, .34), n=(3, 2, 1))
    bunch(mb, R, .20, 1.34, 2.34, (.40, .52, .22), L=.45, rad=.09)
    oven(mb, R, 1.00, 1.46)
    # banco del pane
    counter(mb, R, -.90, 1.55, -1.32, -.74, .94)
    for x in (-.55, .22):
        board(mb, R, (x, -1.05, .965), (.66, .46, .05), tint=(1, .9, .75))
        for sy in (-1, 1):
            board(mb, R, (x, -1.05 + sy * .22, .99), (.66, .035, .07))
    for i, (x, y) in enumerate(((-.74, -1.13), (-.50, -.96), (-.38, -1.17), (-.68, -.93))):
        loaf(mb, R, x, y, .99, .27, R.uniform(-.6, .6))
    loaf(mb, R, -.55, -1.05, 1.08, .25, .3)
    for i in range(4):
        loaf(mb, R, .02 + i * .14, -1.05 + R.uniform(-.02, .02), .99, .44, 1.57 + R.uniform(-.1, .1), False)
    turned(mb, (1.08, -1.04, .94), [(.10, 0), (.22, .09), (.24, .13), (.21, .12), (.001, .10)], PLASTER, (.96, .66, .40))
    blob(mb, R, (1.08, -1.04, 1.07), (.36, .36, .14), (1.0, .98, .90))
    # tenda a righe con la mantovana smerlata
    n = 13
    xa, xb = -1.55, 2.66
    for k in range(n):
        u0, u1 = lerp(xa, xb, k / n), lerp(xa, xb, (k + 1) / n)
        tint = RED if k % 2 == 0 else CREAM

        def fn(u, v, u0=u0, u1=u1):
            x = lerp(u0, u1, u)
            return Vector((x, lerp(.02, -1.92, v), lerp(3.58, 2.30, v) + .07 * math.sin(v * math.pi)
                           - .025 * math.sin(u * math.pi) * v))
        slope(mb, fn, (3, 2, 1)[LOD], (8, 5, 2)[LOD], CLOTH, tint)
        m = (8, 5, 3)[LOD]
        pts = [fn(i / m, 1) for i in range(m + 1)]
        low = [p - Vector((0, .02, .13 + .09 * math.sin(math.pi * i / m))) for i, p in enumerate(pts)]
        vs = pts + low
        fs = [(i, i + 1, m + 2 + i, m + 1 + i) for i in range(m)]
        us = [uv(CLOTH, (i % (m + 1)) / m, .5 if i <= m else .1) for i in range(len(vs))]
        cs = [tint] * len(vs)
        mb.add(vs, fs, us, cs)
        mb.add([v + Vector((0, .006, 0)) for v in vs], [f[::-1] for f in fs], us, cs)
    for x in (-1.55, 2.66):
        beam(mb, R, (x, -1.86, 2.30), (x, -1.20, 2.38), .032)
    beam(mb, R, (-1.66, -1.90, 2.30), (2.76, -1.90, 2.30), .045)
    # fuori: sacco di farina, cesti di pane e di legna (cesti = arredo), vasi fioriti
    closed_sack(mb, R, -.82, -1.72, .03, 1.05, (1.0, .84, .56))
    blob(mb, R, (-.82, -1.72, .48), (.26, .26, .16), (1.0, .97, .88))
    for i in range(5):
        loaf(mb, R, 2.02 + R.uniform(-.14, .14), -1.55 + R.uniform(-.12, .12), .40, .26, R.uniform(0, 3), i % 2)
    board(mb, R, (1.62, -1.62, .42), (.62, .30, .07))                     # panchetto con il telo
    for x in (1.38, 1.86):
        board(mb, R, (x, -1.62, .20), (.08, .24, .38), long=2)
    cloth(mb, R, (1.62, -1.78, .47), (1.92, -1.78, .47), .26, CREAM, ragged=.15)
    board(mb, R, (1.77, -1.63, .468), (.30, .30, .015), tint=(1.8, 1.7, 1.5))
    board(mb, R, (1.90, -.72, .55), (.60, .07, .08))                       # rastrello delle pale
    for x in (1.64, 2.16):
        board(mb, R, (x, -.68, .28), (.08, .08, .56), long=2)
    pot(mb, R, -2.38, -1.62, .02, 1.25, flower=(.85, .10, .05))
    pot(mb, R, -1.45, -1.66, .02, 1.0)
    tufts_around(mb, R, -2.55, 2.55, -1.95, 1.90)


# ---------- 2. spezie e sementi
def stall_spice(mb, R):
    floor(mb, R, -2.40, 2.45, -1.80, 1.65)
    for x in (-2.05, -.10, 2.05):
        post(mb, R, x, 1.30, 2.62, .085)
    for x, h in ((-2.05, 2.34), (-.10, 2.30), (2.05, 2.34)):
        post(mb, R, x, -.95, h, .085)
    beam(mb, R, (-2.40, -.95, 2.30), (2.45, -.95, 2.30), .08)
    beam(mb, R, (-2.30, 1.30, 2.62), (2.30, 1.30, 2.62), .08)
    for x in (-2.05, -.10, 2.05):
        beam(mb, R, (x, -1.40, 2.20), (x, 1.55, 2.68), .055)
    for x, sx in ((-2.05, 1), (-.10, -1), (-.10, 1), (2.05, -1)):
        beam(mb, R, (x, -.95, 1.82), (x + sx * .42, -.95, 2.27), .045)

    def roof(u, v, x0=-2.28, x1=2.30):
        x, y = lerp(x0, x1, u), lerp(1.55, -1.45, v)
        t = (y + 1.45) / 3.0
        return Vector((x, y, 2.34 + .48 * t + .12 * math.sin(t * math.pi) - .05 * abs(math.sin(x * 1.55))))
    # telo a bande verdi e crema, sopra uno strato di paglia che sporge
    slope(mb, lambda u, v: roof(u, v, -2.48, 2.34) - Vector((0, 0, .09)), (20, 10, 4)[LOD], (10, 6, 3)[LOD], THATCH,
          STRAWT, thick=.05)
    edges = (-2.20, -1.55, -.50, .55, 1.45, 2.36)
    for k in range(5):
        slope(mb, lambda u, v, k=k: roof(u, v, edges[k], edges[k + 1]), (6, 4, 2)[LOD], (10, 6, 3)[LOD], CLOTH,
              GREEN if k in (1, 3) else CREAM)
    for dz in (.0, .03):
        fringe(mb, R, (-2.45, -1.46, 2.24 + dz), (2.34, -1.46, 2.24 + dz), .24, 130)
    fringe(mb, R, (-2.47, -1.45, 2.24), (-2.47, 1.52, 2.72), .18, 60)
    fringe(mb, R, (2.33, -1.45, 2.24), (2.33, 1.52, 2.72), .12, 40)
    # fondo: assito basso dietro gli scaffali (arredi) e mensole dei cesti
    for i in range(21):
        board(mb, R, (-1.98 + i * .11, 1.46, .95), (.10, .05, 1.9 + R.uniform(-.04, .03)), long=2, tint=(.72, .66, .6))
    for z in (1.34, 1.80):
        board(mb, R, (.55, 1.24, z), (1.20, .36, .05))
        for i in range(3):
            x = .17 + i * .38
            turned(mb, (x, 1.22, z + .025), [(.10, 0), (.16, .12), (.17, .14), (.14, .13)], K["WICK"], (1, .9, .7))
            blob(mb, R, (x, 1.22, z + .14), (.27, .27, .10), R.choice(((.82, .56, .22), (.66, .30, .10))), rough=.2)
    # basamento di pietra con i sacchi aperti, a sinistra
    masonry(mb, R, -2.02, .02, -1.18, .54)
    masonry(mb, R, -1.06, -.45, -1.95, .54, yaw=1)
    board(mb, R, (-1.0, -.84, .57), (2.16, .80, .07))
    for x, y, z, grain, s in ((-1.76, -.62, .60, (1.0, .92, .66), 1.0), (-1.32, -.74, .60, (1.0, .72, .10), 1.05),
                              (-.86, -.82, .60, (.72, .14, .05), 1.0), (-.46, -.55, .60, (.42, .18, .07), .92),
                              (-.42, -1.00, .60, (.30, .13, .06), 1.0), (.04, -.70, .97, (.86, .70, .16), .95)):
        open_sack(mb, R, x, y, z, grain, s)
    cloth(mb, R, (-1.16, -1.30, .62), (.02, -1.30, .62), .50, (1.0, .90, .68), ragged=.08)
    board(mb, R, (-.57, -1.25, .615), (1.18, .15, .02), tint=(1.9, 1.7, 1.4))
    # banco di legno con la bilancia, a destra
    counter(mb, R, -.08, 2.12, -1.00, -.40, .96)
    cloth(mb, R, (-.04, -1.05, .97), (.55, -1.05, .97), .46, (1.0, .90, .68), ragged=.08)
    z = .96
    bx, by = 1.38, -.70
    board(mb, R, (bx, by, z + .05), (.62, .24, .10), tint=(.62, .5, .42))
    turned(mb, (bx, by, z + .10), [(.09, 0), (.04, .05), (.028, .12), (.045, .16), (.022, .20), (.022, .66),
                                   (.040, .70), (.015, .74), (.035, .80), (.001, .84)], PLASTER, BRASST)
    top = z + .76
    cord(mb, R, [(bx - .46, by, top), (bx, by, top + .025), (bx + .46, by, top)], .018, BRASST, seg=6)
    for sx, drop in ((-1, .50), (1, .46)):
        x, zp = bx + sx * .46, top - drop
        for a in (.6, 2.7, 4.8):
            cord(mb, R, [(x, by, top), (x + .19 * math.cos(a), by + .19 * math.sin(a), zp + .03)], .006, BRASST, seg=4)
        turned(mb, (x, by, zp), [(.001, -.045), (.13, -.03), (.205, .03), (.19, .03), (.001, -.015)], PLASTER, BRASST,
               seg=(20, 12, 8))
    for x, y in ((.80, -.84), (.40, -.62)):                                # palette e ciotola
        turned(mb, (x, y, z + .04), [(.001, -.03), (.06, -.015), (.07, .02), (.05, .015), (.001, -.01)], WOODS[1],
               (1, .8, .6), rot=Matrix.Rotation(.2, 4, 'Y'))
        cord(mb, R, [(x + .05, y, z + .05), (x + .25, y + .02, z + .07)], .022, (.6, .42, .28))
    # mazzi appesi: lavanda, spighe
    bunch(mb, R, -2.14, -1.06, 2.20, (.42, .46, .26), L=.72, rad=.15, head=(.46, .30, .78))
    bunch(mb, R, -1.70, -1.06, 2.20, (1.0, .72, .28), L=.74, rad=.17, head=(1.0, .76, .30))
    bunch(mb, R, 1.90, -1.06, 2.18, (.86, .66, .26), L=.62, rad=.14, head=(.90, .66, .24))
    # edera sul palo destro
    pts = [Vector((2.42 + .10 * math.sin(i * 1.7), -.98 - .06 * math.cos(i * 2.1), 2.32 - i * .13)) for i in range(11)]
    cord(mb, R, [(2.05, -.98, 2.34)] + pts, .012, (.3, .4, .15), seg=4)
    for p in pts:
        leaves(mb, R, p, (.06, .04, .05), 16, size=.085, droop=.5)
    leaves(mb, R, (2.22, -.98, 2.34), (.14, .05, .05), 30)
    # vasi, cassetta di germogli, cesto di erbe, rotoli di sacchi (sgabello e secchio = arredo)
    board(mb, R, (-2.28, -.70, .56), (.42, .80, .06), long=1)
    for y in (-1.02, -.38):
        board(mb, R, (-2.28, y, .27), (.34, .07, .54), long=2)
    pot(mb, R, -2.30, -.92, .59, .85)
    pot(mb, R, -2.26, -.55, .59, .80)
    pot(mb, R, -2.26, -1.38, .02, 1.15)
    pot(mb, R, -2.12, -1.72, .02, 1.05)
    crate_box(mb, R, -1.58, -1.62, .02, .66, .40, .26)
    board(mb, R, (-1.58, -1.62, .22), (.58, .32, .03), tint=(.35, .25, .18))
    leaves(mb, R, (-1.58, -1.62, .31), (.16, .08, .02), 150, (.34, .56, .16), size=.08)
    turned(mb, (.02, -1.66, .02), [(.001, 0), (.22, 0), (.30, .22), (.32, .25), (.28, .25), (.001, .20)], K["WICK"],
           (1, .88, .66), seg=(20, 12, 8))
    leaves(mb, R, (.02, -1.66, .31), (.11, .11, .02), 140, (.38, .54, .14), size=.085)
    for x, y, z, a in ((1.60, -1.42, .12, .1), (1.66, -1.46, .30, -.12), (1.95, -1.30, .12, .5)):
        turned(mb, (x, y, z), [(.001, -.28), (.10, -.27), (.12, 0), (.10, .27), (.001, .28)], CLOTH, LINEN,
               rot=Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    tufts_around(mb, R, -2.40, 2.45, -1.80, 1.65)


# ---------- 3. sellaio e cordaio
def saddle(mb, R, x, y, z):
    """Sella appesa di fianco al muro: sottosella, seggio incurvato, pomo, paletta, un quartiere, staffile e staffa."""
    cloth(mb, R, (x - .36, y - .01, z + .04), (x + .40, y - .01, z + .04), .46, (.55, .16, .09), ragged=.04)
    blob(mb, R, (x + .02, y - .10, z - .17), (.56, .10, .52), (.56, .22, .07), sq=2.7, rough=.02, n=(8, 4, 3))
    top = [(-.40, .20), (-.31, .10), (-.14, .03), (.06, .02), (.22, .07), (.34, .19), (.40, .30)]
    for (x0, z0), (x1, z1) in zip(top, top[1:]):                          # profilo del seggio
        blob(mb, R, (x + (x0 + x1) / 2, y - .13, z + (z0 + z1) / 2), (math.hypot(x1 - x0, z1 - z0) * 1.45, .24, .15),
             LEATHER, rot=Matrix.Rotation(-math.atan2(z1 - z0, x1 - x0), 4, 'Y'), n=(5, 3, 2), rough=.01)
    cord(mb, R, [(x + a, y - .26, z + b + .05) for a, b in top], .018, (.90, .52, .22))
    blob(mb, R, (x + .42, y - .13, z + .34), (.08, .10, .14), (.34, .12, .04))
    pts = [(x - .22, -.02), (x - .26, -.22), (x - .18, -.40), (x + .05, -.45), (x + .22, -.34), (x + .24, -.04)]
    cord(mb, R, [(a, y - .175, z + b) for a, b in pts], .011, (.90, .52, .22))
    cord(mb, R, [(x + .02, y - .20, z), (x + .04, y - .22, z - .62)], .028, (.30, .11, .04))
    cord(mb, R, ring((x + .04, y - .22, z - .72), .085, .105, axis="y", n=12), .018, BRASST)
    board(mb, R, (x + .04, y - .22, z - .815), (.20, .07, .03), tint=(1.0, .72, .25))
    for a in (-.28, .30):
        cord(mb, R, [(x, y + .02, z + .52), (x + a, y - .10, z + .12)], .016, (.30, .11, .04))


def tool(mb, R, x, y, z, a):
    """Attrezzo steso sul piano: manico e testa di ferro."""
    d = Vector((math.cos(a), math.sin(a), 0))
    s = Vector((-d.y, d.x, 0))
    p = Vector((x, y, z + .02))
    cord(mb, R, [p - d * .12, p + d * .05], .020, (.62, .42, .26))
    cord(mb, R, [p + d * .05, p + d * .14], .011, IRONT)
    cord(mb, R, [p + d * .14 - s * .04, p + d * .14 + s * .04], .016, IRONT)


def stall_saddler(mb, R):
    floor(mb, R, -2.50, 1.85, -1.75, 1.60)
    for i in range(2):                                                    # gradini davanti a sinistra
        rock(mb, random.Random(R.random()), (-2.05, -1.95 - i * .24, .06 - i * .05), (.85, .28, .16 - i * .03),
             (1.0, .84, .60), sq=8, chips=3, rough=.04, n=(4, 2, 1))
    for x in (-2.20, .10, 1.62):
        post(mb, R, x, -.98, 2.40, .095)
    for x in (-2.20, 1.62):
        post(mb, R, x, 1.30, 2.40, .095)
    for y in (-.98, 1.30):
        beam(mb, R, (-2.40, y, 2.42), (1.85, y, 2.42), .09)
    for x, sx in ((-2.2, 1), (.10, -1), (.10, 1), (1.62, -1)):
        beam(mb, R, (x, -.98, 1.86), (x + sx * .46, -.98, 2.38), .05)
    thatch_roof(mb, R, -2.45, 1.90, -1.28, 1.72, 2.46, .22, 3.50)
    plaster_wall(mb, R, (-2.2, 1.38), (1.62, 1.38), 0, 2.40)
    plaster_wall(mb, R, (-2.2, .55), (-2.2, 1.30), 0, 2.40)
    masonry(mb, R, .50, 1.30, -2.26, .9, yaw=1)
    # barra delle selle e dei finimenti
    beam(mb, R, (-2.15, 1.24, 2.02), (.15, 1.24, 2.02), .05)
    saddle(mb, R, -1.42, 1.20, 1.36)
    for x, L in ((-1.93, .82), (-.66, .95), (-.46, .70), (-.22, .88), (.02, .62)):
        cord(mb, R, [(x, 1.18, 2.02), (x - .05, 1.20, 2.02 - L)], .020, LEATHER)
        cord(mb, R, [(x + .02, 1.18, 2.02), (x + .08, 1.20, 2.02 - L)], .014, (.34, .13, .05))
        cord(mb, R, ring((x + .015, 1.19, 1.94 - L), .06, .075, axis="y", n=10), .014, IRONT)
    coil(mb, R, -2.16, .46, 1.52, .20, 5, .026, axis="y")
    # rotoli di cinghie per terra e rullo di cuoio
    for k in range(5):
        board(mb, R, (-1.86 + R.uniform(-.04, .04), -.10, .10 + k * .085), (.56, .42, .075),
              Matrix.Rotation(R.uniform(-.25, .25), 4, 'Z'), tint=(.62, .34, .20))
    turned(mb, (.02, .95, 0), [(.001, 0), (.12, 0), (.12, 1.05), (.001, 1.08)], CLOTH, LEATHER)
    # banco da lavoro con gli attrezzi
    counter(mb, R, -1.12, -.02, -1.12, -.45, .90, top=.10)
    for i in range(9):
        tool(mb, R, -.98 + (i % 5) * .20 + R.uniform(-.05, .05), -.96 + (i // 5) * .30, .90, R.uniform(-.9, .9))
    blob(mb, R, (-.26, -.70, .93), (.32, .28, .07), LEATHER, sq=3)
    cord(mb, R, ring((-.72, -.62, .93), .11, .11), .018, LEATHER)
    # tavola di dietro con le pelli e le funi
    counter(mb, R, .28, 1.55, .12, .72, .78, facing=False)
    for x, w, tint in ((.62, .62, HIDE), (1.18, .72, (.54, .24, .11))):
        blob(mb, R, (x, .42, .80), (w, .70, .09), tint, sq=3.4, rough=.12, n=(7, 4, 2))
        cloth(mb, R, (x - w / 2, .10, .80), (x + w / 2, .10, .80), .50, tint, ragged=.45)
    board(mb, R, (.92, 1.20, 1.30), (1.20, .30, .06))
    coil(mb, R, .62, 1.14, 1.37, .20, 3)
    coil(mb, R, 1.16, 1.16, 1.37, .17, 4)
    # fune appesa ai pali
    coil(mb, R, .10, -1.12, 1.55, .25, 6, axis="y")
    coil(mb, R, 1.62, -1.12, 1.72, .23, 5, axis="y")
    for x, z in ((.10, 1.86), (1.62, 2.01)):
        cord(mb, R, [(x, -.98, z + .14), (x, -1.14, z + .08)], .028)
        lashing(mb, R, (x, -.98, z + .14), .11, .12)
    # rotoli per terra
    coil(mb, R, -.22, -1.45, .06, .30, 6, .036)
    coil(mb, R, .28, -1.20, .06, .25, 9, .034)
    for k in range(2):
        cord(mb, R, ring((.95, -2.08, .05), .34 - k * .09, .26 - k * .07), .032)
    cord(mb, R, [(1.29, -2.08, .05), (1.42, -1.90, .04), (1.36, -1.66, .04)], .032)
    for _ in range(3):
        blob(mb, R, (R.uniform(.3, .9), R.uniform(-1.75, -1.55), .05), (.34, .24, .05), HIDE, sq=2, rough=.3)
    # telo azzurro legato: parte dal colmo, copre la meta' destra e sporge sul davanti
    def tarp(u, v):
        xl, xr = lerp(.02, -.22, v), lerp(1.20, 2.25, v)
        y = lerp(.20, -1.78, v)
        ridge = 3.60 + .0 * u
        front = lerp(2.62, 2.34, u) - .28 * math.sin(u * math.pi)
        z = lerp(ridge, front, v) + .10 * math.sin(v * math.pi) - .05 * math.sin(u * 9.0) * v
        return Vector((lerp(xl, xr, u), y, z))
    slope(mb, tarp, (14, 8, 4)[LOD], (10, 6, 3)[LOD], CLOTH, BLUE, under=(.12, .22, .30))
    cord(mb, R, [tarp(0, 1), (.10, -1.08, 2.40)], .016)
    cord(mb, R, [tarp(1, 1), (2.33, -1.66, 2.36)], .022)
    beam(mb, R, (1.55, -.98, 2.30), (2.45, -1.72, 2.38), .045)
    # trave dell'argano con la ruota a raggi
    post(mb, R, 1.05, -1.72, 1.02, .080)
    post(mb, R, 2.92, -1.72, 1.45, .085)
    beam(mb, R, (.88, -1.72, .98), (3.05, -1.72, 1.06), .075)
    for x in (1.10, 1.48, 2.48, 2.86):
        for k in range((4, 3, 2)[LOD]):
            cord(mb, R, ring((x + k * .045, -1.72, .99 + .04 * x / 2), .095, .095, axis="x"), .024)
    wc = Vector((2.92, -1.84, 1.32))
    cord(mb, R, ring(wc, .26, .26, axis="y", n=(18, 12, 8)[LOD]), .032, IRONT, seg=6)
    for i in range(6):
        a = i * math.pi / 3 + .3
        cord(mb, R, [wc, wc + Vector((.25 * math.cos(a), 0, .25 * math.sin(a)))], .018, (.42, .30, .22))
    turned(mb, wc + Vector((0, .02, 0)), [(.001, -.07), (.06, -.06), (.06, .07), (.001, .08)], PLASTER, IRONT,
           rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    for a, b, sag in (((1.62, -1.02, 2.00), (2.88, -1.70, 1.36), .10), ((.10, -1.08, 1.90), (2.48, -1.72, 1.12), .16),
                      ((1.48, -1.74, .96), (2.48, -1.74, 1.00), .34)):
        a, b = Vector(a), Vector(b)
        cord(mb, R, [a.lerp(b, i / 9) - Vector((0, 0, sag * 4 * (i / 9) * (1 - i / 9))) for i in range(10)], .022)
    for x, L in ((2.30, .60), (2.66, .80), (2.80, .46)):
        cord(mb, R, [(x, -1.76, 1.02), (x + .02, -1.78, 1.02 - L)], .020)
        cord(mb, R, ring((x + .02, -1.78, .95 - L), .05, .075, axis="y", n=10), .018)
    pot(mb, R, -2.52, -1.35, .02, 1.3, flower=(.55, .35, .70))
    tufts_around(mb, R, -2.50, 1.85, -1.75, 1.60)


def around(x, y, r, h):
    return ((x - r, y - r, 0), (x + r, y + r, h))


# nome: (funzione, solidi di collisione, seme)
PIECES = {
    "stall_bakery": (stall_bakery,
                     [((-2.28, 1.20, 0), (2.28, 1.60, 2.42)), ((-2.30, -.36, 0), (-2.10, 1.45, 2.40)),
                      ((-.96, -1.36, 0), (1.62, -.74, .96)), ((-2.14, -1.38, 0), (-.96, -.92, .92)),
                      ((.28, .50, 0), (1.72, 1.20, 1.90)), ((-1.08, -1.96, 0), (-.56, -1.46, .55)),
                      ((1.30, -1.80, 0), (1.95, -1.45, .48))]
                     + [around(x, -1.20, .11, 2.42) for x in (-2.2, -.95, 2.2)], 311),
    "stall_spice": (stall_spice,
                    [((-2.10, 1.16, 0), (2.10, 1.55, 1.90)), ((-2.08, -1.32, 0), (.08, -.40, 1.02)),
                     ((-.08, -1.02, 0), (2.14, -.40, .96)), ((-2.50, -1.12, 0), (-2.08, -.30, .60))]
                    + [around(x, -.95, .10, 2.3) for x in (-2.05, -.10, 2.05)], 313),
    "stall_saddler": (stall_saddler,
                      [((-2.22, 1.20, 0), (1.66, 1.46, 2.40)), ((-2.30, .50, 0), (-2.10, 1.30, 2.40)),
                       ((-1.14, -1.12, 0), (0.0, -.45, .90)), ((.28, .10, 0), (1.56, .74, .84)),
                       ((-.52, -1.75, 0), (.55, -.98, .40)), ((.95, -1.84, 0), (3.08, -1.60, 1.10))]
                      + [around(x, -.98, .11, 2.4) for x in (-2.2, .10, 1.62)]
                      + [around(2.92, -1.72, .14, 1.6)], 317),
}


# arredi esistenti, in coordinate Godot relative al pezzo: (x, quota, z); -Y di Blender = +Z
def arr(kind, x, y, z=0.0, yaw=0):
    return {"kind": kind, "at": [round(x, 3), round(z, 3), round(-y, 3)], "yaw": yaw}


ARREDO = {
    "stall_bakery": [arr("bread_peel", 1.73, -.83), arr("bread_peel", 1.93, -.83), arr("bread_peel", 2.12, -.83),
                     arr("straw_basket", 2.05, -1.55), arr("log_basket", 1.85, .10),
                     arr("stall_lantern", -1.75, -1.25, 1.95)],
    "stall_spice": [arr("seed_shelf", -1.10, 1.14), arr("sack_pile", .95, .62), arr("stall_stool", -1.00, -1.72),
                    arr("stall_bucket", 2.30, -.72)],
    "stall_saddler": [arr("stall_lantern", -.18, -.90, 2.00), arr("stall_stool", .82, -1.35),
                      arr("stall_bucket", .56, -.72)],
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "stall_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
for _n, _a in ARREDO.items():
    if _n in stats:
        stats[_n]["arredo"] = _a
json.dump(stats, open(stats_path, "w"), indent=1)
