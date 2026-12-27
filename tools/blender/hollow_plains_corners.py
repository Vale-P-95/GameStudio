"""Angoli delle Hollow Plains (tavole hollow-plains-dettagli 3 "angoli" e 2 "strumenti"), in Blender, zero crediti
(D-055): argano col sacco, rifugio di teli, resti bruciati, secchio a catena, scala col cesto di mele, lastre umide.
Uso: python hollow_plains_corners.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/corner_*/corner_*{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_gate.py (e, sotto, entry e roadside; lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in corner_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_gate = open(f"{HERE}/hollow_plains_gate.py", encoding="utf-8").read()
exec(compile(_gate[:_gate.index("\n# nome: (funzione")], "hollow_plains_gate.py", "exec"), globals())

OAK = (.95, .74, .52)
HEMP = (1.0, .80, .50)
LINEN = (1.0, .88, .66)
SACK = (.90, .72, .47)
MADDER = (.78, .27, .17)
OCHRE_C = (.95, .62, .24)
BLUE_C = (.38, .50, .66)
IRON_T = (.62, .55, .50)
RUSTY = (.95, .55, .34)
WICKER = (.86, .60, .30)


def pipe(mb, pts, radius, tint, region, n=(7, 5, 3)):
    """Tubo continuo lungo una spezzata (corda, ferro, vimini)."""
    n = n[LOD]
    pts = [Vector(p) for p in pts]
    vs, us, cs = [], [], []
    for q, p in enumerate(pts):
        d = (pts[min(q + 1, len(pts) - 1)] - pts[max(q - 1, 0)]).normalized()
        sx = d.orthogonal().normalized() if q == 0 else (sx - d * sx.dot(d)).normalized()
        sy = d.cross(sx)
        for i in range(n + 1):
            a = 2 * math.pi * (i % n) / n
            vs.append(p + (sx * math.cos(a) + sy * math.sin(a)) * radius)
            us.append(uv(region, i / n, tri_wave(q * .23)))
            t = .80 + .25 * max(0, math.cos(a + 2.0))
            cs.append(tuple(min(1, c * t) for c in tint))
    m = n + 1
    mb.add(vs, [(q * m + i, q * m + i + 1, (q + 1) * m + i + 1, (q + 1) * m + i)
                for q in range(len(pts) - 1) for i in range(n)], us, cs)


def cord(mb, a, b, sag=0.0, r=.022, tint=HEMP):
    a, b = Vector(a), Vector(b)
    s = (10, 6, 2)[LOD] if sag else 1
    pipe(mb, [a.lerp(b, i / s) - Vector((0, 0, sag * 4 * (i / s) * (1 - i / s))) for i in range(s + 1)], r, tint,
         PLASTER)


def ring(mb, c, radius, thick, u, v, tint=IRON_T, region=None, seg=(12, 8, 5)):
    c, u, v = Vector(c), Vector(u).normalized(), Vector(v).normalized()
    s = seg[LOD]
    pipe(mb, [c + (u * math.cos(6.2832 * i / s) + v * math.sin(6.2832 * i / s)) * radius for i in range(s + 1)],
         thick, tint, region or IRON, n=(6, 4, 3))


def chain(mb, pts, link=.075, thick=.011):
    """Catena: anelli alternati a 90 gradi lungo la spezzata (un solo tubo al LOD2)."""
    pts = [Vector(p) for p in pts]
    if LOD == 2:
        pipe(mb, pts, thick * 1.8, IRON_T, IRON)
        return
    k = 0
    for a, b in zip(pts, pts[1:]):
        d = b - a
        n = max(1, int(round(d.length / (link * .72))))
        d.normalize()
        s = d.orthogonal().normalized()
        t = d.cross(s)
        for i in range(n):
            c = a.lerp(b, (i + .5) / n)
            side = s if k % 2 else t
            m = (8, 5)[LOD]
            pipe(mb, [c + d * math.cos(6.2832 * j / m) * link * .5 + side * math.sin(6.2832 * j / m) * link * .3
                      for j in range(m + 1)], thick, IRON_T, IRON, n=(5, 3, 3))
            k += 1


def sack(mb, R, c, r, h, tint=SACK):
    """Sacco pieno legato in cima; c = centro del fondo."""
    prof = [(.001, 0), (r * .80, .0), (r * 1.0, h * .07), (r * 1.02, h * .22), (r * .93, h * .45), (r * .90, h * .60),
            (r * .72, h * .72), (r * .26, h * .83), (r * .20, h * .87), (r * .42, h * 1.0), (r * .22, h * .97),
            (.001, h * .93)]
    start = len(mb.v)
    lathe(mb, c, prof, CLOTH, tint, seg=(20, 12, 7))
    seed = R.uniform(0, 40)
    for i in range(start, len(mb.v)):                    # bozzi e pieghe
        v = mb.v[i]
        a = math.atan2(v.y - c[1], v.x - c[0])
        k = 1 + .10 * n3((math.cos(a), math.sin(a), v.z * 2.5 + seed), 1.7, 5) + .05 * math.sin(a * 5 + seed) * (
            (v.z - c[2]) / h) ** 2
        mb.v[i] = Vector((c[0] + (v.x - c[0]) * k * 1.06, c[1] + (v.y - c[1]) * k * .90, v.z))
    if LOD < 2:
        ring(mb, (c[0], c[1], c[2] + h * .855), r * .23, .020, (1, 0, 0), (0, 1, 0), HEMP, PLASTER)


def pail(mb, R, c, s=1.0, rot=None, handle=True, fill=None):
    """Secchio a doghe con due cerchi di ferro."""
    start = len(mb.v)
    wood = K["WOODS"][2]
    lathe(mb, (0, 0, 0), [(.001, 0), (.17, 0), (.20, .16), (.215, .34), (.185, .34), (.165, .07), (.001, .07)],
          wood, OAK, seg=(18, 11, 7))
    for z, r in ((.06, .183), (.26, .209)):
        lathe(mb, (0, 0, z), [(r - .004, 0), (r + .012, .006), (r + .014, .045), (r - .002, .05)], IRON, IRON_T,
              seg=(18, 11, 7))
    if handle:
        pipe(mb, [Vector((.21 * math.cos(math.pi * i / 8), .02 + .06 * math.sin(math.pi * i / 8),
                          .32 + .17 * math.sin(math.pi * i / 8))) for i in range(9)], .012, IRON_T, IRON)
    if fill:
        lathe(mb, (0, 0, .28), [(.19, 0), (.10, .03), (.001, .04)], PLASTER, fill, seg=(18, 11, 7))
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix()) @ Matrix.Scale(s, 4)
    for i in range(start, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def iron_pot(mb, c, s=1.0, rot=None, tint=(.40, .34, .31)):
    start = len(mb.v)
    lathe(mb, (0, 0, 0), [(.001, 0), (.13, .01), (.21, .09), (.23, .18), (.20, .27), (.185, .30), (.215, .33),
                          (.19, .34), (.165, .29), (.001, .10)], IRON, tint, seg=(18, 11, 7))
    for k in (-1, 1):
        ring(mb, (k * .215, 0, .27), .045, .011, (1, 0, 0), (0, 0, 1), tint)
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix()) @ Matrix.Scale(s, 4)
    for i in range(start, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def sheet(mb, R, c00, c10, c11, c01, tint, sag=.10, ragged=.10, folds=.035):
    """Telo teso fra quattro punti (c00-c10 un bordo, c01-c11 l'altro, orlo strappato), a due facce."""
    p = [Vector(q) for q in (c00, c10, c11, c01)]
    nu, nv = (14, 8, 3)[LOD], (10, 6, 3)[LOD]
    teeth = [R.random() for _ in range(15)]
    ph = R.uniform(0, 6)
    nrm = (p[1] - p[0]).cross(p[3] - p[0]).normalized()
    if nrm.z < 0:
        nrm = -nrm
    vs, cs, us = [], [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            a, b = p[0].lerp(p[1], u), p[3].lerp(p[2], u)
            vv = v
            if j == nv:
                vv = 1 - ragged * teeth[int(round(u * 14))]
            q = a.lerp(b, vv)
            wave = math.sin(u * 11 + ph) * math.sin(math.pi * min(1, vv * 1.4) / 1.4)
            q += nrm * folds * wave
            q.z -= sag * math.sin(math.pi * u) * math.sin(math.pi * vv * .9)
            vs.append(q)
            sh = .88 + .15 * wave + .05 * math.sin(vv * 7 + u * 3)
            cs.append(tuple(min(1, c * sh) for c in tint))
            us.append(uv(CLOTH, u, v))
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
             for j in range(nv) for i in range(nu)]
    mb.add(vs, faces, us, cs)
    mb.add([v - nrm * .012 for v in vs], [f[::-1] for f in faces], us, [tuple(c * .8 for c in k) for k in cs])


def straw(mb, R, x, y, rad, count, z=0.0, h=(.08, .24)):
    for _ in range(count):
        a, d = R.uniform(0, 6.28), rad * math.sqrt(R.random())
        tuft(mb, R, x + d * math.cos(a), y + d * math.sin(a), z - .02, count=(7, 3, 1), h=h, spread=.05)


# ---------- 1. argano di legno col sacco appeso (angolo della cisterna)
def hoist(mb, R):
    r = random.Random(R.random())
    log(mb, r, (0, 0, -.15), (0, 0, 2.95), .11, .095, wob=.06)                  # montante
    log(mb, r, (-.30, 0, 2.74), (.98, 0, 2.77), .085, .075, wob=.05)            # braccio
    log(mb, r, (.02, 0, 1.92), (.60, 0, 2.70), .062, .055, wob=.05)             # saetta
    for z in (2.74, 1.93, .45):
        lashing(mb, R, (0, 0, z), .112, .18)
    # carrucola: due staffe, ruota e perno
    wx, wz = .80, 2.46
    for y in (-.065, .065):
        plank(mb, r, (wx, y, wz + .09), (.09, .035, .34), long=2)
    lathe_y = len(mb.v)
    lathe(mb, (0, 0, -.04), [(.001, 0), (.13, 0), (.13, .02), (.095, .04), (.13, .06), (.13, .08), (.001, .08)],
          K["WOODS"][3], OAK, seg=(18, 11, 7))
    M = Matrix.Translation((wx, 0, wz)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    for i in range(lathe_y, len(mb.v)):
        mb.v[i] = M @ mb.v[i]
    log(mb, r, (wx, -.12, wz), (wx, .12, wz), .022, .022, wob=0)
    # corda: dal sacco alla ruota, poi alla galloccia sul montante
    cord(mb, (wx + .115, 0, wz), (wx + .115, 0, 1.22), r=.024)
    cord(mb, (wx - .06, 0, wz + .11), (.08, -.10, 1.10), sag=.08)
    log(mb, r, (.09, -.12, .96), (.09, -.12, 1.28), .028, .028, wob=.05)
    for z in (1.05, 1.10, 1.15):
        ring(mb, (.09, -.12, z), .045, .020, (1, 0, 0), (0, 1, .25), HEMP, PLASTER)
    sx = wx + .115
    ring(mb, (sx, 0, 1.22), .055, .025, (1, 0, 0), (0, 0, 1), HEMP, PLASTER)    # nodo
    ring(mb, (sx, 0, 1.13), .05, .012, (0, 1, 0), (0, 0, 1))                    # gancio
    sack(mb, R, (sx, 0, .30), .28, .82)
    for a, d, s in ((.4, .24, .30), (2.3, .24, .26), (3.9, .25, .32), (5.3, .23, .22)):
        stone(mb, R, (d * math.cos(a), d * math.sin(a), .07), (s, s * .8, .18), yaw=a, tint=ASHLAR[1], n=(5, 3, 2))
    straw(mb, R, 0, 0, .42, 9)


# ---------- 2. rifugio di teli fuori le mura
def tarp_camp(mb, R):
    r = random.Random(R.random())
    # pali incrociati in cima (due a sinistra, due a destra) e colmo
    ends = []
    for x in (-1.55, 1.55):
        for y in (-.55, .80):
            top = Vector((x + r.uniform(-.04, .04), y, 1.95 if y < 0 else 1.75))
            log(mb, r, (x - math.copysign(.06, x), y, -.15), top + Vector((0, 0, .18)), .065, .042, wob=.12)
            lashing(mb, R, tuple(top), .068, .10, 3)
            ends.append(top)
    fl, bl, fr, br = ends
    log(mb, r, fl + Vector((-.25, 0, .02)), fr + Vector((.25, 0, .02)), .052, .045, wob=.08)
    log(mb, r, bl + Vector((-.20, 0, .02)), br + Vector((.20, 0, .02)), .052, .045, wob=.08)
    for a, b in ((fl, bl), (fr, br)):
        log(mb, r, a, b, .04, .038, wob=.10)
    up = Vector((0, 0, .075))
    # palo di mezzo, piu' alto: fa la cuspide della tenda
    peak = Vector((-.08, .10, 2.52))
    log(mb, r, (-.05, .34, -.15), (-.09, .08, 2.66), .06, .04, wob=.12)
    lashing(mb, R, tuple(peak + Vector((0, 0, -.03))), .062, .10, 3)
    for e in ends:
        cord(mb, peak, e + up, sag=.03, r=.016)
    # falda di tela a sinistra, falda rossa a destra, lembi davanti, telo sul retro e fianco
    sheet(mb, R, bl + up + Vector((-.12, .03, 0)), peak + Vector((0, .12, .02)), peak + Vector((.02, -.06, .04)),
          fl + up + Vector((-.14, -.06, 0)), LINEN, sag=.24, ragged=0, folds=.06)
    sheet(mb, R, peak + Vector((0, .12, .02)), br + up + Vector((.12, .02, 0)), fr + up + Vector((.14, -.06, 0)),
          peak + Vector((.02, -.06, .04)), MADDER, sag=.20, ragged=0, folds=.06)
    sheet(mb, R, fl + up * 1.2 + Vector((-.12, -.07, 0)), Vector((-.35, -.34, 2.07)), Vector((-.55, -.66, 1.66)),
          fl + Vector((-.02, -.18, -.50)), LINEN, sag=.08, ragged=.60, folds=.06)
    sheet(mb, R, Vector((.30, -.36, 2.14)), fr + up * 1.4 + Vector((.02, -.05, 0)), fr + Vector((-.04, -.20, -1.02)),
          Vector((.46, -.70, 1.20)), MADDER, sag=.06, ragged=.34, folds=.08)
    sheet(mb, R, bl + Vector((0, .03, 0)), br + Vector((0, .03, 0)), br + Vector((-.02, .10, -1.15)),
          bl + Vector((.02, .10, -1.05)), (.86, .70, .48), sag=0, ragged=.18, folds=.06)
    sheet(mb, R, br + Vector((.04, 0, -.02)), fr + Vector((.04, 0, -.02)), fr + Vector((.16, .02, -1.05)),
          br + Vector((.16, 0, -1.25)), LINEN, sag=.04, ragged=.40, folds=.07)
    # muretto a secco dietro
    for z, h, x0, x1 in ((-.06, .28, -1.85, 1.90), (.21, .26, -1.75, 1.80), (.46, .24, -1.60, 1.35),
                         (.69, .20, -1.20, .55)):
        x = x0
        while x < x1 - .1:
            w = min(R.uniform(.24, .46), x1 - x)
            rock(mb, random.Random(R.random()), (x + w / 2, 1.10 + R.uniform(-.04, .04), z + h / 2),
                 (w * 1.04, R.uniform(.32, .42), h * 1.12), R.choice(ASHLAR), sq=3.6, chips=5, rough=.08,
                 n=(5, 3, 2), ground=0.0, period=.6, rot=Matrix.Rotation(R.uniform(-.12, .12), 4, 'Z'))
            x += w
    # giaciglio a destra: pagliericcio, coperta ocra, lembo blu, rotolo
    bx, by = .62, .28
    for y in (by - .40, by + .40):
        log(mb, r, (bx - .86, y, .09), (bx + .86, y, .09), .075, .07)
    rock(mb, random.Random(R.random()), (bx, by, .16), (1.68, .78, .18), (1.0, .84, .46), sq=4, chips=3, rough=.08,
         n=(9, 5, 3), region=K["THATCH"])
    for c, size, tint in (((bx - .12, by - .02, .27), (1.15, .82, .09), OCHRE_C),
                          ((bx + .22, by - .12, .325), (.52, .62, .05), BLUE_C),
                          ((bx + .68, by + .02, .32), (.30, .64, .17), LINEN)):
        rock(mb, random.Random(R.random()), c, size, tint, sq=4, chips=2, rough=.06, n=(9, 5, 3), region=CLOTH)
    # focolare con treppiede e paiolo
    fx, fy = -.62, -.30
    for i in range(10):
        a = i * .6283
        stone(mb, R, (fx + .42 * math.cos(a), fy + .42 * math.sin(a), .06), (.26, .18, .17), yaw=a + 1.57,
              tint=(.90, .80, .66), n=(5, 3, 2))
    ash_heap(mb, R, fx, fy, .62, .62, .08, (.42, .38, .36))
    for i in range(4):
        a = i * 1.57 + .4
        charred_log(mb, R, (fx + .30 * math.cos(a), fy + .30 * math.sin(a), .06), (fx, fy, .12), .04, .03)
    for i in range(3):
        a = i * 2.094 + .5
        pipe(mb, [(fx + .36 * math.cos(a), fy + .36 * math.sin(a), 0), (fx, fy, .98)], .016, IRON_T, IRON)
    chain(mb, [(fx, fy, .96), (fx, fy, .64)])
    for k in (-1, 1):
        pipe(mb, [(fx, fy, .64), (fx + k * .17, fy, .48)], .010, IRON_T, IRON)
    iron_pot(mb, (fx, fy, .21), .86, tint=(.78, .46, .30))
    # sacco appeso al palo sinistro
    hx, hy = fl.x - .02, fl.y - .12
    cord(mb, (fl.x, fl.y - .02, 1.88), (hx, hy, 1.50), r=.016)
    sack(mb, R, (hx, hy, .86), .18, .66)
    # cassa con lanterna, orcio e mestolo
    cx, cy = 1.66, -.40
    for i in range(3):
        for y in (cy - .22, cy + .22):
            plank(mb, r, (cx, y, .07 + i * .125), (.52, .04, .115))
        for x in (cx - .24, cx + .24):
            plank(mb, r, (x, cy, .07 + i * .125), (.04, .42, .115), long=1)
    for i in range(3):
        plank(mb, r, (cx, cy - .16 + i * .16, .40), (.56, .155, .035))
    lz = .418
    lathe(mb, (cx + .05, cy, lz), [(.085, 0), (.09, .03), (.05, .055)], IRON, RUSTY, seg=(14, 9, 6))
    lathe(mb, (cx + .05, cy, lz + .05), [(.045, 0), (.062, .06), (.04, .13)], PLASTER, (1.0, .80, .38),
          seg=(14, 9, 6))
    lathe(mb, (cx + .05, cy, lz + .18), [(.055, 0), (.065, .02), (.025, .065), (.001, .08)], IRON, RUSTY,
          seg=(14, 9, 6))
    for k in (-1, 1):
        pipe(mb, [(cx + .05 + k * .075, cy, lz + .02), (cx + .05 + k * .075, cy, lz + .19),
                  (cx + .05, cy, lz + .30)], .008, RUSTY, IRON)
    lathe(mb, (.02, -.58, 0), [(.07, 0), (.13, .07), (.13, .15), (.06, .24), (.05, .29), (.07, .31), (.001, .29)],
          PLASTER, (.86, .48, .30), seg=(16, 10, 6))
    log(mb, r, (.20, -.62, .025), (.55, -.70, .025), .018, .018, wob=.05)
    lathe(mb, (.60, -.71, 0), [(.001, .005), (.06, .012), (.07, .045), (.05, .03), (.001, .02)],
          K["WOODS"][2], OAK, seg=(12, 8, 5))
    for x, y in ((-1.6, -.6), (1.6, .85), (-1.55, .85), (1.9, -.1), (-1.0, 1.35), (.9, 1.35), (0, 1.38)):
        straw(mb, R, x, y, .22, 4, h=(.10, .28))


# ---------- 3. resti bruciati: travi e pentole annerite (si posa sulla cenere borgo_burnt_ground)
def burnt_debris(mb, R):
    r = random.Random(R.random())
    for i in range(11):                                                  # cenere a chiazze, senza un bordo netto
        a, d = i * 2.4, .16 + .065 * i
        ash_heap(mb, R, d * math.cos(a), d * .65 * math.sin(a), R.uniform(.45, .85), R.uniform(.35, .65),
                 .05 + .002 * i, R.choice((CHAR, CHAR, CHAR_GREY)))
    for a, b, th in (((-1.20, -.20, .08), (.15, .34, .12), .085), ((-.45, .62, .07), (.30, -.50, .19), .075),
                     ((.10, .10, .17), (1.20, .46, .06), .07), ((-.15, -.62, .05), (.95, -.38, .06), .055),
                     ((-1.05, .45, .05), (-.40, .15, .12), .045)):
        charred_log(mb, R, a, b, th, th * .8)
        splinters(mb, R, b, th)
    for x, y, a in ((-.55, -.55, .3), (.55, .65, -.5)):                     # assi mezze bruciate
        s = len(mb.v)
        plank(mb, r, (x, y, .05), (.95, .20, .05), Matrix.Rotation(a, 4, 'Z'))
        shade(mb, s, (.34, .27, .24))
    # paiolo rovesciato, pentola annerita in piedi, cocci, mestolo, catena
    iron_pot(mb, (-.62, -.12, .22), 1.05, Matrix.Rotation(math.radians(104), 4, 'Y') @
             Matrix.Rotation(.5, 4, 'Z'), (.55, .46, .42))
    iron_pot(mb, (.62, .06, .03), .82)
    for i in range(6):
        x, y = R.uniform(-.9, 1.0), R.uniform(-.7, .7)
        rock(mb, random.Random(R.random()), (x, y, .03), (R.uniform(.10, .18), R.uniform(.07, .13), .035),
             R.choice(((.62, .30, .20), (.34, .22, .18))), sq=6, chips=4, n=(3, 2, 2), region=PLASTER,
             rot=Matrix.Rotation(R.uniform(-3, 3), 4, 'Z'))
    log(mb, r, (.05, -.30, .09), (.48, -.18, .085), .018, .018, wob=.05)
    lathe(mb, (-.01, -.32, .05), [(.001, .01), (.06, .02), (.07, .06), (.05, .04), (.001, .03)], IRON, IRON_T,
          seg=(12, 8, 5))
    chain(mb, [(.15, .55, .10), (.45, .30, .12), (.42, -.02, .09), (.78, -.22, .06), (1.08, -.12, .025)])
    for i in range(14):
        a = i * .449 + R.uniform(-.2, .2)
        d = R.uniform(.7, 1.05)
        stone(mb, R, (d * 1.25 * math.cos(a), d * math.sin(a) * .85, .02), (R.uniform(.09, .22), .12, .09),
              yaw=R.uniform(-3, 3), tint=R.choice(((.62, .55, .48), (.34, .30, .28))), n=(3, 2, 2))
    for i in range(18):
        char_tufts(mb, R, R.uniform(-1.2, 1.2), R.uniform(-.8, .8), 9)


# ---------- 4. secchio con la catena e il gancio, posato nella paglia
def chain_bucket(mb, R):
    pail(mb, R, (0, 0, 0), 1.15, handle=False, fill=(.34, .46, .55))
    join = Vector((.10, -.06, .76))
    for s in (-1, 1):
        ring(mb, (s * .245, 0, .37), .035, .011, (1, 0, 0), (0, 0, 1))
        chain(mb, [(s * .245, 0, .40), (s * .17, -.02, .60), join], link=.065)
    ring(mb, join, .05, .013, (1, 0, 0), (0, 0, 1))
    # la catena ricade fuori dal secchio fino a terra, con il gancio
    chain(mb, [join, (.30, -.14, .52), (.38, -.22, .20), (.46, -.30, .02), (.72, -.34, .02), (.88, -.18, .02)],
          link=.065)
    pipe(mb, [(.89, -.17, .02), (.96, -.10, .02), (1.01, -.12, .02), (1.02, -.19, .02), (.97, -.23, .02)], .017,
         IRON_T, IRON)
    cord(mb, (-.24, -.02, .32), (-.40, -.20, .02), r=.020)
    for k in range(2):
        ring(mb, (-.48, -.20, .025 + k * .03), .13 - k * .02, .020, (1, 0, 0), (0, 1, 0), HEMP, PLASTER)
    for i in range(12):
        a = i * .524 + R.uniform(-.2, .2)
        tuft(mb, R, .30 * math.cos(a), .30 * math.sin(a), count=(10, 4, 2), h=(.05, .14), spread=.05)


# ---------- 5. scala a pioli appoggiata col cesto di mele (piede davanti, cima su y = 0)
def apple(mb, R, c, r=.062):
    tint = R.choice(((.92, .16, .08), (1.0, .42, .10), (.95, .24, .08), (.98, .62, .16)))
    lathe(mb, (c[0], c[1], c[2] - r), [(.001, .1 * r), (r * .7, .2 * r), (r, r), (r * .8, 1.7 * r), (r * .2, 1.85 * r),
                                        (.001, 1.7 * r)], PLASTER, tint, seg=(10, 7, 5))
    if LOD == 0:
        pipe(mb, [(c[0], c[1], c[2] + r * .75), (c[0] + .01, c[1], c[2] + r * 1.35)], .006, (.30, .20, .10), PLASTER,
             n=(4, 3, 3))


def apple_ladder(mb, R):
    r = random.Random(R.random())
    top, run = 2.45, .78

    def at(x, t):
        return Vector((x * (1 - .24 * t), -run * (1 - t), top * t))

    for s in (-1, 1):
        log(mb, r, at(s * .34, -.01), at(s * .34, 1.0), .047, .040, wob=.06)
    for i in range(8):
        t = .09 + i * .116
        log(mb, r, at(-.40, t), at(.40, t), .028, .027, wob=.08)
        if LOD < 2:
            for s in (-1, 1):
                ring(mb, at(s * .34, t), .050, .011, (1, 0, 0), (0, .3, 1), HEMP, PLASTER, (8, 5, 4))
    # cesto appeso al fianco sinistro
    hook = at(-.34, .71)
    bx, by, bz = hook.x - .16, hook.y - .10, hook.z - .72
    lathe(mb, (bx, by, bz), [(.001, 0), (.17, 0), (.23, .08), (.255, .24), (.275, .27), (.255, .29), (.22, .24),
                             (.001, .16)], K["WICK"], WICKER, seg=(24, 14, 8))
    if LOD < 2:
        for z, rr in ((.07, .225), (.14, .243), (.21, .252), (.28, .27)):
            ring(mb, (bx, by, bz + z), rr, .013, (1, 0, 0), (0, 1, 0), (.62, .42, .20), K["WICK"], (20, 12, 8))
    pipe(mb, [(bx + .25 * math.cos(math.pi * i / 10), by, bz + .27 + .30 * math.sin(math.pi * i / 10))
              for i in range(11)], .022, WICKER, K["WICK"])
    cord(mb, (bx, by, bz + .57), hook + Vector((0, -.04, .02)), r=.018)
    ring(mb, hook, .056, .018, (1, 0, 0), (0, .3, 1), HEMP, PLASTER)
    for k, (n, rad, z) in enumerate(((9, .165, .24), (6, .10, .30), (1, 0, .36))):
        for i in range(n):
            a = i * 6.283 / max(1, n) + k * .4
            apple(mb, R, (bx + rad * math.cos(a), by + rad * math.sin(a), bz + z))
    for a, rr in ((1.9, .2), (3.6, .22)):                                   # due foglie
        base = Vector((bx + rr * math.cos(a), by + rr * math.sin(a), bz + .33))
        d = Vector((math.cos(a), math.sin(a), .5))
        s = Vector((-math.sin(a), math.cos(a), 0)) * .045
        pts = [base, base + d * .07 + s, base + d * .14, base + d * .07 - s]
        for face in ((0, 1, 2, 3), (3, 2, 1, 0)):
            mb.add(pts, [face], [uv(CLOTH, 0, 0), uv(CLOTH, 1, 0), uv(CLOTH, 1, 1), uv(CLOTH, 0, 1)],
                   [(.42, .56, .18)] * 4, smooth=False)
    apple(mb, R, (.55, -.80, .062))
    apple(mb, R, (-.70, -.45, .062))
    for x in (-.34, .34):
        straw(mb, R, x, -run, .16, 4, h=(.05, .15))


# ---------- 6. lastre umide ai piedi della cisterna (piatte, senza collisione)
def puddle(mb, R, x, y, rx, ry, z):
    """Velo d'acqua: bordo scuro di pietra bagnata, centro azzurro col riflesso del cielo."""
    n = (28, 16, 9)[LOD]
    wob = [R.uniform(.50, 1.30) for _ in range(9)]

    def rad(i):
        f = i / n * 9
        k = int(f)
        return lerp(wob[k % 9], wob[(k + 1) % 9], f - k)

    rows = ((0, (.30, .46, .96), 0), (.55, (.30, .46, .96), 0), (.90, (.30, .40, .80), 0),
            (1.0, (.24, .21, .20), -.003))
    vs, cs, us = [], [], []
    for t, tint, dz in rows:
        for i in range(n):
            a = 6.2832 * i / n
            px, py = x + rx * t * rad(i) * math.cos(a), y + ry * t * rad(i) * math.sin(a)
            vs.append(Vector((px, py, z + dz)))
            glint = 1 + .55 * max(0, n3((px * 1.2, py * 4.5, 0), 1.7, 3)) - .18 * max(0, n3((px * 2, py * 2, 3), 1.5, 8))
            cs.append(tuple(min(1, c * glint) for c in tint))
            us.append(uv(PLASTER, .5 + px / 4, .5 + py / 4))
    faces = []
    for j in range(len(rows) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, a + n, b + n) if j == 0 else (a, a + n, b + n, b))
    mb.add(vs, faces, us, cs)


def puddle_slabs(mb, R):
    spots = []
    tries = 0
    while len(spots) < 20 and tries < 900:
        tries += 1
        x, y = R.uniform(-1.4, 1.4), R.uniform(-1.05, 1.05)
        s = R.uniform(.36, .72)
        if (x / 1.45) ** 2 + (y / 1.1) ** 2 > 1 or any(math.hypot(x - a, y - b) < (s + c) * .50 for a, b, c in spots):
            continue
        spots.append((x, y, s))
    for x, y, s in spots:
        r = random.Random(R.random())
        k = r.uniform(.78, 1.0)
        rock(mb, r, (x, y, -.018), (s * r.uniform(1.0, 1.3), s, .066), (.72 * k, .68 * k, .66 * k), sq=5.5,
             chips=7, rough=.07, n=(7, 4, 2), period=.8, rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z'))
    for x, y, rx, ry, z in ((-.35, -.15, .62, .38, .022), (.62, .38, .40, .28, .024), (.55, -.55, .22, .15, .026)):
        puddle(mb, R, x, y, rx, ry, z)
    for i in range(46):                                                     # muschio fra le fughe e sul bordo
        a = R.uniform(0, 6.28)
        d = R.uniform(.82, 1.05) if i < 30 else R.uniform(.3, .8)
        x, y = 1.45 * d * math.cos(a), 1.1 * d * math.sin(a)
        rock(mb, random.Random(R.random()), (x, y, -.012), (R.uniform(.12, .30), R.uniform(.09, .20), .045),
             (.46, .52, .18), sq=3, chips=2, rough=.14, n=(3, 2, 2), region=PLASTER,
             rot=Matrix.Rotation(R.uniform(-3, 3), 4, 'Z'))
        if i % 3 == 0:
            tuft(mb, R, x, y, count=(9, 4, 2), h=(.04, .11), spread=.04)
    for i in range((34, 14, 0)[LOD]):                                        # foglie secche
        x, y, a = R.uniform(-1.3, 1.3), R.uniform(-1.0, 1.0), R.uniform(0, 6.28)
        d, s = Vector((math.cos(a), math.sin(a), 0)) * .04, Vector((-math.sin(a), math.cos(a), 0)) * .02
        p = Vector((x, y, .032))
        mb.add([p - d, p - s, p + d, p + s], [(0, 1, 2, 3)],
               [uv(CLOTH, 0, 0), uv(CLOTH, 1, 0), uv(CLOTH, 1, 1), uv(CLOTH, 0, 1)],
               [R.choice(((.85, .55, .14), (.62, .36, .10), (.70, .62, .20)))] * 4, smooth=False)


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "corner_hoist": (hoist, [walls(.14, .14, 0, 2.9), walls(.26, .26, .30, 1.12, .915)], 307),
    "corner_tarp_camp": (tarp_camp, [((-1.85, .90, 0), (1.90, 1.30, .72)), ((-.25, -.14, 0), (1.52, .70, .36)),
                                     ((-1.08, -.76, 0), (-.16, .16, .42)), ((1.38, -.66, 0), (1.94, -.14, .42))]
                         + [((x - .09, y - .09, 0), (x + .09, y + .09, 1.9)) for x in (-1.53, 1.53)
                            for y in (-.55, .80)], 311),
    "corner_burnt_debris": (burnt_debris, [walls(.90, .50, 0, .24), ((-.86, -.36, .0), (-.38, .12, .46))], 313),
    "corner_chain_bucket": (chain_bucket, [walls(.25, .25, 0, .40)], 317),
    "corner_apple_ladder": (apple_ladder, [((-.40, -.82, 0), (.40, -.52, .80)), ((-.38, -.56, .80), (.38, -.27, 1.65)),
                                           ((-.34, -.30, 1.65), (.34, .05, 2.45)),
                                           ((-.73, -.51, .98), (-.38, .0, 1.35))], 331),
    "corner_puddle_slabs": (puddle_slabs, None, 337),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "corner_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())

KINDS = {  # nome: (passi LOD, collisione, visibile fino a, ombra)
    "corner_hoist": ([25, 70], "kit", 350, True), "corner_tarp_camp": ([30, 80], "kit", 450, True),
    "corner_burnt_debris": ([20, 50], "kit", 200, True), "corner_chain_bucket": ([15, 40], "kit", 120, True),
    "corner_apple_ladder": ([20, 55], "kit", 250, True), "corner_puddle_slabs": ([20, 55], "none", 150, False)}
if OUT == ENV and all(n in stats for n in KINDS):
    kinds = {n: {"kit": n, "steps": st, "shape": "", "size": [round(v, 2) for v in stats[n]["misure_m"]],
                 "collide": col, "visible_to": vis, "shadow": sh} for n, (st, col, vis, sh) in KINDS.items()}
    if os.path.isdir("/tmp/hpc"):
        json.dump({"kinds": kinds}, open("/tmp/hpc/corner_kinds.json", "w"), indent=1)
